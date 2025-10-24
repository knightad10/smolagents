"""
Toolbox for managing and organizing tools.
"""

from typing import Dict, List, Optional, Union
from claude_smolagents.core.tool import Tool


class Toolbox:
    """
    Manages a collection of tools for agent use.

    Provides tool registration, lookup, and description formatting.
    """

    def __init__(self, tools: Optional[List[Tool]] = None):
        """
        Initialize toolbox with optional list of tools.

        Args:
            tools: List of Tool instances to register
        """
        self._tools: Dict[str, Tool] = {}

        if tools:
            for tool in tools:
                self.add_tool(tool)

    def add_tool(self, tool: Tool) -> None:
        """
        Add a tool to the toolbox.

        Args:
            tool: Tool instance to add

        Raises:
            ValueError: If tool with same name already exists
        """
        if tool.name in self._tools:
            raise ValueError(f"Tool '{tool.name}' already exists in toolbox")

        self._tools[tool.name] = tool

    def remove_tool(self, tool_name: str) -> None:
        """
        Remove a tool from the toolbox.

        Args:
            tool_name: Name of the tool to remove

        Raises:
            KeyError: If tool not found
        """
        if tool_name not in self._tools:
            raise KeyError(f"Tool '{tool_name}' not found in toolbox")

        del self._tools[tool_name]

    def get_tool(self, tool_name: str) -> Tool:
        """
        Get a tool by name.

        Args:
            tool_name: Name of the tool

        Returns:
            Tool instance

        Raises:
            KeyError: If tool not found
        """
        if tool_name not in self._tools:
            raise KeyError(f"Tool '{tool_name}' not found in toolbox")

        return self._tools[tool_name]

    def has_tool(self, tool_name: str) -> bool:
        """
        Check if a tool exists in the toolbox.

        Args:
            tool_name: Name of the tool

        Returns:
            True if tool exists, False otherwise
        """
        return tool_name in self._tools

    def list_tools(self) -> List[str]:
        """
        List all tool names.

        Returns:
            List of tool names
        """
        return list(self._tools.keys())

    def get_all_tools(self) -> List[Tool]:
        """
        Get all tools.

        Returns:
            List of Tool instances
        """
        return list(self._tools.values())

    def show_tool_descriptions(self, format: str = "markdown") -> str:
        """
        Format tool descriptions for display.

        Args:
            format: Output format - "markdown", "plain", or "json"

        Returns:
            Formatted string describing all tools
        """
        if format == "markdown":
            return self._format_markdown()
        elif format == "plain":
            return self._format_plain()
        elif format == "json":
            return self._format_json()
        else:
            raise ValueError(f"Unsupported format: {format}")

    def _format_markdown(self) -> str:
        """Format tools as markdown."""
        if not self._tools:
            return "No tools available."

        lines = ["# Available Tools\n"]

        for tool in self._tools.values():
            lines.append(f"## {tool.name}")
            lines.append(f"\n{tool.description}\n")

            if tool.inputs:
                lines.append("**Parameters:**")
                for param_name, param_schema in tool.inputs.items():
                    optional = " (optional)" if param_schema.get("optional", False) else ""
                    lines.append(
                        f"- `{param_name}` ({param_schema['type']}){optional}: "
                        f"{param_schema['description']}"
                    )

            lines.append(f"\n**Returns:** {tool.output_type}\n")

        return "\n".join(lines)

    def _format_plain(self) -> str:
        """Format tools as plain text."""
        if not self._tools:
            return "No tools available."

        lines = ["Available Tools:", ""]

        for tool in self._tools.values():
            lines.append(f"{tool.name}: {tool.description}")

            if tool.inputs:
                params = []
                for param_name, param_schema in tool.inputs.items():
                    optional = "optional" if param_schema.get("optional", False) else "required"
                    params.append(f"{param_name} ({param_schema['type']}, {optional})")
                lines.append(f"  Parameters: {', '.join(params)}")

            lines.append(f"  Returns: {tool.output_type}")
            lines.append("")

        return "\n".join(lines)

    def _format_json(self) -> str:
        """Format tools as JSON."""
        import json

        tools_data = []
        for tool in self._tools.values():
            tools_data.append({
                "name": tool.name,
                "description": tool.description,
                "inputs": tool.inputs,
                "output_type": tool.output_type,
            })

        return json.dumps(tools_data, indent=2)

    def to_claude_tools(self) -> List[Dict]:
        """
        Convert all tools to Claude tool schema format.

        Returns:
            List of tool schemas for Claude API
        """
        return [tool.to_claude_schema() for tool in self._tools.values()]

    def execute_tool(self, tool_name: str, **kwargs) -> any:
        """
        Execute a tool by name with given arguments.

        Args:
            tool_name: Name of the tool to execute
            **kwargs: Tool arguments

        Returns:
            Tool execution result

        Raises:
            KeyError: If tool not found
        """
        tool = self.get_tool(tool_name)
        return tool(**kwargs)

    def __len__(self) -> int:
        """Return number of tools."""
        return len(self._tools)

    def __contains__(self, tool_name: str) -> bool:
        """Check if tool exists."""
        return tool_name in self._tools

    def __iter__(self):
        """Iterate over tools."""
        return iter(self._tools.values())

    def __repr__(self) -> str:
        """String representation."""
        tool_names = ", ".join(self._tools.keys())
        return f"Toolbox({len(self._tools)} tools: {tool_names})"
