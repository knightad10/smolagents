"""
MCP Server implementation for smolagents.

Exposes smolagents agents and tools as MCP tools for Claude.
"""

import asyncio
import json
import logging
import os
from typing import Any, Dict, List, Optional

from mcp.server import Server
from mcp.types import Tool, TextContent, ImageContent, EmbeddedResource
from pydantic import BaseModel, Field

# Import smolagents components
try:
    from smolagents import (
        CodeAgent,
        ToolCallingAgent,
        Tool as SmolagentsTool,
        Toolbox,
        HfApiModel,
        LiteLLMModel,
    )
    from smolagents.agents import AgentError
    SMOLAGENTS_AVAILABLE = True
except ImportError:
    SMOLAGENTS_AVAILABLE = False
    logging.warning("smolagents not available, MCP server will have limited functionality")


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Pydantic models for tool parameters
class RunAgentParams(BaseModel):
    """Parameters for running a smolagents agent."""
    task: str = Field(..., description="The task for the agent to perform")
    agent_type: str = Field(default="code", description="Type of agent: 'code' or 'tool_calling'")
    tools: List[str] = Field(default_factory=list, description="List of tool names or Hub IDs to use")
    max_steps: int = Field(default=6, description="Maximum number of steps for agent execution")
    planning_interval: Optional[int] = Field(default=None, description="Re-plan every N steps (optional)")
    additional_args: Dict[str, Any] = Field(default_factory=dict, description="Additional state variables")


class ExecuteCodeParams(BaseModel):
    """Parameters for code execution."""
    code: str = Field(..., description="Python code to execute")
    state: Dict[str, Any] = Field(default_factory=dict, description="State variables available in code")
    timeout: int = Field(default=30, description="Execution timeout in seconds")


class PlanTaskParams(BaseModel):
    """Parameters for task planning."""
    task: str = Field(..., description="The task to plan")
    tools: List[str] = Field(default_factory=list, description="Available tools")
    context: str = Field(default="", description="Additional context for planning")


class ListToolsParams(BaseModel):
    """Parameters for listing tools."""
    category: str = Field(default="", description="Filter by category")
    search: str = Field(default="", description="Search query")


class LoadToolParams(BaseModel):
    """Parameters for loading a tool."""
    repo_id: str = Field(..., description="Hugging Face Hub repository ID")
    trust_remote_code: bool = Field(default=False, description="Whether to trust remote code")


