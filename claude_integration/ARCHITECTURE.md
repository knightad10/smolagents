# Claude-Smolagents Integration Architecture

## Overview

This document outlines the architecture for integrating smolagents capabilities into the Claude app ecosystem, enabling Claude to leverage multi-step reasoning, code execution, and the smolagents tool framework.

## Design Philosophy

**Core Principle**: Create a hybrid integration that:
1. Preserves Claude's conversational interface and strengths
2. Leverages smolagents' multi-step reasoning and tool orchestration
3. Provides multiple integration levels for different use cases
4. Maintains security and sandboxing for code execution

## Three-Layer Architecture

### Layer 1: Claude Patterns Library (Pure Python)

**Purpose**: Lightweight library implementing smolagents patterns for native Claude use

**Components**:
```
claude_smolagents/
├── core/
│   ├── tool.py              # Tool abstraction compatible with Claude
│   ├── toolbox.py           # Tool registry and management
│   ├── state.py             # State management across steps
│   └── types.py             # AgentText, AgentImage, AgentAudio types
├── patterns/
│   ├── multi_step.py        # Multi-step reasoning pattern
│   ├── planning.py          # Planning prompt templates
│   └── code_execution.py    # Safe code execution wrapper
├── prompts/
│   ├── templates.py         # Claude-optimized prompt templates
│   └── formatting.py        # Prompt formatting utilities
└── adapters/
    ├── claude_tool.py       # Convert Claude tools to smolagents Tool
    └── smolagents_tool.py   # Convert smolagents tools to Claude format
```

**Key Features**:
- No external agent runtime required
- Works in any Python environment (Claude Code, scripts, notebooks)
- Provides patterns and utilities, not a full agent framework
- Compatible with Claude's native tool calling

**Usage Example**:
```python
from claude_smolagents import Toolbox, MultiStepPattern, ClaudeTool

# Define tools using smolagents patterns
@ClaudeTool.from_function
def analyze_data(data: str) -> str:
    """Analyze the provided data and return insights."""
    # Implementation
    return insights

# Create toolbox
toolbox = Toolbox([analyze_data, search_web, execute_code])

# Use multi-step pattern
pattern = MultiStepPattern(
    toolbox=toolbox,
    max_steps=6,
    planning_interval=2
)

# Execute with state management
result = pattern.execute(
    task="Analyze this dataset and find trends",
    state={"data": dataset}
)
```

### Layer 2: Smolagents MCP Server

**Purpose**: Full-featured MCP server exposing smolagents agents and tools

**Architecture**:
```
claude-smolagents-mcp/
├── server.py                # MCP server implementation
├── agents/
│   ├── code_agent.py        # CodeAgent wrapper
│   ├── tool_calling_agent.py # ToolCallingAgent wrapper
│   └── managed_agent.py     # Multi-agent coordination
├── tools/
│   ├── registry.py          # Tool discovery and loading
│   ├── default_tools.py     # Smolagents default tools
│   └── custom_tools.py      # Custom tool integrations
├── execution/
│   ├── local_executor.py    # LocalPythonInterpreter wrapper
│   ├── sandbox.py           # E2B executor integration
│   └── safety.py            # Execution safety guards
└── models/
    └── claude_model.py      # Claude API integration for smolagents
```

**MCP Tools Exposed**:

1. **`smolagents_run`**
   - Execute a CodeAgent or ToolCallingAgent on a task
   - Parameters: task, agent_type, tools, max_steps, planning_interval
   - Returns: Final answer + execution logs

2. **`smolagents_execute_code`**
   - Execute Python code in sandboxed environment
   - Parameters: code, state_variables, timeout
   - Returns: Execution output + updated state

3. **`smolagents_plan`**
   - Generate a multi-step plan for a task
   - Parameters: task, available_tools, context
   - Returns: Structured plan with steps

4. **`smolagents_list_tools`**
   - List available smolagents tools from Hub
   - Parameters: category, search_query
   - Returns: Tool descriptions and hub IDs

