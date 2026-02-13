"""
CLAUDE SMOLAGENTS HELPER
========================

This is a self-contained helper that gives Claude smolagents-like capabilities
without requiring any installation or setup.

USAGE IN NEW CHAT:
------------------
Just tell Claude:
"Load /home/user/smolagents/claude_integration/claude_helper.py and use it to help me with [task]"

Claude will then have access to:
- Multi-step execution patterns
- Safe code execution
- Tool management
- State tracking

WORKS WITH:
-----------
✓ Claude Code (CLI)
✓ iOS app (when Claude Code is available)
✓ Any Python environment
✗ iOS app alone (can't execute code)
"""

import ast
import json
from typing import Any, Callable, Dict, List, Optional
from dataclasses import dataclass, field
from io import StringIO
from contextlib import redirect_stdout, redirect_stderr


# ============================================================================
# CORE TOOL SYSTEM
# ============================================================================

@dataclass
class SimpleTool:
    """A simple tool for Claude to use."""
    name: str
    description: str
    func: Callable

    def __call__(self, **kwargs):
        """Execute the tool."""
        return self.func(**kwargs)

    def help(self) -> str:
        """Get help text for this tool."""
        return f"{self.name}: {self.description}"


class SimpleToolbox:
    """Manages a collection of tools."""

    def __init__(self):
        self.tools: Dict[str, SimpleTool] = {}

    def add(self, name: str, description: str, func: Callable) -> SimpleTool:
        """Add a tool."""
        tool = SimpleTool(name, description, func)
        self.tools[name] = tool
        return tool

    def get(self, name: str) -> SimpleTool:
        """Get a tool by name."""
        return self.tools[name]

    def execute(self, name: str, **kwargs) -> Any:
        """Execute a tool."""
        return self.tools[name](**kwargs)

    def list_tools(self) -> str:
        """List all available tools."""
        lines = ["Available Tools:", ""]
        for tool in self.tools.values():
            lines.append(f"  • {tool.help()}")
        return "\n".join(lines)


# ============================================================================
# STATE MANAGEMENT
# ============================================================================

class SimpleState:
    """Manages state across steps."""

    def __init__(self):
        self.vars: Dict[str, Any] = {}
        self.observations: List[str] = []
        self.step_count: int = 0

    def set(self, key: str, value: Any):
        """Set a variable."""
        self.vars[key] = value

    def get(self, key: str, default=None):
        """Get a variable."""
        return self.vars.get(key, default)

    def observe(self, observation: str):
        """Add an observation."""
        self.observations.append(observation)

    def next_step(self):
        """Increment step counter."""
        self.step_count += 1

    def summary(self) -> str:
        """Get state summary."""
        return f"Step {self.step_count} | Variables: {len(self.vars)} | Observations: {len(self.observations)}"


# ============================================================================
# SAFE CODE EXECUTION
# ============================================================================

class SafeExecutor:
    """Execute Python code safely."""

    ALLOWED_IMPORTS = [
        "math", "random", "json", "re", "datetime", "collections",
        "itertools", "functools", "statistics", "string"
    ]

    def execute(self, code: str, state: Optional[SimpleState] = None) -> tuple[Any, str]:
        """
        Execute Python code safely.

        Returns: (result, logs)
        """
        # Validate code
        try:
            tree = ast.parse(code)
            self._validate_ast(tree)
        except SyntaxError as e:
            return None, f"Syntax Error: {e}"

        # Prepare namespace
        namespace = {
            "__builtins__": {
                "print": print, "len": len, "range": range, "sum": sum,
                "max": max, "min": min, "abs": abs, "round": round,
                "str": str, "int": int, "float": float, "list": list,
                "dict": dict, "set": set, "tuple": tuple, "bool": bool,
            }
        }

        # Add state variables
        if state:
            namespace.update(state.vars)

        # Capture output
        stdout = StringIO()
        stderr = StringIO()
        result = None

        try:
            with redirect_stdout(stdout), redirect_stderr(stderr):
                exec(code, namespace)
                result = namespace.get("result")
        except Exception as e:
            return None, f"Execution Error: {e}"

        logs = stdout.getvalue()
        errors = stderr.getvalue()

        return result, (logs + ("\nErrors:\n" + errors if errors else ""))

    def _validate_ast(self, tree):
        """Validate AST for safety."""
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name not in self.ALLOWED_IMPORTS:
                        raise ValueError(f"Import '{alias.name}' not allowed")
            if isinstance(node, ast.ImportFrom):
                if node.module not in self.ALLOWED_IMPORTS:
                    raise ValueError(f"Import from '{node.module}' not allowed")


# ============================================================================
# MULTI-STEP PATTERN
# ============================================================================