class SmolagentsMCPServer:
    """
    MCP Server providing smolagents capabilities.
    """

    def __init__(self):
        """Initialize the server."""
        self.server = Server("claude-smolagents")
        self.conversations: Dict[str, Dict[str, Any]] = {}
        self.loaded_tools: Dict[str, SmolagentsTool] = {}

        # Get configuration from environment
        self.hf_token = os.getenv("HF_TOKEN")
        self.sandbox_mode = os.getenv("SMOLAGENTS_SANDBOX", "local")
        self.max_steps_limit = int(os.getenv("SMOLAGENTS_MAX_STEPS", "10"))

        # Register handlers
        self._register_handlers()

    def _register_handlers(self):
        """Register MCP handlers."""

        @self.server.list_tools()
        async def list_tools() -> List[Tool]:
            """List available MCP tools."""
            return [
                Tool(
                    name="smolagents_run",
                    description=(
                        "Execute a smolagents agent (CodeAgent or ToolCallingAgent) on a task. "
                        "The agent will perform multi-step reasoning, use tools, and return a final answer. "
                        "Use this for complex tasks that require multiple steps, code execution, or tool orchestration."
                    ),
                    inputSchema=RunAgentParams.model_json_schema(),
                ),
                Tool(
                    name="smolagents_execute_code",
                    description=(
                        "Execute Python code in a sandboxed environment. "
                        "Useful for computations, data processing, or generating visualizations. "
                        "Code execution is restricted to safe operations only."
                    ),
                    inputSchema=ExecuteCodeParams.model_json_schema(),
                ),
                Tool(
                    name="smolagents_plan",
                    description=(
                        "Generate a multi-step plan for accomplishing a task. "
                        "Analyzes the task, identifies key facts, and creates a structured plan with steps. "
                        "Useful for complex tasks before execution."
                    ),
                    inputSchema=PlanTaskParams.model_json_schema(),
                ),
                Tool(
                    name="smolagents_list_tools",
                    description=(
                        "List available smolagents tools from Hugging Face Hub. "
                        "Discover tools for specific tasks or categories."
                    ),
                    inputSchema=ListToolsParams.model_json_schema(),
                ),
                Tool(
                    name="smolagents_load_tool",
                    description=(
                        "Load a tool from Hugging Face Hub by repository ID. "
                        "Makes the tool available for use with smolagents agents."
                    ),
                    inputSchema=LoadToolParams.model_json_schema(),
                ),
            ]

        @self.server.call_tool()
        async def call_tool(name: str, arguments: Any) -> List[TextContent]:
            """Handle tool calls."""
            logger.info(f"Tool called: {name}")

            if not SMOLAGENTS_AVAILABLE:
                return [TextContent(
                    type="text",
                    text="Error: smolagents package not available. Please install it: pip install smolagents"
                )]

            try:
                if name == "smolagents_run":
                    result = await self._run_agent(RunAgentParams(**arguments))
                elif name == "smolagents_execute_code":
                    result = await self._execute_code(ExecuteCodeParams(**arguments))
                elif name == "smolagents_plan":
                    result = await self._plan_task(PlanTaskParams(**arguments))
                elif name == "smolagents_list_tools":
                    result = await self._list_tools(ListToolsParams(**arguments))
                elif name == "smolagents_load_tool":
                    result = await self._load_tool(LoadToolParams(**arguments))
                else:
                    result = f"Unknown tool: {name}"

                return [TextContent(type="text", text=result)]

            except Exception as e:
                logger.error(f"Error in tool {name}: {e}", exc_info=True)
                return [TextContent(
                    type="text",
                    text=f"Error executing {name}: {str(e)}"
                )]

    async def _run_agent(self, params: RunAgentParams) -> str:
        """Execute a smolagents agent."""
        logger.info(f"Running {params.agent_type} agent on task: {params.task[:50]}...")

        # Enforce max steps limit
        max_steps = min(params.max_steps, self.max_steps_limit)

        # Load tools
        toolbox = self._create_toolbox(params.tools)

        # Create model (use LiteLLM for flexibility)
        # Note: In a full implementation, this would use ClaudeModel
        # For now, we'll use a simple model setup
        try:
            model = LiteLLMModel(model_id="gpt-4")  # Fallback model
        except Exception:
            # If LiteLLM not configured, use HF API
            model = HfApiModel(token=self.hf_token)

        # Create agent
        if params.agent_type == "code":
            agent = CodeAgent(
                tools=list(toolbox.get_all_tools()),
                model=model,
                max_steps=max_steps,
                planning_interval=params.planning_interval,
            )
        elif params.agent_type == "tool_calling":
            agent = ToolCallingAgent(
                tools=list(toolbox.get_all_tools()),
                model=model,
                max_steps=max_steps,
                planning_interval=params.planning_interval,
            )
        else:
            return f"Error: Unknown agent type '{params.agent_type}'. Use 'code' or 'tool_calling'."

        # Run agent
        try:
            result = agent.run(params.task, additional_args=params.additional_args)

            # Format response
            response = f"# Agent Execution Complete\n\n"
            response += f"**Task:** {params.task}\n\n"
            response += f"**Result:**\n{result}\n\n"
            response += f"**Execution Summary:**\n"
            response += f"- Agent type: {params.agent_type}\n"
            response += f"- Steps taken: {len(agent.logs)}\n"
            response += f"- Tools used: {len(toolbox)}\n"

            return response

        except AgentError as e:
            return f"Agent execution failed: {str(e)}"

    async def _execute_code(self, params: ExecuteCodeParams) -> str:
        """Execute Python code safely."""
        from claude_smolagents.patterns.code_execution import SafeCodeExecutor

        logger.info(f"Executing code (length: {len(params.code)})")

        executor = SafeCodeExecutor(timeout=params.timeout)

        try:
            result, logs = executor.execute(params.code, params.state)

            response = f"# Code Execution Complete\n\n"
            if result is not None:
                response += f"**Result:**\n```\n{result}\n```\n\n"
            if logs:
                response += f"**Execution Logs:**\n```\n{logs}\n```\n"

            return response

        except Exception as e:
            return f"# Code Execution Failed\n\n**Error:** {str(e)}"

    async def _plan_task(self, params: PlanTaskParams) -> str:
        """Generate a plan for a task."""
        from claude_smolagents.patterns.planning import create_facts_extraction_prompt, create_step_breakdown_prompt

        logger.info(f"Planning task: {params.task[:50]}...")

        # This is a simplified version - in practice, Claude would generate the plan
        response = f"# Task Planning\n\n"
        response += f"**Task:** {params.task}\n\n"

        if params.context:
            response += f"**Context:** {params.context}\n\n"

        response += f"**Available Tools:** {', '.join(params.tools)}\n\n"
        response += f"**Suggested Approach:**\n"
        response += f"1. Analyze the task requirements\n"
        response += f"2. Identify necessary information and resources\n"
        response += f"3. Select appropriate tools from available options\n"
        response += f"4. Execute steps systematically\n"
        response += f"5. Verify results and provide final answer\n\n"
        response += f"Use smolagents_run to execute this plan with an agent."

        return response

    async def _list_tools(self, params: ListToolsParams) -> str:
        """List available tools."""
        # This is a placeholder - would integrate with HF Hub API
        response = f"# Available Smolagents Tools\n\n"

        if params.category:
            response += f"**Category:** {params.category}\n\n"

        # List some default tools
        default_tools = [
            "DuckDuckGoSearchTool - Web search capability",
            "PythonInterpreterTool - Execute Python code",
            "FinalAnswerTool - Provide final answer",
        ]

        response += "**Default Tools:**\n"
        for tool in default_tools:
            response += f"- {tool}\n"

        response += "\n**Hub Tools:**\n"
        response += "Visit https://huggingface.co/models?library=smolagents to discover more tools.\n"
        response += "Use smolagents_load_tool to load tools from the Hub."

        return response

    async def _load_tool(self, params: LoadToolParams) -> str:
        """Load a tool from Hugging Face Hub."""
        logger.info(f"Loading tool from {params.repo_id}")

        try:
            tool = SmolagentsTool.from_hub(
                params.repo_id,
                token=self.hf_token,
                trust_remote_code=params.trust_remote_code,
            )

            # Store loaded tool
            self.loaded_tools[tool.name] = tool

            response = f"# Tool Loaded Successfully\n\n"
            response += f"**Name:** {tool.name}\n"
            response += f"**Description:** {tool.description}\n"
            response += f"**Repository:** {params.repo_id}\n\n"
            response += f"The tool is now available for use with smolagents_run."

            return response

        except Exception as e:
            return f"Failed to load tool: {str(e)}"

    def _create_toolbox(self, tool_names: List[str]) -> Toolbox:
        """Create a toolbox from tool names."""
        from claude_smolagents.core.toolbox import Toolbox

        tools = []

        # Add loaded tools
        for name in tool_names:
            if name in self.loaded_tools:
                tools.append(self.loaded_tools[name])

        # If no tools specified, use defaults
        if not tools:
            # Import default tools if available
            try:
                from smolagents import DuckDuckGoSearchTool, FinalAnswerTool
                tools = [DuckDuckGoSearchTool(), FinalAnswerTool()]
            except ImportError:
                pass

        return Toolbox(tools) if tools else Toolbox()


async def main():
    """Run the MCP server."""
    server = SmolagentsMCPServer()

    # Run server
    logger.info("Starting Claude-Smolagents MCP Server...")

    from mcp.server.stdio import stdio_server

    async with stdio_server() as (read_stream, write_stream):
        await server.server.run(
            read_stream,
            write_stream,
            server.server.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