5. **`smolagents_load_tool`**
   - Load a tool from Hugging Face Hub
   - Parameters: repo_id, trust_remote_code
   - Returns: Tool schema and availability

**MCP Resources**:
- `smolagents://agents/active` - Currently running agents
- `smolagents://tools/loaded` - Loaded tool registry
- `smolagents://execution/logs` - Execution history

**Configuration** (`claude_desktop_config.json`):
```json
{
  "mcpServers": {
    "smolagents": {
      "command": "uvx",
      "args": ["claude-smolagents-mcp"],
      "env": {
        "HF_TOKEN": "${HF_TOKEN}",
        "SMOLAGENTS_SANDBOX": "local",  // or "e2b"
        "SMOLAGENTS_MAX_STEPS": "10"
      }
    }
  }
}
```

### Layer 3: Integration Helpers & Utilities

**Purpose**: Bridge between Claude and smolagents ecosystems

**Components**:

1. **Tool Converters**:
```python
class ClaudeToSmolagentsTool:
    """Convert Claude MCP tool schema to smolagents Tool"""

    @staticmethod
    def convert(claude_tool_schema: dict) -> Tool:
        # Extract name, description, parameters
        # Map parameter types
        # Create Tool instance
        pass

class SmolagentsToClaudeTool:
    """Convert smolagents Tool to Claude tool format"""

    @staticmethod
    def convert(smolagents_tool: Tool) -> dict:
        # Create MCP-compatible schema
        # Map input types to JSON schema
        # Format descriptions
        pass
```

2. **Prompt Adapters**:
```python
class ClaudePromptAdapter:
    """Adapt smolagents prompts for Claude's strengths"""

    CODE_SYSTEM_PROMPT = """You are Claude, enhanced with smolagents capabilities.
You can execute multi-step reasoning tasks using tools and code execution.

Available tools:
{tool_descriptions}

To solve complex tasks:
1. Break down the task into steps
2. Use tools to gather information
3. Execute code when needed
4. Synthesize results

When ready to answer, call final_answer(answer="...")
"""

    @staticmethod
    def format_for_claude(smolagents_prompt: str, toolbox: Toolbox) -> str:
        # Adapt prompt style for Claude
        # Add Claude-specific instructions
        # Format tool descriptions
        pass
```

3. **Execution Wrappers**:
```python
class SafeCodeExecutor:
    """Wrap smolagents LocalPythonInterpreter with additional safety"""

    def __init__(self, allowed_imports=None, timeout=30):
        self.interpreter = LocalPythonInterpreter()
        self.allowed_imports = allowed_imports or DEFAULT_ALLOWED_IMPORTS
        self.timeout = timeout

    def execute(self, code: str, state: dict) -> tuple[Any, str]:
        # Validate code safety
        # Set resource limits
        # Execute with timeout
        # Return output and logs
        pass
```

## Integration Patterns

### Pattern 1: Claude with Smolagents Patterns (No MCP)

**Use Case**: Claude Code environment, direct Python scripting

```python
from claude_smolagents import Toolbox, MultiStepPattern, tool

@tool
def fetch_data(url: str) -> dict:
    """Fetch data from URL."""
    return requests.get(url).json()

@tool
def analyze(data: dict) -> str:
    """Analyze data and return insights."""
    # Analysis logic
    return insights

# Claude can use this pattern directly in code
toolbox = Toolbox([fetch_data, analyze])
pattern = MultiStepPattern(toolbox, max_steps=5)

result = pattern.execute(
    task="Fetch and analyze data from https://api.example.com/data"
)
print(result)
```

**Benefits**:
- No setup required, just Python imports
- Full control and transparency
- Works in any Claude Code session

### Pattern 2: Claude Delegating to Smolagents Agent (MCP)

**Use Case**: Complex multi-step tasks requiring full agent capabilities

