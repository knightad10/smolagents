"""
Example 1: Using Claude Smolagents Patterns Library

This example demonstrates how to use the patterns library directly
without needing the full smolagents framework or MCP server.

Perfect for: Claude Code environment, Python scripts, notebooks
"""

from claude_smolagents import tool, Toolbox, MultiStepPattern, AgentState


# Define some custom tools using the @tool decorator
@tool(description="Fetch data from a URL", output_type="string")
def fetch_url(url: str) -> str:
    """
    Fetch data from a URL.

    Args:
        url: The URL to fetch
    """
    # In a real implementation, this would use requests
    return f"Data from {url}: Sample content here..."


@tool(description="Analyze text and extract insights", output_type="string")
def analyze_text(text: str, focus: str = "general") -> str:
    """
    Analyze text and extract insights.

    Args:
        text: The text to analyze
        focus: What to focus on (general, sentiment, keywords)
    """
    # Simplified analysis
    word_count = len(text.split())
    return f"Analysis ({focus}): {word_count} words. Sample insights..."


@tool(description="Generate a summary", output_type="string")
def summarize(text: str, max_length: int = 100) -> str:
    """
    Generate a summary of text.

    Args:
        text: Text to summarize
        max_length: Maximum length of summary
    """
    words = text.split()[:max_length]
    return " ".join(words) + "..."


@tool(description="Provide final answer", output_type="string")
def final_answer(answer: str) -> str:
    """
    Provide the final answer.

    Args:
        answer: The final answer
    """
    return answer


def main():
    print("=" * 60)
    print("Example 1: Basic Patterns Library Usage")
    print("=" * 60)

    # Create a toolbox with our tools
    toolbox = Toolbox([fetch_url, analyze_text, summarize, final_answer])

    print(f"\nToolbox created with {len(toolbox)} tools:")
    for tool_name in toolbox.list_tools():
        print(f"  - {tool_name}")

    # Display tool descriptions
    print("\n" + "=" * 60)
    print("Tool Descriptions:")
    print("=" * 60)
    print(toolbox.show_tool_descriptions(format="markdown"))

    # Create a multi-step pattern
    pattern = MultiStepPattern(toolbox=toolbox, max_steps=5)

    print("\n" + "=" * 60)
    print("Multi-Step Execution Example")
    print("=" * 60)

    # Create initial state
    state = AgentState()
    state.update(target_url="https://example.com/data")

    # Simulate multi-step execution
    # In practice, Claude would determine these steps

    # Step 1: Fetch data
    print("\n[Step 1] Fetching data...")
    step1 = pattern.execute_step(
        step_number=1,
        tool_name="fetch_url",
        tool_arguments={"url": "$target_url"},  # Reference state variable
        state=state,
    )
    print(f"Observation: {step1.observation}")

    # Step 2: Analyze the data
    print("\n[Step 2] Analyzing data...")
    state.set("fetched_data", str(step1.observation))
    step2 = pattern.execute_step(
        step_number=2,
        tool_name="analyze_text",
        tool_arguments={"text": "$fetched_data", "focus": "keywords"},
        state=state,
    )
    print(f"Observation: {step2.observation}")

    # Step 3: Create summary
    print("\n[Step 3] Creating summary...")
    step3 = pattern.execute_step(
        step_number=3,
        tool_name="summarize",
        tool_arguments={"text": "$fetched_data", "max_length": 50},
        state=state,
    )
    print(f"Observation: {step3.observation}")

    # Step 4: Final answer
    print("\n[Step 4] Providing final answer...")
    step4 = pattern.execute_step(
        step_number=4,
        tool_name="final_answer",
        tool_arguments={
            "answer": "Analysis complete. Data fetched, analyzed, and summarized successfully."
        },
        state=state,
    )
    print(f"Result: {step4.observation}")

    # Show execution history
    print("\n" + "=" * 60)
    print("Execution History:")
    print("=" * 60)
    print(pattern.format_step_history())

    # Show final state
    print("\n" + "=" * 60)
    print("Final State:")
    print("=" * 60)
    print(f"Steps executed: {state.step_count}")
    print(f"Variables: {list(state.variables.keys())}")
    print(f"Observations: {len(state.observations)}")


if __name__ == "__main__":
    main()