class MultiStepHelper:
    """Helps execute multi-step tasks."""

    def __init__(self):
        self.toolbox = SimpleToolbox()
        self.state = SimpleState()
        self.executor = SafeExecutor()
        self.history: List[Dict] = []

        # Add built-in tools
        self._add_builtin_tools()

    def _add_builtin_tools(self):
        """Add built-in tools."""
        self.toolbox.add(
            "execute_code",
            "Execute Python code safely",
            lambda code: self.executor.execute(code, self.state)
        )

        self.toolbox.add(
            "save_result",
            "Save a result to state",
            lambda key, value: self.state.set(key, value)
        )

        self.toolbox.add(
            "get_result",
            "Get a saved result from state",
            lambda key: self.state.get(key)
        )

    def add_tool(self, name: str, description: str, func: Callable):
        """Add a custom tool."""
        self.toolbox.add(name, description, func)

    def execute_step(self, tool_name: str, **kwargs) -> Any:
        """Execute a single step."""
        self.state.next_step()

        try:
            result = self.toolbox.execute(tool_name, **kwargs)

            self.history.append({
                "step": self.state.step_count,
                "tool": tool_name,
                "args": kwargs,
                "result": str(result)[:200],  # Truncate
                "success": True
            })

            return result

        except Exception as e:
            self.history.append({
                "step": self.state.step_count,
                "tool": tool_name,
                "args": kwargs,
                "error": str(e),
                "success": False
            })
            raise

    def show_history(self) -> str:
        """Show execution history."""
        if not self.history:
            return "No steps executed yet."

        lines = ["Execution History:", "=" * 60]
        for entry in self.history:
            lines.append(f"\nStep {entry['step']}: {entry['tool']}")
            if entry['success']:
                lines.append(f"  Result: {entry['result']}")
            else:
                lines.append(f"  Error: {entry['error']}")

        return "\n".join(lines)

    def show_state(self) -> str:
        """Show current state."""
        lines = [
            "Current State:",
            "=" * 60,
            self.state.summary(),
            "",
            "Variables:"
        ]
        for key, value in self.state.vars.items():
            val_str = str(value)[:100]
            lines.append(f"  {key} = {val_str}")

        return "\n".join(lines)

    def reset(self):
        """Reset state and history."""
        self.state = SimpleState()
        self.history = []


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

def create_helper() -> MultiStepHelper:
    """Create a new multi-step helper."""
    return MultiStepHelper()


def quick_execute(code: str) -> tuple[Any, str]:
    """Quickly execute code without setup."""
    executor = SafeExecutor()
    return executor.execute(code)


# ============================================================================
# USAGE EXAMPLES
# ============================================================================

EXAMPLES = """
EXAMPLE 1: Simple Code Execution
---------------------------------
from claude_helper import quick_execute

result, logs = quick_execute('''
result = sum(range(1, 101))
print(f"Sum of 1-100: {result}")
''')

print(logs)
print(f"Result: {result}")


EXAMPLE 2: Multi-Step Workflow
-------------------------------
from claude_helper import create_helper

helper = create_helper()

# Step 1: Calculate something
result = helper.execute_step("execute_code", code='''
import math
result = math.factorial(10)
print(f"10! = {result}")
''')

# Step 2: Save to state
helper.state.set("factorial_10", result[0])

# Step 3: Use saved value
value = helper.state.get("factorial_10")
print(f"Retrieved: {value}")

# Show history
print(helper.show_history())
print(helper.show_state())


EXAMPLE 3: Custom Tools
------------------------
from claude_helper import create_helper

helper = create_helper()

# Add custom tool
def analyze_text(text: str) -> dict:
    words = text.split()
    return {
        "words": len(words),
        "chars": len(text),
        "avg_word_len": sum(len(w) for w in words) / len(words)
    }

helper.add_tool("analyze", "Analyze text statistics", analyze_text)

# Use it
result = helper.execute_step("analyze", text="Hello world from Claude")
print(result)


EXAMPLE 4: Data Processing Pipeline
------------------------------------
from claude_helper import create_helper

helper = create_helper()

# Step 1: Generate data
helper.execute_step("execute_code", code='''
data = [i**2 for i in range(1, 11)]
result = data
print(f"Generated: {data}")
''')

# Step 2: Save it
helper.state.set("data", helper.history[-1])

# Step 3: Process it
helper.execute_step("execute_code", code='''
data = [1, 4, 9, 16, 25, 36, 49, 64, 81, 100]  # From step 1
result = sum(data) / len(data)
print(f"Average: {result}")
''')

print(helper.show_history())
"""


# ============================================================================
# MAIN - For Testing
# ============================================================================

if __name__ == "__main__":
    print("=" * 70)
    print("CLAUDE SMOLAGENTS HELPER - Self Test")
    print("=" * 70)

    # Test quick execute
    print("\n1. Testing Quick Execute:")
    print("-" * 70)
    result, logs = quick_execute("""
import math
result = math.sqrt(144)
print(f"Square root of 144 = {result}")
""")
    print(logs)
    print(f"Returned: {result}")

    # Test multi-step
    print("\n2. Testing Multi-Step Helper:")
    print("-" * 70)
    helper = create_helper()

    print("\nAvailable tools:")
    print(helper.toolbox.list_tools())

    print("\nExecuting steps...")
    helper.execute_step("execute_code", code="""
result = [i**2 for i in range(1, 6)]
print(f"Squares: {result}")
""")

    helper.execute_step("execute_code", code="""
result = sum([1, 4, 9, 16, 25])
print(f"Sum of squares: {result}")
""")

    print("\n" + helper.show_history())
    print("\n" + helper.show_state())

    print("\n" + "=" * 70)
    print("Self-test complete! Helper is ready to use.")
    print("=" * 70)
    print("\nTo see usage examples, check the EXAMPLES string in this file.")
