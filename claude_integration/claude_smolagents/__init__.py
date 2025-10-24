"""
Claude-Smolagents Integration

A lightweight library that adapts smolagents patterns for use with Claude.
Provides tool abstractions, multi-step reasoning patterns, and execution utilities.
"""

from claude_smolagents.core.tool import Tool, tool
from claude_smolagents.core.toolbox import Toolbox
from claude_smolagents.core.state import StateManager, AgentState
from claude_smolagents.core.types import AgentText, AgentImage, AgentAudio
from claude_smolagents.patterns.multi_step import MultiStepPattern
from claude_smolagents.patterns.planning import PlanningPattern
from claude_smolagents.patterns.code_execution import SafeCodeExecutor

__version__ = "0.1.0"

__all__ = [
    # Core
    "Tool",
    "tool",
    "Toolbox",
    "StateManager",
    "AgentState",
    # Types
    "AgentText",
    "AgentImage",
    "AgentAudio",
    # Patterns
    "MultiStepPattern",
    "PlanningPattern",
    "SafeCodeExecutor",
]
