# Example 3: Using the Smolagents MCP Server with Claude App

This example demonstrates how to use the Claude-Smolagents MCP server from the Claude Desktop or CLI app.

## Setup

### 1. Install the MCP Server

```bash
cd claude_integration/mcp_server
pip install -e .
```

### 2. Configure Claude Desktop

Add to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "smolagents": {
      "command": "python",
      "args": ["-m", "mcp_server.server"],
      "env": {
        "HF_TOKEN": "your_huggingface_token_here",
        "SMOLAGENTS_SANDBOX": "local",
        "SMOLAGENTS_MAX_STEPS": "10"
      }
    }
  }
}
```

### 3. Restart Claude Desktop

The MCP server will be loaded automatically.

## Usage Examples

### Example 1: Running a CodeAgent

In Claude Desktop, you can now use the smolagents tools:

```
User: Use smolagents to analyze this dataset and find patterns.

Claude: I'll use the smolagents_run tool to execute a CodeAgent that can analyze your dataset.

[Calls smolagents_run with parameters:]
{
  "task": "Load dataset.csv, perform statistical analysis, and identify patterns",
  "agent_type": "code",
  "tools": ["python_interpreter", "data_analysis"],
  "max_steps": 10,
  "planning_interval": 3
}

[Agent executes multiple steps, using code execution and tools]

Claude: The analysis is complete! Here are the key findings...
```

### Example 2: Safe Code Execution

```
User: Calculate the Fibonacci sequence up to the 20th number and create a visualization.

Claude: I'll use the smolagents_execute_code tool for safe Python execution.

[Calls smolagents_execute_code with parameters:]
{
  "code": "
def fibonacci(n):
    fib = [0, 1]
    for i in range(2, n):
        fib.append(fib[i-1] + fib[i-2])
    return fib

result = fibonacci(20)
print('Fibonacci sequence:', result)
result
  ",
  "state": {},
  "timeout": 30
}

Claude: Here's the result: [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233, 377, 610, 987, 1597, 2584, 4181]
```

### Example 3: Task Planning

```
User: I need to research competitors, analyze their pricing, and create a report. Can you plan this out?

Claude: Let me create a structured plan using smolagents.

[Calls smolagents_plan with parameters:]
{
  "task": "Research competitors, analyze pricing, create report",
  "tools": ["web_search", "data_analysis", "document_generation"],
  "context": "E-commerce company selling widgets"
}

Claude: Here's a structured plan:

1. Use web_search to identify top 5 competitors
2. Extract pricing information for each competitor
3. Use data_analysis to compare pricing strategies
4. Identify pricing patterns and opportunities
5. Generate comprehensive report with findings

Would you like me to execute this plan?
```

### Example 4: Loading Tools from Hugging Face Hub

```
User: Can you load the sentiment analysis tool from the Hub and use it?

Claude: I'll load the tool and make it available.

[Calls smolagents_load_tool with parameters:]
{
  "repo_id": "username/sentiment-analysis-tool",
  "trust_remote_code": true
}

Claude: Tool loaded successfully! Now I can use it in agent tasks.

[Calls smolagents_run with the loaded tool:]
{
  "task": "Analyze sentiment of customer reviews",
  "agent_type": "tool_calling",
  "tools": ["sentiment_analysis"],
  "max_steps": 5
}
```

## Available MCP Tools

The MCP server exposes these tools:

### 1. smolagents_run
Execute a full smolagents agent (CodeAgent or ToolCallingAgent) on a task.

**Parameters:**
- `task` (required): The task to perform
- `agent_type`: "code" or "tool_calling" (default: "code")
- `tools`: List of tool names to use
- `max_steps`: Maximum steps (default: 6)
- `planning_interval`: Re-plan every N steps (optional)
- `additional_args`: Extra state variables (optional)

### 2. smolagents_execute_code
Execute Python code in a sandboxed environment.

**Parameters:**
- `code` (required): Python code to execute
- `state`: State variables (optional)
- `timeout`: Execution timeout in seconds (default: 30)

### 3. smolagents_plan
Generate a multi-step plan for a task.

**Parameters:**
- `task` (required): The task to plan
- `tools`: Available tools
- `context`: Additional context (optional)

### 4. smolagents_list_tools
List available smolagents tools.

**Parameters:**
- `category`: Filter by category (optional)
- `search`: Search query (optional)

### 5. smolagents_load_tool
Load a tool from Hugging Face Hub.

**Parameters:**
- `repo_id` (required): Hub repository ID
- `trust_remote_code`: Whether to trust remote code (default: false)

## Integration Patterns

### Pattern 1: Claude Orchestrates, Smolagents Executes

```
User asks for complex analysis
  ↓
Claude breaks down the task
  ↓
Claude calls smolagents_run for compute-intensive steps
  ↓
Smolagents agent executes with multi-step reasoning
  ↓
Returns results to Claude
  ↓
Claude interprets and presents to user
```

### Pattern 2: Hybrid Approach

```
1. Claude: Initial research using native tools
2. Smolagents: Data processing and analysis
3. Claude: Synthesis and insights
4. Smolagents: Generate visualizations
5. Claude: Final report to user
```

### Pattern 3: Smolagents for Specialized Tasks

```
When user needs:
- Code execution (smolagents_execute_code)
- Multi-step reasoning (smolagents_run)
- Complex planning (smolagents_plan)
- Tool from Hub (smolagents_load_tool)

Claude delegates to appropriate smolagents MCP tool
```

## Benefits

1. **Safety**: Code execution in sandboxed environment
2. **Capabilities**: Access to smolagents tool ecosystem
3. **Multi-step Reasoning**: Structured agent execution
4. **Planning**: Built-in planning for complex tasks
5. **Extensibility**: Load tools from Hugging Face Hub

## Troubleshooting

### MCP Server Not Starting

Check that the Python path is correct in your config:
```bash
which python
# Use the full path in claude_desktop_config.json
```

### Smolagents Not Available

Install smolagents:
```bash
pip install smolagents
```

### Agent Execution Fails

Check the logs:
```bash
tail -f ~/.claude/logs/mcp-server-smolagents.log
```

### Tool Loading Fails

Ensure HF_TOKEN is set correctly:
```bash
export HF_TOKEN="your_token"
```

## Next Steps

- Explore available tools on Hugging Face Hub
- Create custom tools for your specific needs
- Experiment with different agent types and configurations
- Try combining Claude's native capabilities with smolagents
