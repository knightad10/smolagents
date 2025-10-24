"""
Type system for agent outputs.

Provides specialized types for different output modalities.
"""

import base64
from pathlib import Path
from typing import Any, Union
from dataclasses import dataclass


@dataclass
class AgentText:
    """
    Text output from an agent or tool.

    Attributes:
        value: The text content
    """

    value: str

    def __str__(self) -> str:
        return self.value

    def __repr__(self) -> str:
        preview = self.value[:50] + "..." if len(self.value) > 50 else self.value
        return f"AgentText('{preview}')"

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {"type": "text", "value": self.value}


@dataclass
class AgentImage:
    """
    Image output from an agent or tool.

    Attributes:
        value: Image data (base64 string or file path)
        format: Image format (png, jpg, etc.)
    """

    value: Union[str, bytes, Path]
    format: str = "png"

    def to_base64(self) -> str:
        """Convert image to base64 string."""
        if isinstance(self.value, bytes):
            return base64.b64encode(self.value).decode("utf-8")
        elif isinstance(self.value, Path) or (
            isinstance(self.value, str) and Path(self.value).exists()
        ):
            with open(self.value, "rb") as f:
                return base64.b64encode(f.read()).decode("utf-8")
        else:
            # Assume already base64
            return self.value

    def save(self, path: Union[str, Path]) -> Path:
        """
        Save image to file.

        Args:
            path: Path to save the image

        Returns:
            Path to saved file
        """
        path = Path(path)

        if isinstance(self.value, bytes):
            with open(path, "wb") as f:
                f.write(self.value)
        elif isinstance(self.value, Path) or (
            isinstance(self.value, str) and Path(self.value).exists()
        ):
            # Copy file
            import shutil
            shutil.copy(self.value, path)
        else:
            # Decode base64 and save
            data = base64.b64decode(self.value)
            with open(path, "wb") as f:
                f.write(data)

        return path

    def __repr__(self) -> str:
        if isinstance(self.value, Path):
            return f"AgentImage(path={self.value}, format={self.format})"
        elif isinstance(self.value, bytes):
            return f"AgentImage(bytes, size={len(self.value)}, format={self.format})"
        else:
            return f"AgentImage(base64, format={self.format})"

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "type": "image",
            "value": self.to_base64(),
            "format": self.format,
        }


@dataclass
class AgentAudio:
    """
    Audio output from an agent or tool.

    Attributes:
        value: Audio data (base64 string or file path)
        format: Audio format (wav, mp3, etc.)
    """

    value: Union[str, bytes, Path]
    format: str = "wav"

    def to_base64(self) -> str:
        """Convert audio to base64 string."""
        if isinstance(self.value, bytes):
            return base64.b64encode(self.value).decode("utf-8")
        elif isinstance(self.value, Path) or (
            isinstance(self.value, str) and Path(self.value).exists()
        ):
            with open(self.value, "rb") as f:
                return base64.b64encode(f.read()).decode("utf-8")
        else:
            # Assume already base64
            return self.value

    def save(self, path: Union[str, Path]) -> Path:
        """
        Save audio to file.

        Args:
            path: Path to save the audio

        Returns:
            Path to saved file
        """
        path = Path(path)

        if isinstance(self.value, bytes):
            with open(path, "wb") as f:
                f.write(self.value)
        elif isinstance(self.value, Path) or (
            isinstance(self.value, str) and Path(self.value).exists()
        ):
            # Copy file
            import shutil
            shutil.copy(self.value, path)
        else:
            # Decode base64 and save
            data = base64.b64decode(self.value)
            with open(path, "wb") as f:
                f.write(data)

        return path

    def __repr__(self) -> str:
        if isinstance(self.value, Path):
            return f"AgentAudio(path={self.value}, format={self.format})"
        elif isinstance(self.value, bytes):
            return f"AgentAudio(bytes, size={len(self.value)}, format={self.format})"
        else:
            return f"AgentAudio(base64, format={self.format})"

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "type": "audio",
            "value": self.to_base64(),
            "format": self.format,
        }


def convert_output(output: Any) -> Union[AgentText, AgentImage, AgentAudio, Any]:
    """
    Convert raw output to typed agent output.

    Args:
        output: Raw output value

    Returns:
        Typed agent output or original value if no conversion needed
    """
    # If already typed, return as-is
    if isinstance(output, (AgentText, AgentImage, AgentAudio)):
        return output

    # Convert strings that might be file paths
    if isinstance(output, str):
        path = Path(output)
        if path.exists() and path.is_file():
            # Check extension to determine type
            ext = path.suffix.lower()
            if ext in [".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp"]:
                return AgentImage(path, format=ext[1:])
            elif ext in [".wav", ".mp3", ".ogg", ".flac", ".m4a"]:
                return AgentAudio(path, format=ext[1:])

        # Default to text
        return AgentText(output)

    # Convert bytes based on context (default to text)
    if isinstance(output, bytes):
        try:
            return AgentText(output.decode("utf-8"))
        except UnicodeDecodeError:
            # Likely binary data, return as-is
            return output

    # Return other types as-is
    return output
