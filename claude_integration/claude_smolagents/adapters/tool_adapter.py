"""
Tool adapters for converting between Claude and smolagents formats.
"""

from typing import Any, Dict
from claude_smolagents.core.tool import Tool


class ClaudeToSmolagentsTool:
    """Convert Claude tool schema to smolagents Tool."""

    @staticmethod
    def convert(claude_tool_schema: Dict[str, Any]) -> Tool:
        """
        Convert a Claude tool schema to a smolagents Tool.

        Args:
            claude_tool_schema: Tool schema in Claude's format
                Format: {
                    "name": "tool_name",
                    "description": "Tool description",
                    "input_schema": {
                        "type": "object",
                        "properties": {
                            "param1": {"type": "string", "description": "..."},
                            ...
                        },
                        "required": ["param1", ...]
                    }
                }

        Returns:
            Tool instance
        """
        name = claude_tool_schema["name"]
        description = claude_tool_schema["description"]

        # Convert input schema
        input_schema = claude_tool_schema.get("input_schema", {})
        properties = input_schema.get("properties", {})
        required = set(input_schema.get("required", []))

        inputs = {}
        for param_name, param_spec in properties.items():
            inputs[param_name] = {
                "type": ClaudeToSmolagentsTool._convert_type(param_spec.get("type", "string")),
                "description": param_spec.get("description", ""),
                "optional": param_name not in required,
            }

        # Note: We can't create a functional tool without the implementation
        # This returns a Tool with no func - it must be connected to an executor
        return Tool(
            name=name,
            description=description,
            inputs=inputs,
            output_type="any",  # Claude doesn't specify output type
        )

    @staticmethod
    def _convert_type(claude_type: str) -> str:
        """Convert Claude JSON Schema type to smolagents type."""
        type_mapping = {
            "string": "string",
            "number": "number",
            "integer": "integer",
            "boolean": "boolean",
            "array": "array",
            "object": "object",
        }
        return type_mapping.get(claude_type, "string")


class SmolagentsToClaudeTool:
    """Convert smolagents Tool to Claude tool schema."""

    @staticmethod
    def convert(smolagents_tool: Tool) -> Dict[str, Any]:
        """
        Convert a smolagents Tool to Claude tool schema format.

        Args:
            smolagents_tool: Tool instance

        Returns:
            Tool schema in Claude's format
        """
        # Use the Tool's built-in conversion method
        return smolagents_tool.to_claude_schema()

    @staticmethod
    def convert_multiple(tools: list[Tool]) -> list[Dict[str, Any]]:
        """
        Convert multiple smolagents tools to Claude format.

        Args:
            tools: List of Tool instances

        Returns:
            List of tool schemas in Claude's format
        """
        return [SmolagentsToClaudeTool.convert(tool) for tool in tools]
