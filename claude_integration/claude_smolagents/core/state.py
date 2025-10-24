"""
State management for multi-step agent execution.
"""

import json
import pickle
from pathlib import Path
from typing import Any, Dict, Optional
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class AgentState:
    """
    Represents the state of an agent during execution.

    Attributes:
        variables: Dictionary of state variables
        observations: List of observations from tool executions
        step_count: Current step number
        metadata: Additional metadata about the state
    """

    variables: Dict[str, Any] = field(default_factory=dict)
    observations: list = field(default_factory=list)
    step_count: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)

    def get(self, key: str, default: Any = None) -> Any:
        """Get a variable from state."""
        return self.variables.get(key, default)

    def set(self, key: str, value: Any) -> None:
        """Set a variable in state."""
        self.variables[key] = value

    def update(self, **kwargs) -> None:
        """Update multiple variables at once."""
        self.variables.update(kwargs)

    def add_observation(self, observation: Any) -> None:
        """Add an observation to the state."""
        self.observations.append({
            "step": self.step_count,
            "timestamp": datetime.now().isoformat(),
            "value": observation,
        })

    def increment_step(self) -> None:
        """Increment the step counter."""
        self.step_count += 1

    def clear(self) -> None:
        """Clear all state."""
        self.variables.clear()
        self.observations.clear()
        self.step_count = 0
        self.metadata.clear()

    def to_dict(self) -> Dict[str, Any]:
        """Convert state to dictionary."""
        return {
            "variables": self.variables,
            "observations": self.observations,
            "step_count": self.step_count,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AgentState":
        """Create state from dictionary."""
        return cls(
            variables=data.get("variables", {}),
            observations=data.get("observations", []),
            step_count=data.get("step_count", 0),
            metadata=data.get("metadata", {}),
        )

    def __repr__(self) -> str:
        """String representation."""
        return f"AgentState(step={self.step_count}, vars={len(self.variables)}, obs={len(self.observations)})"


class StateManager:
    """
    Manages persistent state across agent executions.

    Supports saving and loading state to disk for cross-conversation persistence.
    """

    def __init__(self, storage_path: Optional[str] = None):
        """
        Initialize state manager.

        Args:
            storage_path: Path to directory for storing state files
                         (defaults to ~/.smolagents/state)
        """
        if storage_path is None:
            storage_path = Path.home() / ".smolagents" / "state"
        else:
            storage_path = Path(storage_path)

        self.storage_path = storage_path
        self.storage_path.mkdir(parents=True, exist_ok=True)

    def save(
        self,
        name: str,
        state: AgentState,
        format: str = "json",
    ) -> Path:
        """
        Save state to disk.

        Args:
            name: Name for the state (used as filename)
            state: AgentState to save
            format: Storage format - "json" or "pickle"

        Returns:
            Path to saved file
        """
        if format == "json":
            filepath = self.storage_path / f"{name}.json"
            with open(filepath, "w") as f:
                json.dump(state.to_dict(), f, indent=2, default=str)
        elif format == "pickle":
            filepath = self.storage_path / f"{name}.pkl"
            with open(filepath, "wb") as f:
                pickle.dump(state, f)
        else:
            raise ValueError(f"Unsupported format: {format}")

        return filepath

    def load(
        self,
        name: str,
        format: str = "json",
    ) -> AgentState:
        """
        Load state from disk.

        Args:
            name: Name of the state to load
            format: Storage format - "json" or "pickle"

        Returns:
            Loaded AgentState

        Raises:
            FileNotFoundError: If state file doesn't exist
        """
        if format == "json":
            filepath = self.storage_path / f"{name}.json"
            with open(filepath, "r") as f:
                data = json.load(f)
            return AgentState.from_dict(data)
        elif format == "pickle":
            filepath = self.storage_path / f"{name}.pkl"
            with open(filepath, "rb") as f:
                return pickle.load(f)
        else:
            raise ValueError(f"Unsupported format: {format}")

    def delete(self, name: str) -> None:
        """
        Delete a saved state.

        Args:
            name: Name of the state to delete
        """
        for ext in [".json", ".pkl"]:
            filepath = self.storage_path / f"{name}{ext}"
            if filepath.exists():
                filepath.unlink()

    def list_states(self) -> list[str]:
        """
        List all saved states.

        Returns:
            List of state names
        """
        states = set()
        for filepath in self.storage_path.glob("*"):
            if filepath.suffix in [".json", ".pkl"]:
                states.add(filepath.stem)
        return sorted(list(states))

    def exists(self, name: str) -> bool:
        """
        Check if a state exists.

        Args:
            name: Name of the state

        Returns:
            True if state exists, False otherwise
        """
        return (
            (self.storage_path / f"{name}.json").exists()
            or (self.storage_path / f"{name}.pkl").exists()
        )
