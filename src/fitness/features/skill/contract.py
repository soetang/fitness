"""Expose installation of the packaged Fitness skill."""

from importlib.resources import files
from importlib.resources.abc import Traversable
from pathlib import Path

from fitness.contracts import FitnessError


def install_skill(directory: Path) -> Path:
    """Install or update the Fitness skill and its bundled references.

    Args:
        directory: Parent directory containing installed skills.

    Returns:
        Path to the installed SKILL.md file.

    Raises:
        FitnessError: The bundled skill cannot be read or the destination written.
    """
    destination = directory / "fitness" / "SKILL.md"
    try:
        source = files("fitness").joinpath("assets/skills/fitness")
        _copy_resources(source, destination.parent)
    except OSError as error:
        raise FitnessError(f"Could not install Fitness skill at {destination}: {error}") from error
    return destination


def _copy_resources(source: Traversable, destination: Path) -> None:
    """Copy bundled files without removing unrelated destination files."""
    destination.mkdir(parents=True, exist_ok=True)
    for entry in source.iterdir():
        target = destination / entry.name
        if entry.is_dir():
            _copy_resources(entry, target)
        else:
            target.write_bytes(entry.read_bytes())
