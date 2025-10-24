"""
Claude model integration for smolagents.

Allows smolagents agents to use Claude as their reasoning engine.
"""

import json
from typing import Any, Dict, List, Optional, Tuple

try:
    from smolagents.models import Model, MessageRole
    from smolagents import Tool
    SMOLAGENTS_AVAILABLE = True
except ImportError:
    SMOLAGENTS_AVAILABLE = False
    # Define minimal interfaces for standalone use
    class MessageRole:
        USER = "user"
        ASSISTANT = "assistant"
        SYSTEM = "system"
        TOOL_CALL = "tool_call"
        TOOL_RESPONSE = "tool_response"

    class Model:
        def generate(self, messages, stop_sequences=None, grammar=None, max_tokens=4096):
            raise NotImplementedError

        def get_tool_call(self, messages, available_tools, stop_sequences=None):
            raise NotImplementedError

try:
    from anthropic import Anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False


class ClaudeModel(Model):
    """
    Use Claude as the LLM backend for smolagents agents.

    This enables smolagents CodeAgent and ToolCallingAgent to leverage
    Claude's advanced reasoning capabilities.
    """

    def __init__(
        self,
        model_id: str = "claude-sonnet-4-5-20250929",
        api_key: Optional[str] = None,
        max_tokens: int = 4096,
        temperature: float = 1.0,
    ):
        """
        Initialize Claude model.

        Args:
            model_id: Claude model identifier
            api_key: Anthropic API key (defaults to ANTHROPIC_API_KEY env var)
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature
        """
        if not ANTHROPIC_AVAILABLE:
            raise ImportError(
                "anthropic package required. Install with: pip install anthropic"
            )

        self.client = Anthropic(api_key=api_key)
        self.model_id = model_id
        self.max_tokens = max_tokens
        self.temperature = temperature

    def generate(
        self,
        messages: List[Dict[str, str]],
        stop_sequences: Optional[List[str]] = None,
        grammar: Optional[Dict] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """
        Generate text completion.

        Args:
            messages: List of message dictionaries with 'role' and 'content'
            stop_sequences: Optional list of stop sequences
            grammar: Optional grammar constraints (not supported by Claude)
            max_tokens: Optional max tokens override

        Returns:
            Generated text
        """
        # Convert messages to Claude format
        claude_messages = self._convert_messages(messages)

        # Extract system message if present
        system_message = None
        if claude_messages and claude_messages[0].get("role") == "system":
            system_message = claude_messages[0]["content"]
            claude_messages = claude_messages[1:]

        # Create request
        request_kwargs = {
            "model": self.model_id,
            "max_tokens": max_tokens or self.max_tokens,
            "temperature": self.temperature,
            "messages": claude_messages,
        }

        if system_message:
            request_kwargs["system"] = system_message

        if stop_sequences:
            request_kwargs["stop_sequences"] = stop_sequences

        # Call API
        response = self.client.messages.create(**request_kwargs)

        # Extract text from response
        text_content = []
        for block in response.content:
            if hasattr(block, "text"):
                text_content.append(block.text)

        return "\n".join(text_content)

    def get_tool_call(
        self,
        messages: List[Dict[str, str]],
        available_tools: List,
        stop_sequences: Optional[List[str]] = None,
    ) -> Tuple[Optional[str], Optional[Dict], Optional[str]]:
        """
        Generate a tool call using Claude's native tool calling.

        Args:
            messages: List of message dictionaries
            available_tools: List of Tool instances
            stop_sequences: Optional stop sequences

        Returns:
            Tuple of (tool_name, tool_arguments, tool_call_id)
            Returns (None, None, None) if no tool call generated
        """
        # Convert messages to Claude format
        claude_messages = self._convert_messages(messages)

        # Extract system message if present
        system_message = None
        if claude_messages and claude_messages[0].get("role") == "system":
            system_message = claude_messages[0]["content"]
            claude_messages = claude_messages[1:]

        # Convert tools to Claude format
        claude_tools = self._convert_tools(available_tools)

        # Create request
        request_kwargs = {
            "model": self.model_id,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "messages": claude_messages,
            "tools": claude_tools,
            "tool_choice": {"type": "any"},  # Require a tool call
        }

        if system_message:
            request_kwargs["system"] = system_message

        if stop_sequences:
            request_kwargs["stop_sequences"] = stop_sequences

        # Call API
        response = self.client.messages.create(**request_kwargs)

        # Extract tool call from response
        for block in response.content:
            if hasattr(block, "type") and block.type == "tool_use":
                return block.name, block.input, block.id

        # No tool call found
        return None, None, None

    def _convert_messages(
        self, messages: List[Dict[str, str]]
    ) -> List[Dict[str, str]]:
        """
        Convert smolagents message format to Claude format.

        smolagents uses roles: USER, ASSISTANT, SYSTEM, TOOL_CALL, TOOL_RESPONSE
        Claude uses: user, assistant, system

        Args:
            messages: Messages in smolagents format

        Returns:
            Messages in Claude format
        """
        claude_messages = []

        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")

            # Map roles
            if role in (MessageRole.USER, "user"):
                claude_messages.append({"role": "user", "content": content})

            elif role in (MessageRole.ASSISTANT, "assistant", MessageRole.TOOL_CALL):
                # Tool calls are assistant messages in Claude
                claude_messages.append({"role": "assistant", "content": content})

            elif role in (MessageRole.SYSTEM, "system"):
                # System messages go first
                claude_messages.insert(0, {"role": "system", "content": content})

            elif role in (MessageRole.TOOL_RESPONSE, "tool_response", "tool"):
                # Tool responses are user messages in Claude
                claude_messages.append({"role": "user", "content": content})

            else:
                # Default to user
                claude_messages.append({"role": "user", "content": content})

        # Combine consecutive same-role messages
        combined = []
        for msg in claude_messages:
            if combined and combined[-1]["role"] == msg["role"]:
                # Combine with previous
                combined[-1]["content"] += "\n\n" + msg["content"]
            else:
                combined.append(msg)

        return combined

    def _convert_tools(self, tools: List) -> List[Dict[str, Any]]:
        """
        Convert smolagents tools to Claude tool schema.

        Args:
            tools: List of smolagents Tool instances

        Returns:
            List of tool schemas in Claude format
        """
        claude_tools = []

        for tool in tools:
            # Check if tool has to_claude_schema method
            if hasattr(tool, "to_claude_schema"):
                claude_tools.append(tool.to_claude_schema())
            else:
                # Manual conversion
                properties = {}
                required = []

                if hasattr(tool, "inputs"):
                    for param_name, param_spec in tool.inputs.items():
                        # Convert type
                        param_type = self._convert_type(param_spec.get("type", "string"))

                        properties[param_name] = {
                            "type": param_type,
                            "description": param_spec.get("description", ""),
                        }

                        if not param_spec.get("optional", False):
                            required.append(param_name)

                claude_tools.append({
                    "name": tool.name,
                    "description": tool.description,
                    "input_schema": {
                        "type": "object",
                        "properties": properties,
                        "required": required,
                    },
                })

        return claude_tools

    def _convert_type(self, smolagents_type: str) -> str:
        """Convert smolagents type to JSON Schema type."""
        type_mapping = {
            "string": "string",
            "integer": "integer",
            "number": "number",
            "boolean": "boolean",
            "array": "array",
            "object": "object",
            "image": "string",  # Base64 or path
            "audio": "string",  # Base64 or path
            "any": "string",  # Default to string
        }
        return type_mapping.get(smolagents_type, "string")

    def count_tokens(self, text: str) -> int:
        """
        Estimate token count for text.

        Note: This is a rough estimate. Use the official Anthropic
        token counting API for accurate counts.

        Args:
            text: Text to count tokens for

        Returns:
            Estimated token count
        """
        # Rough estimate: ~4 characters per token
        return len(text) // 4

    def __repr__(self) -> str:
        """String representation."""
        return f"ClaudeModel(model={self.model_id})"
