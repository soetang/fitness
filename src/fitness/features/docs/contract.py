"""Expose offline documentation from the packaged skill references."""

from enum import StrEnum
from importlib.resources import files


class Topic(StrEnum):
    """Name the documentation topics available to readers."""

    FUNCTIONS = "functions"
    ADAPTERS = "adapters"


_REFERENCES = {
    Topic.FUNCTIONS: ("functions.md",),
    Topic.ADAPTERS: ("adapters.md", "functions.md", "adapter-contract.md"),
}


def get_documentation(topic: Topic) -> str:
    """Read a topic from the bundled references without project configuration.

    Args:
        topic: Documentation topic to read.

    Returns:
        Markdown including every reference needed for the selected topic.
    """
    references = files("fitness").joinpath("assets/skills/fitness/references")
    return "\n\n".join(
        references.joinpath(name).read_text(encoding="utf-8").rstrip()
        for name in _REFERENCES[topic]
    )
