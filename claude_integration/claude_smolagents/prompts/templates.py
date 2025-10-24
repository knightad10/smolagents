"""
Prompt templates adapted for Claude.

Provides prompts optimized for Claude's capabilities and style.
"""

from typing import Optional
from claude_smolagents.core.toolbox import Toolbox


CLAUDE_SYSTEM_PROMPT = """You are Claude, enhanced with multi-step reasoning capabilities.

You can solve complex tasks by breaking them down into steps and using available tools.

## Available Tools

{tool_descriptions}

## How to Use Tools

For each step of your reasoning:
1. Think about what needs to be done
2. Choose the appropriate tool
3. Provide the tool call in this format:

Tool: tool_name
Arguments:
{{
  "arg1": "value1",
  "arg2": "value2"
}}

4. Wait for the observation
5. Continue to the next step or provide final answer

## Completing the Task

When you have enough information to answer the question or complete the task, use the final_answer tool:

Tool: final_answer
Arguments:
{{
  "answer": "Your comprehensive answer here"
}}

## Guidelines

- Break complex tasks into clear, logical steps
- Use tools to gather information and perform actions
- Keep track of what you've learned in previous steps
- If a tool fails, try an alternative approach
- Be thorough and accurate in your final answer
"""


CODE_EXECUTION_PROMPT = """You are Claude with code execution capabilities.

You can write and execute Python code to solve problems. The code will be executed in a safe, sandboxed environment.

## Available Tools

{tool_descriptions}

## Code Execution

When you need to write code:

Tool: execute_code
Arguments:
{{
  "code": "your python code here"
}}

The code will be executed and you'll receive the output.

## Allowed Operations

- Standard Python operations and data structures
- Allowed imports: {allowed_imports}
- Math, string, and data manipulation operations
- No file system access (unless explicitly provided)
- No network access
- No subprocess execution

## State Variables

You can reference state variables in your code:
- Variables are available as local variables
- You can create new variables that persist across steps

## Guidelines

- Write clear, well-commented code
- Handle errors gracefully
- Use print statements to show intermediate results
- Store important results in variables for later use
- Use final_answer when you have the solution
"""


PLANNING_SYSTEM_PROMPT = """You are Claude with advanced planning capabilities.

For complex tasks, you create a plan before execution and update it as you learn.

## Planning Process

1. **Initial Facts**: Extract key facts about the task
2. **Create Plan**: Break down into clear steps
3. **Execute Steps**: Work through the plan systematically
4. **Update Plan**: Revise based on observations
5. **Final Answer**: Synthesize results

## Available Tools

{tool_descriptions}

## Task Execution

For each task:
1. Analyze and extract facts
2. Create an initial plan
3. Execute steps using tools
4. Update plan if needed
5. Provide final answer

Use the planning_update tool every {planning_interval} steps to revise your plan.

## Guidelines

- Be systematic and organized
- Adapt your plan based on new information
- Keep track of progress
- Don't hesitate to revise the plan
- Ensure final answer addresses the original task
"""


def format_tool_prompt(
    toolbox: Toolbox,
    template: str = CLAUDE_SYSTEM_PROMPT,
    include_examples: bool = False,
) -> str:
    """
    Format a prompt template with tool descriptions.

    Args:
        toolbox: Toolbox containing available tools
        template: Prompt template (must include {tool_descriptions})
        include_examples: Whether to include usage examples

    Returns:
        Formatted prompt string
    """
    # Get tool descriptions
    tool_descriptions = toolbox.show_tool_descriptions(format="plain")

    # Format template
    prompt = template.format(tool_descriptions=tool_descriptions)

    # Add examples if requested
    if include_examples:
        prompt += "\n\n" + _get_tool_examples(toolbox)

    return prompt


def format_code_execution_prompt(
    toolbox: Toolbox,
    allowed_imports: Optional[list] = None,
) -> str:
    """
    Format code execution prompt with allowed imports.

    Args:
        toolbox: Toolbox containing available tools
        allowed_imports: List of allowed import modules

    Returns:
        Formatted prompt string
    """
    if allowed_imports is None:
        from claude_smolagents.patterns.code_execution import SafeCodeExecutor
        allowed_imports = SafeCodeExecutor.DEFAULT_ALLOWED_IMPORTS

    tool_descriptions = toolbox.show_tool_descriptions(format="plain")
    imports_str = ", ".join(allowed_imports)

    return CODE_EXECUTION_PROMPT.format(
        tool_descriptions=tool_descriptions,
        allowed_imports=imports_str,
    )


def format_planning_prompt(
    toolbox: Toolbox,
    planning_interval: int = 3,
) -> str:
    """
    Format planning prompt with planning interval.

    Args:
        toolbox: Toolbox containing available tools
        planning_interval: Number of steps between plan updates

    Returns:
        Formatted prompt string
    """
    tool_descriptions = toolbox.show_tool_descriptions(format="plain")

    return PLANNING_SYSTEM_PROMPT.format(
        tool_descriptions=tool_descriptions,
        planning_interval=planning_interval,
    )


def _get_tool_examples(toolbox: Toolbox) -> str:
    """Generate example usage for tools."""
    examples = ["## Example Usage\n"]

    # Get first few tools as examples
    for tool in list(toolbox)[:3]:
        examples.append(f"### Example: {tool.name}\n")
        examples.append("```")
        examples.append(f"Tool: {tool.name}")
        examples.append("Arguments:")
        examples.append("{")

        for param_name, param_schema in tool.inputs.items():
            example_value = _get_example_value(param_schema["type"])
            examples.append(f'  "{param_name}": {example_value},')

        examples.append("}")
        examples.append("```\n")

    return "\n".join(examples)


def _get_example_value(param_type: str) -> str:
    """Get an example value for a parameter type."""
    examples = {
        "string": '"example text"',
        "integer": "42",
        "number": "3.14",
        "boolean": "true",
        "array": '["item1", "item2"]',
        "object": '{"key": "value"}',
    }
    return examples.get(param_type, '"example"')


# Conversation templates
USER_TASK_TEMPLATE = """Task: {task}

{context}"""


STEP_RESULT_TEMPLATE = """Step {step_number} completed.

Tool: {tool_name}
Result: {result}
"""


ERROR_TEMPLATE = """Error in step {step_number}:

Tool: {tool_name}
Error: {error}

Please try an alternative approach.
"""


FINAL_ANSWER_TEMPLATE = """Task completed successfully!

{answer}

Execution summary:
- Total steps: {total_steps}
- Tools used: {tools_used}
"""
