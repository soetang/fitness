"""Expose installation of the packaged Fitness skill."""

from importlib.resources import files
from pathlib import Path

from fitness.contracts import FitnessError


def install_skill(directory: Path) -> Path:
    """Install or update the Fitness skill in a skills directory.

    Args:
        directory: Parent directory containing installed skills.

    Returns:
        Path to the installed SKILL.md file.

    Raises:
        FitnessError: The bundled skill cannot be read or the destination written.
    """
    destination = directory / "fitness" / "SKILL.md"
    try:
        content = files("fitness").joinpath("assets/skills/fitness/SKILL.md").read_bytes()
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(content)
    except OSError as error:
        raise FitnessError(f"Could not install Fitness skill at {destination}: {error}") from error
    return destination
