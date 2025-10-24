# Claude-Smolagents Integration

**Bring smolagents' multi-step reasoning and tool orchestration to Claude**

This integration enables Claude to leverage the powerful capabilities of the [smolagents](https://github.com/huggingface/smolagents) framework, including:

- 🤖 Multi-step reasoning with planning
- 🛠️ Rich tool ecosystem from Hugging Face Hub
- 💻 Safe code execution in sandboxed environments
- 🔄 State management across execution steps
- 🎯 Structured agent workflows

## What's Included?

This integration provides three complementary ways to use smolagents with Claude:

### 1. **Core Patterns Library** (`claude_smolagents/`)
Lightweight Python library with smolagents patterns adapted for Claude.

- ✅ No dependencies on full smolagents framework
- ✅ Works in any Python environment (Claude Code, notebooks, scripts)
- ✅ Tool abstraction compatible with both Claude and smolagents
- ✅ Multi-step execution patterns
- ✅ Safe code execution utilities

**Use when:** You want to use smolagents patterns directly in your Python code.

### 2. **MCP Server** (`mcp_server/`)
Full-featured MCP server exposing smolagents capabilities to Claude Desktop/CLI.

- ✅ Run CodeAgent and ToolCallingAgent from Claude
- ✅ Execute Python code safely
- ✅ Generate task plans
- ✅ Load tools from Hugging Face Hub
- ✅ Manage state across conversations

**Use when:** You want to access smolagents from Claude Desktop or Claude CLI app.

### 3. **ClaudeModel Integration** (`claude_smolagents/models/`)
Use Claude as the reasoning engine for smolagents agents.

- ✅ Power smolagents agents with Claude's reasoning
- ✅ Native tool calling support
- ✅ Compatible with all smolagents agent types
- ✅ Streaming support

**Use when:** You want to run smolagents agents powered by Claude's LLM capabilities.

## Quick Start

### Option A: Patterns Library

```python
from claude_smolagents import tool, Toolbox, MultiStepPattern

# Define tools
@tool
def calculate(expression: str) -> float:
    """Evaluate a math expression."""
    return eval(expression)

@tool
def final_answer(answer: str) -> str:
    """Provide the final answer."""
    return answer

# Create toolbox and pattern
toolbox = Toolbox([calculate, final_answer])
pattern = MultiStepPattern(toolbox, max_steps=5)

# Execute steps (Claude determines these)
from claude_smolagents import AgentState
state = AgentState()

pattern.execute_step(
    step_number=1,
    tool_name="calculate",
    tool_arguments={"expression": "2 + 2"},
    state=state
)
# ... more steps ...
```

### Option B: MCP Server

1. **Install:**
   ```bash
   cd mcp_server
   pip install -e .
   ```

2. **Configure Claude Desktop** (`claude_desktop_config.json`):
   ```json
   {
     "mcpServers": {
       "smolagents": {
         "command": "python",
         "args": ["-m", "mcp_server.server"],
         "env": {
           "HF_TOKEN": "your_token",
           "SMOLAGENTS_SANDBOX": "local"
         }
       }
     }
   }
   ```

3. **Use from Claude:**
   ```
   User: Use smolagents to analyze this data.

   Claude: [Calls smolagents_run tool]
   {
     "task": "Analyze dataset and find patterns",
     "agent_type": "code",
     "max_steps": 10
   }
   ```

### Option C: Claude-Powered Agents

```python
from claude_smolagents.models import ClaudeModel
from smolagents import CodeAgent, tool

# Create tools
@tool
def search(query: str) -> str:
    """Search the web."""
    return f"Results for: {query}"

# Use Claude as the model
model = ClaudeModel(
    model_id="claude-sonnet-4-5-20250929",
    api_key="your-api-key"
)

# Create agent powered by Claude
agent = CodeAgent(
    tools=[search],
    model=model,
    max_steps=6
)

# Run task
result = agent.run("Research AI trends and summarize findings")
print(result)
```

## Installation

### Core Library

```bash
cd claude_integration
pip install -e claude_smolagents/
```

**Dependencies:**
- Python >= 3.10
- No required dependencies (fully standalone)

**Optional:**
- `smolagents` - For smolagents tool compatibility
- `anthropic` - For ClaudeModel

### MCP Server

```bash
cd claude_integration/mcp_server
pip install -e .
```

**Dependencies:**
- `mcp >= 0.9.0`
- `smolagents >= 1.0.0`
- `anthropic >= 0.40.0`

### Full Installation

```bash
# Install everything
pip install -e claude_smolagents/
pip install -e mcp_server/
pip install anthropic smolagents
```

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     Claude App                          │
│  (Desktop / CLI / Code)                                 │
└───────────┬─────────────────────────────────────────────┘
            │
            ├─────────────┐
            │             │
            ▼             ▼
    ┌───────────┐  ┌──────────────┐
    │ Patterns  │  │  MCP Server  │
    │ Library   │  │              │
    └─────┬─────┘  └──────┬───────┘
          │                │
          └────────┬───────┘
                   │
                   ▼
          ┌────────────────┐
          │  Smolagents    │
          │  Framework     │
          │                │
          │ - Agents       │
          │ - Tools        │
          │ - Execution    │
          └────────────────┘
                   ▲
                   │
          ┌────────┴────────┐
          │  ClaudeModel    │
          │  (LLM Backend)  │
          └─────────────────┘
```

## Features

### Multi-Step Reasoning

Execute complex tasks through structured multi-step workflows:

```python
from claude_smolagents import MultiStepPattern, Toolbox

pattern = MultiStepPattern(
    toolbox=toolbox,
    max_steps=10,
    planning_interval=3  # Re-plan every 3 steps
)

# Execute steps systematically
for step in range(max_steps):
    result = pattern.execute_step(...)
    if is_complete(result):
        break
```

### Safe Code Execution

Run Python code in a restricted environment:

```python
from claude_smolagents.patterns import SafeCodeExecutor

executor = SafeCodeExecutor(
    allowed_imports=["math", "statistics", "json"],
    timeout=30
)

result, logs = executor.execute("""
import math
result = math.sqrt(144)
print(f"Square root: {result}")
""")
```

### Tool Ecosystem

Access tools from Hugging Face Hub:

```python
from smolagents import Tool

# Load tool from Hub
tool = Tool.from_hub("username/my-tool")

# Use with agents
agent = CodeAgent(tools=[tool], model=model)
```

### State Management

Maintain state across execution steps:

```python
from claude_smolagents import AgentState, StateManager

# In-memory state
state = AgentState()
state.set("data", my_data)
state.add_observation("Found 100 records")

# Persistent state
manager = StateManager(storage_path="~/.smolagents/state")
manager.save("project_x", state)

# Load in new session
state = manager.load("project_x")
```

## Use Cases

### 1. Data Analysis Workflows

```python
# Claude orchestrates, smolagents executes
task = """
Load sales_data.csv
Calculate monthly trends
Identify anomalies
Generate visualization
Create executive summary
"""

result = agent.run(task)
```

### 2. Research and Synthesis

```
User: Research AI developments in 2024 and create a report

Claude:
1. [Native] Search recent AI news
2. [Smolagents] Analyze and extract key themes
3. [Native] Synthesize findings
4. [Smolagents] Generate charts
5. [Native] Write final report
```

### 3. Code Generation and Testing

```python
task = """
Create a Python function to validate email addresses
Write comprehensive tests
Run tests and ensure they pass
Document the function
"""

agent = CodeAgent(tools=dev_tools, model=claude_model)
result = agent.run(task)
```

### 4. Complex Calculations

```
Use smolagents_execute_code to:
- Solve differential equations
- Process large datasets
- Generate visualizations
- Run simulations
```

## Examples

See the `examples/` directory for detailed examples:

- **example_1_basic_patterns.py** - Using the patterns library
- **example_2_claude_model.py** - Using Claude as the LLM backend
- **example_3_mcp_server.md** - Using the MCP server from Claude app

## Documentation

- **[ARCHITECTURE.md](./ARCHITECTURE.md)** - Detailed architecture and design decisions
- **[examples/](./examples/)** - Usage examples and tutorials
- **API docs** - See docstrings in source code

## Development

### Running Examples

```bash
# Example 1: Patterns library
python examples/example_1_basic_patterns.py

# Example 2: Claude model (requires ANTHROPIC_API_KEY)
export ANTHROPIC_API_KEY="your-key"
python examples/example_2_claude_model.py

# Example 3: MCP server (use from Claude Desktop)
# See examples/example_3_mcp_server.md
```

### Testing

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest
```

### Project Structure

```
claude_integration/
├── ARCHITECTURE.md              # Detailed architecture docs
├── README.md                    # This file
├── claude_smolagents/           # Core patterns library
│   ├── core/                    # Core abstractions
│   │   ├── tool.py             # Tool abstraction
│   │   ├── toolbox.py          # Tool management
│   │   ├── state.py            # State management
│   │   └── types.py            # Agent types
│   ├── patterns/               # Execution patterns
│   │   ├── multi_step.py       # Multi-step reasoning
│   │   ├── planning.py         # Planning utilities
│   │   └── code_execution.py   # Safe code execution
│   ├── prompts/                # Prompt templates
│   │   └── templates.py        # Claude-optimized prompts
│   ├── adapters/               # Format converters
│   │   └── tool_adapter.py     # Tool format conversion
│   └── models/                 # Model integrations
│       └── claude_model.py     # Claude as LLM backend
├── mcp_server/                 # MCP server
│   ├── pyproject.toml
│   └── mcp_server/
│       └── server.py           # MCP server implementation
└── examples/                   # Usage examples
    ├── example_1_basic_patterns.py
    ├── example_2_claude_model.py
    └── example_3_mcp_server.md
```

## Roadmap

- [ ] Visual agent debugger
- [ ] Additional execution backends (Docker, Kubernetes)
- [ ] Tool marketplace integration
- [ ] Multi-agent workflows
- [ ] Persistent memory system
- [ ] Performance optimizations (caching, parallel execution)

## Contributing

Contributions welcome! This is an integration project demonstrating how to adapt smolagents for Claude.

## License

This integration code is provided as-is for demonstration purposes.
Smolagents is licensed under Apache 2.0 by Hugging Face.

## Acknowledgments

Built on top of the excellent [smolagents](https://github.com/huggingface/smolagents) framework by Hugging Face.

## Support

For issues or questions:
- Check the examples and documentation
- Review the architecture document
- Open an issue with details

---

**Made with Claude Code** 🤖
