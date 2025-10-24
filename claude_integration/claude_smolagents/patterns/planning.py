"""
Planning pattern for complex multi-step tasks.

Provides prompt templates and utilities for task planning.
"""

from typing import Dict, List, Optional
from dataclasses import dataclass


@dataclass
class Plan:
    """Represents a plan for executing a task."""

    facts: List[str]
    steps: List[str]
    remaining_steps: int

    def __repr__(self) -> str:
        return f"Plan({self.remaining_steps} steps remaining)"

    def to_dict(self) -> Dict:
        """Convert plan to dictionary."""
        return {
            "facts": self.facts,
            "steps": self.steps,
            "remaining_steps": self.remaining_steps,
        }


class PlanningPattern:
    """
    Planning pattern for breaking down complex tasks.

    Provides templates and utilities for creating and updating plans.
    """

    PLANNING_PROMPT = """You are working on the following task:
{task}

Available tools:
{tool_descriptions}

Please create a plan to accomplish this task. Your plan should:
1. List key facts about the task
2. Break the task into clear, actionable steps
3. Specify which tools to use for each step

Format your response as:

**Facts:**
- Fact 1
- Fact 2
...

**Plan:**
1. Step 1 (using tool X)
2. Step 2 (using tool Y)
..."""

    UPDATE_PLANNING_PROMPT = """You are executing the following task:
{task}

Original plan:
{original_plan}

Steps completed so far:
{completed_steps}

Current observations:
{observations}

Please update your plan based on progress so far. Provide:
1. Updated facts (what have we learned?)
2. Remaining steps to complete the task

Format your response as:

**Updated Facts:**
- Fact 1
- Fact 2
...

**Remaining Steps:**
1. Step 1
2. Step 2
..."""

    def __init__(self, toolbox=None):
        """
        Initialize planning pattern.

        Args:
            toolbox: Optional toolbox for tool descriptions
        """
        self.toolbox = toolbox

    def create_planning_prompt(self, task: str) -> str:
        """
        Create a prompt for initial planning.

        Args:
            task: The task to plan for

        Returns:
            Planning prompt string
        """
        tool_descriptions = ""
        if self.toolbox:
            tool_descriptions = self.toolbox.show_tool_descriptions(format="plain")

        return self.PLANNING_PROMPT.format(
            task=task, tool_descriptions=tool_descriptions
        )

    def create_update_prompt(
        self,
        task: str,
        original_plan: Plan,
        completed_steps: List[str],
        observations: List[str],
    ) -> str:
        """
        Create a prompt for updating the plan.

        Args:
            task: The task being executed
            original_plan: The original plan
            completed_steps: Steps completed so far
            observations: Observations from completed steps

        Returns:
            Update planning prompt string
        """
        original_plan_str = self._format_plan(original_plan)
        completed_str = "\n".join(f"{i+1}. {step}" for i, step in enumerate(completed_steps))
        observations_str = "\n".join(f"- {obs}" for obs in observations)

        return self.UPDATE_PLANNING_PROMPT.format(
            task=task,
            original_plan=original_plan_str,
            completed_steps=completed_str,
            observations=observations_str,
        )

    def parse_plan(self, plan_text: str) -> Plan:
        """
        Parse a plan from text response.

        Args:
            plan_text: Text containing the plan

        Returns:
            Parsed Plan object
        """
        facts = []
        steps = []

        lines = plan_text.split("\n")
        current_section = None

        for line in lines:
            line = line.strip()

            # Detect sections
            if "**Facts:**" in line or "**Updated Facts:**" in line:
                current_section = "facts"
                continue
            elif "**Plan:**" in line or "**Remaining Steps:**" in line:
                current_section = "steps"
                continue

            # Parse items
            if current_section == "facts" and line.startswith("-"):
                facts.append(line[1:].strip())
            elif current_section == "steps" and line and line[0].isdigit():
                # Remove number prefix
                step = line.split(".", 1)[1].strip() if "." in line else line
                steps.append(step)

        return Plan(
            facts=facts,
            steps=steps,
            remaining_steps=len(steps),
        )

    def _format_plan(self, plan: Plan) -> str:
        """Format a plan as string."""
        lines = ["**Facts:**"]
        for fact in plan.facts:
            lines.append(f"- {fact}")

        lines.append("\n**Steps:**")
        for i, step in enumerate(plan.steps, 1):
            lines.append(f"{i}. {step}")

        return "\n".join(lines)


def create_facts_extraction_prompt(task: str, context: str = "") -> str:
    """
    Create a prompt for extracting key facts about a task.

    Args:
        task: The task to analyze
        context: Optional additional context

    Returns:
        Fact extraction prompt
    """
    prompt = f"""Analyze the following task and extract key facts that will be important for planning:

Task: {task}
"""

    if context:
        prompt += f"\nContext: {context}"

    prompt += """

Please list the key facts about this task, including:
- What is the goal?
- What information/resources are available?
- What constraints exist?
- What are potential challenges?

Format as a bulleted list:
- Fact 1
- Fact 2
..."""

    return prompt


def create_step_breakdown_prompt(task: str, facts: List[str], tools: List[str]) -> str:
    """
    Create a prompt for breaking down a task into steps.

    Args:
        task: The task to break down
        facts: Key facts about the task
        tools: Available tools

    Returns:
        Step breakdown prompt
    """
    facts_str = "\n".join(f"- {fact}" for fact in facts)
    tools_str = "\n".join(f"- {tool}" for tool in tools)

    return f"""Break down the following task into clear, actionable steps:

Task: {task}

Key facts:
{facts_str}

Available tools:
{tools_str}

Provide a numbered list of steps, specifying which tool(s) to use for each step:

1. Step 1 (using tool X)
2. Step 2 (using tool Y)
..."""
