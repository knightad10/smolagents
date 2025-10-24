"""
Example 2: Using Claude as the Model for Smolagents

This example shows how to use ClaudeModel to power smolagents agents
with Claude's reasoning capabilities.

Perfect for: Running smolagents agents with Claude as the LLM backend
"""

import os
from smolagents import CodeAgent, ToolCallingAgent, tool


# Check for API key
if not os.getenv("ANTHROPIC_API_KEY"):
    print("Warning: ANTHROPIC_API_KEY not set. This example requires an Anthropic API key.")
    print("Set it with: export ANTHROPIC_API_KEY='your-key-here'")
    exit(1)

# Import ClaudeModel
from claude_smolagents.models import ClaudeModel


# Define some simple tools
@tool
def calculator(expression: str) -> float:
    """
    Evaluate a mathematical expression.

    Args:
        expression: Mathematical expression to evaluate
    """
    try:
        # Safe evaluation (in production, use a proper math parser)
        result = eval(expression, {"__builtins__": {}}, {})
        return float(result)
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def text_stats(text: str) -> dict:
    """
    Get statistics about a text.

    Args:
        text: Text to analyze
    """
    words = text.split()
    return {
        "characters": len(text),
        "words": len(words),
        "lines": len(text.split("\n")),
        "avg_word_length": sum(len(w) for w in words) / len(words) if words else 0,
    }


@tool
def final_answer(answer: str) -> str:
    """
    Provide the final answer.

    Args:
        answer: The final answer to the task
    """
    return answer


def example_code_agent():
    """Example using CodeAgent with Claude."""
    print("=" * 70)
    print("Example 2a: CodeAgent with Claude")
    print("=" * 70)

    # Create Claude model
    model = ClaudeModel(
        model_id="claude-sonnet-4-5-20250929",
        max_tokens=4096,
        temperature=0.7,
    )

    # Create tools
    tools = [calculator, text_stats, final_answer]

    # Create CodeAgent with Claude
    agent = CodeAgent(
        tools=tools,
        model=model,
        max_steps=6,
    )

    # Run a task
    task = "Calculate the sum of squares from 1 to 10, then tell me the word count of the result when written out."

    print(f"\nTask: {task}\n")
    print("Running agent...")
    print("-" * 70)

    try:
        result = agent.run(task)
        print("\n" + "=" * 70)
        print("Result:")
        print("=" * 70)
        print(result)

        print("\n" + "=" * 70)
        print("Execution Logs:")
        print("=" * 70)
        for i, log in enumerate(agent.logs):
            print(f"\nStep {i + 1}:")
            print(f"  Type: {type(log).__name__}")
            if hasattr(log, "content"):
                content = str(log.content)
                if len(content) > 200:
                    content = content[:200] + "..."
                print(f"  Content: {content}")

    except Exception as e:
        print(f"\nError: {str(e)}")


def example_tool_calling_agent():
    """Example using ToolCallingAgent with Claude."""
    print("\n\n" + "=" * 70)
    print("Example 2b: ToolCallingAgent with Claude")
    print("=" * 70)

    # Create Claude model
    model = ClaudeModel(
        model_id="claude-sonnet-4-5-20250929",
        max_tokens=4096,
    )

    # Create tools
    tools = [calculator, text_stats, final_answer]

    # Create ToolCallingAgent with Claude
    agent = ToolCallingAgent(
        tools=tools,
        model=model,
        max_steps=6,
    )

    # Run a task
    task = "What is 15% of 240? Then calculate how many characters are in your answer."

    print(f"\nTask: {task}\n")
    print("Running agent...")
    print("-" * 70)

    try:
        result = agent.run(task)
        print("\n" + "=" * 70)
        print("Result:")
        print("=" * 70)
        print(result)

    except Exception as e:
        print(f"\nError: {str(e)}")


def example_with_planning():
    """Example using Claude with planning."""
    print("\n\n" + "=" * 70)
    print("Example 2c: Agent with Planning")
    print("=" * 70)

    # Create Claude model
    model = ClaudeModel(model_id="claude-sonnet-4-5-20250929")

    # Create tools
    tools = [calculator, text_stats, final_answer]

    # Create agent with planning
    agent = CodeAgent(
        tools=tools,
        model=model,
        max_steps=10,
        planning_interval=3,  # Re-plan every 3 steps
    )

    # Run a complex task
    task = """
    Calculate these values:
    1. The sum of numbers from 1 to 100
    2. The average of that sum
    3. The square root of the average (approximate)

    Then provide a summary with word count.
    """

    print(f"\nTask: {task}\n")
    print("Running agent with planning...")
    print("-" * 70)

    try:
        result = agent.run(task)
        print("\n" + "=" * 70)
        print("Result:")
        print("=" * 70)
        print(result)

        print("\n" + "=" * 70)
        print(f"Total steps executed: {len(agent.logs)}")
        print("=" * 70)

    except Exception as e:
        print(f"\nError: {str(e)}")


def main():
    """Run all examples."""
    print("\n" + "=" * 70)
    print("Claude + Smolagents Integration Examples")
    print("=" * 70)
    print("\nThese examples show how to use Claude as the LLM backend")
    print("for smolagents agents, leveraging Claude's reasoning capabilities.\n")

    # Run examples
    try:
        example_code_agent()
    except Exception as e:
        print(f"CodeAgent example failed: {e}")

    try:
        example_tool_calling_agent()
    except Exception as e:
        print(f"ToolCallingAgent example failed: {e}")

    try:
        example_with_planning()
    except Exception as e:
        print(f"Planning example failed: {e}")

    print("\n" + "=" * 70)
    print("Examples Complete!")
    print("=" * 70)


if __name__ == "__main__":
    main()
