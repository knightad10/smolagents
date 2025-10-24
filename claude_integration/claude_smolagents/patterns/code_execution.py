"""
Safe code execution utilities.

Provides wrappers around smolagents' LocalPythonInterpreter for safe code execution.
"""

import sys
import ast
from typing import Any, Dict, List, Optional, Tuple
from io import StringIO
from contextlib import redirect_stdout, redirect_stderr


class SafeCodeExecutor:
    """
    Safe Python code executor with restrictions.

    Provides a simplified interface to execute Python code safely,
    similar to smolagents' LocalPythonInterpreter but adapted for Claude.
    """

    DEFAULT_ALLOWED_IMPORTS = [
        "math",
        "random",
        "json",
        "re",
        "datetime",
        "collections",
        "itertools",
        "functools",
        "statistics",
        "string",
        "hashlib",
        "base64",
        "urllib.parse",
        "decimal",
        "fractions",
    ]

    ALLOWED_BUILTINS = [
        "abs",
        "all",
        "any",
        "bool",
        "dict",
        "enumerate",
        "filter",
        "float",
        "int",
        "len",
        "list",
        "map",
        "max",
        "min",
        "print",
        "range",
        "reversed",
        "round",
        "set",
        "sorted",
        "str",
        "sum",
        "tuple",
        "zip",
    ]

    def __init__(
        self,
        allowed_imports: Optional[List[str]] = None,
        timeout: int = 30,
    ):
        """
        Initialize safe code executor.

        Args:
            allowed_imports: List of allowed module names (default: safe subset)
            timeout: Execution timeout in seconds (not enforced in this version)
        """
        self.allowed_imports = allowed_imports or self.DEFAULT_ALLOWED_IMPORTS
        self.timeout = timeout

    def execute(
        self, code: str, state: Optional[Dict[str, Any]] = None
    ) -> Tuple[Any, str]:
        """
        Execute Python code safely.

        Args:
            code: Python code to execute
            state: Optional state dictionary (available as variables)

        Returns:
            Tuple of (result, execution_logs)

        Raises:
            ValueError: If code contains disallowed operations
            Exception: If code execution fails
        """
        # Validate code
        self._validate_code(code)

        # Prepare execution environment
        execution_namespace = self._create_namespace(state or {})

        # Capture output
        stdout_capture = StringIO()
        stderr_capture = StringIO()

        result = None

        try:
            with redirect_stdout(stdout_capture), redirect_stderr(stderr_capture):
                # Execute code
                exec(code, execution_namespace)

                # Get result if there's a final expression
                result = execution_namespace.get("result", None)

        except Exception as e:
            stderr_capture.write(f"Error: {str(e)}\n")
            raise

        finally:
            # Collect logs
            logs = stdout_capture.getvalue()
            errors = stderr_capture.getvalue()

            if errors:
                logs += "\nErrors:\n" + errors

        return result, logs

    def execute_expression(self, expression: str, state: Optional[Dict[str, Any]] = None) -> Any:
        """
        Execute a single Python expression and return the result.

        Args:
            expression: Python expression to evaluate
            state: Optional state dictionary

        Returns:
            Result of the expression
        """
        # Validate expression
        try:
            ast.parse(expression, mode="eval")
        except SyntaxError as e:
            raise ValueError(f"Invalid expression: {e}")

        # Create namespace
        execution_namespace = self._create_namespace(state or {})

        # Evaluate
        return eval(expression, execution_namespace)

    def _validate_code(self, code: str) -> None:
        """
        Validate that code doesn't contain disallowed operations.

        Args:
            code: Code to validate

        Raises:
            ValueError: If code contains disallowed operations
        """
        # Parse code into AST
        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            raise ValueError(f"Syntax error in code: {e}")

        # Check for disallowed operations
        for node in ast.walk(tree):
            # Disallow import of non-whitelisted modules
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name not in self.allowed_imports:
                        raise ValueError(
                            f"Import of '{alias.name}' not allowed. "
                            f"Allowed imports: {self.allowed_imports}"
                        )

            if isinstance(node, ast.ImportFrom):
                if node.module not in self.allowed_imports:
                    raise ValueError(
                        f"Import from '{node.module}' not allowed. "
                        f"Allowed imports: {self.allowed_imports}"
                    )

            # Disallow eval/exec
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    if node.func.id in ["eval", "exec", "compile", "__import__"]:
                        raise ValueError(f"Use of '{node.func.id}' not allowed")

    def _create_namespace(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create execution namespace with state and safe builtins.

        Args:
            state: State dictionary to include in namespace

        Returns:
            Namespace dictionary
        """
        # Start with limited builtins
        namespace = {"__builtins__": {name: __builtins__[name] for name in self.ALLOWED_BUILTINS}}

        # Add state variables
        namespace.update(state)

        return namespace

    def add_allowed_import(self, module_name: str) -> None:
        """
        Add a module to the allowed imports list.

        Args:
            module_name: Name of module to allow
        """
        if module_name not in self.allowed_imports:
            self.allowed_imports.append(module_name)

    def remove_allowed_import(self, module_name: str) -> None:
        """
        Remove a module from the allowed imports list.

        Args:
            module_name: Name of module to remove
        """
        if module_name in self.allowed_imports:
            self.allowed_imports.remove(module_name)


def parse_code_blob(text: str) -> Optional[str]:
    """
    Extract Python code from markdown code blocks.

    Args:
        text: Text that may contain code blocks

    Returns:
        Extracted code or None if not found
    """
    # Look for ```python or ```py code blocks
    import re

    patterns = [
        r"```python\s*\n(.*?)\n```",
        r"```py\s*\n(.*?)\n```",
        r"```\s*\n(.*?)\n```",
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.DOTALL)
        if match:
            return match.group(1).strip()

    return None


def sanitize_code_output(output: Any) -> str:
    """
    Sanitize code execution output for display.

    Args:
        output: Raw output from code execution

    Returns:
        Sanitized string representation
    """
    if output is None:
        return ""

    # Convert to string
    output_str = str(output)

    # Truncate if too long
    max_length = 5000
    if len(output_str) > max_length:
        output_str = output_str[:max_length] + f"\n... (truncated, {len(output_str)} total characters)"

    return output_str
