"""
Tool abstraction compatible with both Claude and smolagents.
"""

import inspect
from typing import Any, Callable, Dict, Optional, get_type_hints
from dataclasses import dataclass, field


# Authorized types for tool inputs/outputs
AUTHORIZED_TYPES = [
    "string",
    "integer",
    "number",
    "boolean",
    "array",
    "object",
    "image",
    "audio",
    "any",
]


@dataclass
class Tool:
    """
    Base class for tools compatible with Claude and smolagents.

    Attributes:
        name: Unique identifier for the tool
        description: Natural language description of what the tool does
        inputs: Dictionary mapping parameter names to their schemas
                Format: {param_name: {"type": "string", "description": "..."}}
        output_type: Type of the output (one of AUTHORIZED_TYPES)
        func: The underlying function to execute
    """

    name: str
    description: str
    inputs: Dict[str, Dict[str, str]]
    output_type: str = "string"
    func: Optional[Callable] = None
    _is_initialized: bool = field(default=False, init=False, repr=False)

    def __post_init__(self):
        """Validate tool configuration."""
        if self.output_type not in AUTHORIZED_TYPES:
            raise ValueError(
                f"output_type must be one of {AUTHORIZED_TYPES}, got {self.output_type}"
            )

        # Validate input types
        for param_name, param_schema in self.inputs.items():
            if "type" not in param_schema:
                raise ValueError(f"Parameter '{param_name}' missing 'type' field")
            if param_schema["type"] not in AUTHORIZED_TYPES:
                raise ValueError(
                    f"Parameter '{param_name}' has invalid type: {param_schema['type']}"
                )
            if "description" not in param_schema:
                raise ValueError(f"Parameter '{param_name}' missing 'description' field")

    def setup(self):
        """
        Optional setup method called once before first use.
        Override in subclasses for initialization logic.
        """
        self._is_initialized = True

    def forward(self, *args, **kwargs) -> Any:
        """
        Execute the tool's logic.
        Override in subclasses or provide func parameter.
        """
        if self.func is not None:
            return self.func(*args, **kwargs)
        raise NotImplementedError("Subclasses must implement forward() or provide func")

    def __call__(self, *args, **kwargs) -> Any:
        """Execute the tool, calling setup if needed."""
        if not self._is_initialized:
            self.setup()
        return self.forward(*args, **kwargs)

    def to_claude_schema(self) -> Dict[str, Any]:
        """
        Convert to Claude tool schema format.

        Returns:
            Dictionary in Claude's tool schema format
        """
        properties = {}
        required = []

        for param_name, param_schema in self.inputs.items():
            # Convert type to JSON Schema type
            type_mapping = {
                "string": "string",
                "integer": "integer",
                "number": "number",
                "boolean": "boolean",
                "array": "array",
                "object": "object",
                "image": "string",  # Image as string (base64 or path)
                "audio": "string",  # Audio as string (base64 or path)
                "any": "string",  # Default to string for any
            }

            properties[param_name] = {
                "type": type_mapping.get(param_schema["type"], "string"),
                "description": param_schema["description"],
            }

            # Check if required (not explicitly marked as optional)
            if not param_schema.get("optional", False):
                required.append(param_name)

        return {
            "name": self.name,
            "description": self.description,
            "input_schema": {
                "type": "object",
                "properties": properties,
                "required": required,
            },
        }

    def to_smolagents_format(self) -> "Tool":
        """
        Returns self as it's already in smolagents-compatible format.
        """
        return self

    @classmethod
    def from_function(
        cls,
        func: Callable,
        name: Optional[str] = None,
        description: Optional[str] = None,
        output_type: str = "string",
    ) -> "Tool":
        """
        Create a Tool from a Python function.

        Args:
            func: The function to wrap
            name: Tool name (defaults to function name)
            description: Tool description (defaults to docstring)
            output_type: Type of the output

        Returns:
            Tool instance
        """
        # Get name
        tool_name = name or func.__name__

        # Get description from docstring
        tool_description = description or (inspect.getdoc(func) or "")

        # Get type hints
        type_hints = get_type_hints(func)

        # Build inputs schema
        sig = inspect.signature(func)
        inputs = {}

        for param_name, param in sig.parameters.items():
            if param_name in ("self", "cls"):
                continue

            # Get type
            param_type = type_hints.get(param_name, Any)
            type_str = _python_type_to_schema_type(param_type)

            # Extract description from docstring if available
            param_description = f"Parameter {param_name}"
            if tool_description:
                param_description = _extract_param_description(
                    tool_description, param_name
                ) or param_description

            inputs[param_name] = {
                "type": type_str,
                "description": param_description,
                "optional": param.default != inspect.Parameter.empty,
            }

        return cls(
            name=tool_name,
            description=tool_description,
            inputs=inputs,
            output_type=output_type,
            func=func,
        )


def tool(
    name: Optional[str] = None,
    description: Optional[str] = None,
    output_type: str = "string",
) -> Callable:
    """
    Decorator to convert a function into a Tool.

    Usage:
        @tool
        def my_function(x: int, y: str) -> str:
            '''Does something useful.'''
            return f"{y}: {x}"

        @tool(name="custom_name", output_type="integer")
        def another_function(data: str) -> int:
            '''Processes data.'''
            return len(data)

    Args:
        name: Optional custom name for the tool
        description: Optional custom description
        output_type: Type of the output

    Returns:
        Decorator function or Tool instance
    """

    def decorator(func: Callable) -> Tool:
        return Tool.from_function(
            func=func,
            name=name,
            description=description,
            output_type=output_type,
        )

    return decorator


def _python_type_to_schema_type(python_type) -> str:
    """Convert Python type to schema type string."""
    type_mapping = {
        str: "string",
        int: "integer",
        float: "number",
        bool: "boolean",
        list: "array",
        dict: "object",
    }

    # Handle typing.* types
    origin = getattr(python_type, "__origin__", None)
    if origin is not None:
        return _python_type_to_schema_type(origin)

    # Direct mapping
    return type_mapping.get(python_type, "string")


def _extract_param_description(docstring: str, param_name: str) -> Optional[str]:
    """
    Extract parameter description from docstring.

    Supports common formats:
    - Args: / Arguments: / Parameters:
    - :param name:
    """
    lines = docstring.split("\n")

    # Look for Args/Parameters section
    in_args_section = False
    for line in lines:
        line = line.strip()

        # Check for args section start
        if line.lower() in ("args:", "arguments:", "parameters:"):
            in_args_section = True
            continue

        # Check for section end
        if in_args_section and line and not line.startswith((" ", "-", param_name)):
            if ":" in line and not line.startswith(param_name):
                break

        # Check for parameter description
        if in_args_section:
            if line.startswith(f"{param_name}:") or line.startswith(f"{param_name} ("):
                # Extract description after the colon
                parts = line.split(":", 1)
                if len(parts) > 1:
                    return parts[1].strip()

        # Check for :param style
        if line.startswith(f":param {param_name}:"):
            return line.split(":", 2)[2].strip() if line.count(":") >= 2 else ""

    return None
