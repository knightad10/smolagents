# Quick Start Guide: Claude-Smolagents Integration

Get up and running with smolagents in Claude in under 5 minutes!

## Choose Your Path

### 🚀 Fastest: MCP Server (Claude Desktop Users)

**Best for:** Claude Desktop or CLI app users who want immediate access to smolagents capabilities.

**Time:** 2 minutes

1. **Install:**
   ```bash
   cd claude_integration/mcp_server
   pip install -e .
   ```

2. **Configure** (`~/.config/claude/claude_desktop_config.json` on Mac/Linux or `%APPDATA%\Claude\claude_desktop_config.json` on Windows):
   ```json
   {
     "mcpServers": {
       "smolagents": {
         "command": "python",
         "args": ["-m", "mcp_server.server"]
       }
     }
   }
   ```

3. **Restart Claude Desktop**

4. **Try it:**
   ```
   Hey Claude, use smolagents to calculate the factorial of 20
   and then analyze the number of digits in the result.
   ```

   Claude will use the `smolagents_run` tool automatically!

---

### 🐍 Simple: Patterns Library (Python Users)

**Best for:** Developers using Claude Code or writing Python scripts.

**Time:** 3 minutes

1. **Install:**
   ```bash
   cd claude_integration
   pip install -e claude_smolagents/
   ```

2. **Create a script:**
   ```python
   from claude_smolagents import tool, Toolbox, StepExecutor

   @tool
   def greet(name: str) -> str:
       """Greet someone."""
       return f"Hello, {name}!"

   # Create toolbox
   toolbox = Toolbox([greet])

   # Execute tool
   executor = StepExecutor(toolbox)
   result = executor.execute("greet", {"name": "World"})
   print(result)
   ```

3. **Run:**
   ```bash
   python my_script.py
   ```

---

### 🔬 Advanced: Full Integration (Power Users)

**Best for:** Developers who want to use Claude as the LLM for smolagents agents.

**Time:** 5 minutes

1. **Install everything:**
   ```bash
   pip install anthropic smolagents
   cd claude_integration
   pip install -e claude_smolagents/
   ```

2. **Set API key:**
   ```bash
   export ANTHROPIC_API_KEY="your-key-here"
   ```

3. **Create an agent:**
   ```python
   from claude_smolagents.models import ClaudeModel
   from smolagents import CodeAgent, tool

   @tool
   def calculate(expr: str) -> float:
       """Evaluate math expression."""
       return eval(expr)

   @tool
   def final_answer(answer: str) -> str:
       """Provide final answer."""
       return answer

   # Use Claude as the model
   model = ClaudeModel()

   # Create agent
   agent = CodeAgent(
       tools=[calculate, final_answer],
       model=model,
       max_steps=6
   )

   # Run task
   result = agent.run("What is 123 * 456 + 789?")
   print(result)
   ```

4. **Run:**
   ```bash
   python my_agent.py
   ```

---

## Common Tasks

### Task: Execute Python Code Safely

**Using MCP Server:**
```
User: Use smolagents to calculate the Fibonacci sequence up to 20

Claude: [Calls smolagents_execute_code]
```

**Using Patterns Library:**
```python
from claude_smolagents.patterns import SafeCodeExecutor

executor = SafeCodeExecutor()
result, logs = executor.execute("""
def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a

result = [fib(i) for i in range(20)]
print(result)
""")
```

### Task: Multi-Step Reasoning

**Using MCP Server:**
```
User: Use smolagents to research, analyze, and summarize AI trends

Claude: [Calls smolagents_run with task and tools]
```

**Using Patterns Library:**
```python
from claude_smolagents import MultiStepPattern, Toolbox, AgentState

pattern = MultiStepPattern(toolbox, max_steps=10)
state = AgentState()

# Step 1
pattern.execute_step(1, "research", {"topic": "AI"}, state)

# Step 2
pattern.execute_step(2, "analyze", {"data": "$research_results"}, state)

# Step 3
pattern.execute_step(3, "summarize", {"analysis": "$analysis"}, state)
```

### Task: Load Hub Tools

**Using MCP Server:**
```
User: Load the sentiment analysis tool from Hub

Claude: [Calls smolagents_load_tool]
{
  "repo_id": "cardiffnlp/twitter-roberta-base-sentiment",
  "trust_remote_code": true
}
```

**Using Python:**
```python
from smolagents import Tool

tool = Tool.from_hub("cardiffnlp/twitter-roberta-base-sentiment")
```

### Task: Create Custom Tools

**Simple function:**
```python
from claude_smolagents import tool

@tool
def my_tool(input: str, option: int = 5) -> str:
    """
    My custom tool.

    Args:
        input: The input string
        option: An optional number
    """
    return f"Processed: {input} with option {option}"
```

**Class-based:**
```python
from claude_smolagents import Tool

class MyTool(Tool):
    name = "my_tool"
    description = "Does something useful"
    inputs = {
        "query": {"type": "string", "description": "Search query"}
    }
    output_type = "string"

    def forward(self, query: str) -> str:
        # Implementation
        return f"Results for: {query}"
```

---

## Troubleshooting

### MCP Server Not Working

**Check Python path:**
```bash
which python  # Use this full path in config
```

**Check installation:**
```bash
python -m mcp_server.server --help
```

**Check logs:**
```bash
tail -f ~/.claude/logs/mcp-server-smolagents.log
```

### Import Errors

**Install dependencies:**
```bash
# For patterns library
pip install -e claude_smolagents/

# For MCP server
pip install -e mcp_server/

# For ClaudeModel
pip install anthropic

# For full smolagents
pip install smolagents
```

### API Key Issues

**Set environment variable:**
```bash
export ANTHROPIC_API_KEY="your-key"
export HF_TOKEN="your-hf-token"  # For Hub tools
```

**Or pass directly:**
```python
model = ClaudeModel(api_key="your-key")
```

### Code Execution Fails

**Check allowed imports:**
```python
from claude_smolagents.patterns import SafeCodeExecutor

executor = SafeCodeExecutor(
    allowed_imports=["math", "json", "re", "datetime"]
)
```

**Or use E2B for full sandbox:**
```python
# Requires E2B setup
from smolagents import E2BExecutor
```

---

## Next Steps

Once you're up and running:

1. **Explore examples:** Check out `examples/` directory
2. **Read architecture:** See `ARCHITECTURE.md` for design details
3. **Create custom tools:** Build tools for your specific needs
4. **Try different agents:** Experiment with CodeAgent vs ToolCallingAgent
5. **Add planning:** Use `planning_interval` for complex tasks

## Getting Help

- **Examples:** See `examples/` directory
- **Documentation:** Read `README.md` and `ARCHITECTURE.md`
- **Debugging:** Check logs and error messages
- **Community:** Open issues with questions

---

**Happy building! 🚀**