```
User: "Analyze this large dataset, find anomalies, and create visualizations"

Claude: Let me use the smolagents agent for this complex analysis task.

[Calls smolagents_run tool]
{
  "task": "Analyze dataset.csv for anomalies and create visualizations",
  "agent_type": "code",
  "tools": ["python_interpreter", "data_analysis", "visualization"],
  "max_steps": 10,
  "planning_interval": 3
}

[Smolagents agent executes multi-step process]
Step 1: Load and inspect dataset
Step 2: Statistical analysis
Step 3: Anomaly detection algorithm
...
Step 8: Generate visualizations
Step 9: Compile report

[Returns results to Claude]

Claude: Here are the results from the analysis...
[Interprets and presents results to user]
```

**Benefits**:
- Leverages full smolagents agent loop
- Access to specialized tools from Hub
- Sandboxed code execution
- Claude can interpret and enhance results

### Pattern 3: Hybrid Approach

**Use Case**: Claude orchestrates, selectively uses smolagents for specific steps

```
User: "Research competitors and create a strategic analysis report"

Claude workflow:
1. [Native] Web research using Claude's tools → competitor list
2. [Smolagents MCP] Call smolagents_run to analyze financial data
3. [Native] Synthesize findings with Claude's reasoning
4. [Smolagents MCP] Call smolagents_execute_code to generate charts
5. [Native] Write final report with Claude
```

**Benefits**:
- Best tool for each job
- Claude maintains overall control and context
- Smolagents handles compute-intensive steps

## Security Considerations

### Code Execution Safety

1. **Default: LocalPythonInterpreter**
   - AST-based execution (no eval/exec)
   - Restricted imports whitelist
   - Resource limits (memory, CPU time)
   - No file system access outside working directory

2. **Optional: E2B Sandbox**
   - Full isolation in remote container
   - Network controls
   - Clean shutdown after execution
   - Require explicit opt-in

3. **Trust Model**:
   - Tools from Hub: Require `trust_remote_code=True` flag
   - User code: Always execute in sandbox
   - Generated code: Validate before execution

### Data Privacy

1. **Local Execution**: All data stays on user's machine
2. **HF Hub**: Only tool definitions loaded, not data
3. **MCP Protocol**: State managed locally in MCP server
4. **Audit Logs**: All tool calls and code execution logged

## State Management

### Conversation-Level State

```python
class StatefulMCPServer:
    """MCP server maintains state across tool calls within conversation"""

    def __init__(self):
        self.conversations = {}  # conversation_id -> state

    async def handle_tool_call(self, conversation_id, tool, args):
        # Retrieve or create state for this conversation
        state = self.conversations.get(conversation_id, {})

        # Execute with state
        result = execute_tool(tool, args, state)

        # Update state
        self.conversations[conversation_id] = result.updated_state

        return result
```

### File-Based Persistence

```python
# Store state between conversations
from claude_smolagents import StateManager

state_mgr = StateManager(storage_path="~/.smolagents/state")

# Save state
state_mgr.save("project_x", {
    "dataset": df,
    "analysis_results": results,
    "visualization": "plot.png"
})

# Load state in new conversation
state = state_mgr.load("project_x")
```

## Tool Ecosystem Integration

### Smolagents Tools → Claude

```python
# Load any smolagents tool from Hub
from smolagents import Tool
from claude_smolagents.adapters import SmolagentsToClaudeTool

# Load from Hub
tool = Tool.from_hub("username/my-analysis-tool")

# Convert to Claude-compatible format
claude_tool = SmolagentsToClaudeTool.convert(tool)

# Now usable by Claude via MCP
```

### Claude Tools → Smolagents

```python
# Expose Claude MCP tools to smolagents agents
from claude_smolagents.adapters import ClaudeToSmolagentsTool

# Get Claude tool from MCP
claude_tool_schema = get_mcp_tool("web_search")

# Convert to smolagents Tool
smolagents_tool = ClaudeToSmolagentsTool.convert(claude_tool_schema)

# Use in smolagents agent
agent = CodeAgent(tools=[smolagents_tool], ...)
```

## Model Integration

### ClaudeModel for Smolagents

