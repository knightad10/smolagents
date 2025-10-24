"""
Multi-step reasoning pattern for agent execution.

Implements the core ReAct-style loop from smolagents, adapted for Claude.
"""

from typing import Any, Callable, Dict, List, Optional
from dataclasses import dataclass
from claude_smolagents.core.toolbox import Toolbox
from claude_smolagents.core.state import AgentState
from claude_smolagents.core.types import convert_output


@dataclass
class Step:
    """Represents a single step in multi-step execution."""

    step_number: int
    action: str
    action_input: Dict[str, Any]
    observation: Any
    error: Optional[str] = None


class MultiStepPattern:
    """
    Multi-step reasoning pattern for executing complex tasks.

    Implements a simplified version of the smolagents agent loop:
    1. Start with a task and initial state
    2. Execute steps until completion or max steps reached
    3. Each step can execute a tool and update state
    4. Final step returns the answer

    This is a pattern, not a full agent - Claude provides the reasoning,
    this class provides the structure and tool execution.
    """

    def __init__(
        self,
        toolbox: Toolbox,
        max_steps: int = 6,
        planning_interval: Optional[int] = None,
        step_callback: Optional[Callable] = None,
    ):
        """
        Initialize multi-step pattern.

        Args:
            toolbox: Toolbox containing available tools
            max_steps: Maximum number of steps to execute
            planning_interval: If set, re-plan every N steps
            step_callback: Optional callback called after each step
        """
        self.toolbox = toolbox
        self.max_steps = max_steps
        self.planning_interval = planning_interval
        self.step_callback = step_callback
        self.steps: List[Step] = []

    def execute_step(
        self,
        step_number: int,
        tool_name: str,
        tool_arguments: Dict[str, Any],
        state: AgentState,
    ) -> Step:
        """
        Execute a single step.

        Args:
            step_number: Current step number
            tool_name: Name of tool to execute
            tool_arguments: Arguments for the tool
            state: Current agent state

        Returns:
            Step object with results
        """
        step = Step(
            step_number=step_number,
            action=tool_name,
            action_input=tool_arguments,
            observation=None,
            error=None,
        )

        try:
            # Substitute state variables in arguments
            resolved_args = self._resolve_arguments(tool_arguments, state)

            # Execute tool
            tool = self.toolbox.get_tool(tool_name)
            result = tool(**resolved_args)

            # Convert output to typed format
            step.observation = convert_output(result)

            # Update state
            state.add_observation(step.observation)
            state.increment_step()

        except Exception as e:
            step.error = str(e)
            state.increment_step()

        # Store step
        self.steps.append(step)

        # Call callback if provided
        if self.step_callback:
            self.step_callback(step)

        return step

    def _resolve_arguments(
        self, arguments: Dict[str, Any], state: AgentState
    ) -> Dict[str, Any]:
        """
        Resolve arguments by substituting state variable references.

        Args:
            arguments: Tool arguments (may contain variable references)
            state: Current state

        Returns:
            Resolved arguments
        """
        resolved = {}

        for key, value in arguments.items():
            # If value is a string that references a state variable
            if isinstance(value, str) and value.startswith("$"):
                var_name = value[1:]
                resolved[key] = state.get(var_name, value)
            else:
                resolved[key] = value

        return resolved

    def get_step_history(self) -> List[Dict[str, Any]]:
        """
        Get execution history as list of dictionaries.

        Returns:
            List of step dictionaries
        """
        return [
            {
                "step": step.step_number,
                "action": step.action,
                "input": step.action_input,
                "observation": str(step.observation),
                "error": step.error,
            }
            for step in self.steps
        ]

    def format_step_history(self) -> str:
        """
        Format step history as human-readable string.

        Returns:
            Formatted step history
        """
        lines = ["# Execution History\n"]

        for step in self.steps:
            lines.append(f"## Step {step.step_number}: {step.action}")

            if step.action_input:
                lines.append(f"Input: {step.action_input}")

            if step.error:
                lines.append(f"Error: {step.error}")
            else:
                obs_str = str(step.observation)
                if len(obs_str) > 200:
                    obs_str = obs_str[:200] + "..."
                lines.append(f"Observation: {obs_str}")

            lines.append("")

        return "\n".join(lines)

    def reset(self) -> None:
        """Reset execution history."""
        self.steps.clear()

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"MultiStepPattern(tools={len(self.toolbox)}, "
            f"max_steps={self.max_steps}, "
            f"steps_executed={len(self.steps)})"
        )


class StepExecutor:
    """
    Helper class for executing individual steps with tools.

    This provides a simplified interface for Claude to execute steps
    without needing to manage the full pattern.
    """

    def __init__(self, toolbox: Toolbox):
        """
        Initialize step executor.

        Args:
            toolbox: Toolbox containing available tools
        """
        self.toolbox = toolbox

    def execute(
        self,
        tool_name: str,
        arguments: Dict[str, Any],
        state: Optional[Dict[str, Any]] = None,
    ) -> Any:
        """
        Execute a single tool with given arguments.

        Args:
            tool_name: Name of tool to execute
            arguments: Tool arguments
            state: Optional state dictionary for variable resolution

        Returns:
            Tool execution result
        """
        # Resolve state variables if state provided
        if state:
            agent_state = AgentState(variables=state)
            arguments = self._resolve_arguments(arguments, agent_state)

        # Execute tool
        tool = self.toolbox.get_tool(tool_name)
        result = tool(**arguments)

        return convert_output(result)

    def _resolve_arguments(
        self, arguments: Dict[str, Any], state: AgentState
    ) -> Dict[str, Any]:
        """Resolve state variable references in arguments."""
        resolved = {}

        for key, value in arguments.items():
            if isinstance(value, str) and value.startswith("$"):
                var_name = value[1:]
                resolved[key] = state.get(var_name, value)
            else:
                resolved[key] = value

        return resolved