```python
from smolagents import Model
from anthropic import Anthropic

class ClaudeModel(Model):
    """Use Claude as the LLM for smolagents agents"""

    def __init__(self, model_id="claude-sonnet-4-5-20250929", api_key=None):
        self.client = Anthropic(api_key=api_key)
        self.model_id = model_id

    def generate(self, messages, stop_sequences=None, grammar=None, max_tokens=4096):
        """Generate text completion"""
        response = self.client.messages.create(
            model=self.model_id,
            messages=self._convert_messages(messages),
            max_tokens=max_tokens,
            stop_sequences=stop_sequences or []
        )
        return response.content[0].text

    def get_tool_call(self, messages, available_tools, stop_sequences=None):
        """Generate tool call using Claude's native tool calling"""
        response = self.client.messages.create(
            model=self.model_id,
            messages=self._convert_messages(messages),
            tools=self._convert_tools(available_tools),
            tool_choice={"type": "any"}
        )

        # Extract tool call from response
        for block in response.content:
            if block.type == "tool_use":
                return block.name, block.input, block.id

        return None, None, None

    def _convert_messages(self, messages):
        """Convert smolagents message format to Claude format"""
        # Implementation
        pass

    def _convert_tools(self, tools):
        """Convert smolagents tools to Claude tool schema"""
        # Implementation
        pass
```

### Usage

```python
from smolagents import CodeAgent
from claude_smolagents.models import ClaudeModel

# Use Claude as the reasoning engine
model = ClaudeModel()

agent = CodeAgent(
    tools=[...],
    model=model,
    max_steps=10
)

result = agent.run("Complex task requiring multi-step reasoning")
```

## Implementation Phases

### Phase 1: Core Patterns Library
- [ ] Implement tool abstraction
- [ ] Create toolbox management
- [ ] Build state management
- [ ] Add type system (AgentText, etc.)
- [ ] Create multi-step pattern
- [ ] Add planning prompts
- [ ] Implement safe code executor
- [ ] Write adapters for tool conversion

### Phase 2: MCP Server
- [ ] Set up MCP server framework
- [ ] Implement smolagents_run tool
- [ ] Implement smolagents_execute_code tool
- [ ] Implement smolagents_plan tool
- [ ] Implement smolagents_list_tools tool
- [ ] Implement smolagents_load_tool tool
- [ ] Add state management across calls
- [ ] Implement resource management
- [ ] Add logging and monitoring

### Phase 3: Model Integration
- [ ] Implement ClaudeModel class
- [ ] Add message conversion logic
- [ ] Add tool schema conversion
- [ ] Test with smolagents agents
- [ ] Optimize for Claude's capabilities
- [ ] Add streaming support

### Phase 4: Testing & Documentation
- [ ] Unit tests for all components
- [ ] Integration tests for MCP server
- [ ] End-to-end tests with Claude
- [ ] Usage documentation
- [ ] Example notebooks
- [ ] Best practices guide
- [ ] Security audit

## Success Metrics

1. **Functionality**: Can execute all smolagents examples using Claude
2. **Usability**: 5-minute setup for basic usage
3. **Performance**: <2s latency for tool calls
4. **Safety**: 100% code execution sandboxing
5. **Compatibility**: Works with Claude Desktop and CLI

## Future Enhancements

1. **Visual Agent Debugger**: UI for inspecting agent execution
2. **Tool Marketplace**: Curated smolagents tools for common tasks
3. **Multi-Agent Workflows**: Coordinate multiple agents
4. **Persistent Memory**: Cross-conversation memory system
5. **Performance Optimization**: Caching, parallel execution
6. **Custom Execution Environments**: Docker, Kubernetes support

## Conclusion

This architecture provides multiple integration points:
- **Simple**: Import patterns library in Python
- **Intermediate**: Use MCP server for specific capabilities
- **Advanced**: Full model integration with smolagents agents

The design preserves Claude's strengths while adding smolagents' multi-step reasoning, tool orchestration, and code execution capabilities.
