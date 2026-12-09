"""Expose named context selection independently of delivery and adapter execution."""

import json

from pydantic import Field

from fitness.contracts import FitnessError, FitnessFunction, FitnessFunctions, Model


class ContextResult(Model):
    """Contain a named context and its complete source-located expectations."""

    context: str
    fitness_functions: list[FitnessFunction] = Field(min_length=1)

    def markdown(self) -> str:
        """Render the selected functions' titles and optional guidance."""
        return "\n\n".join(
            f"## {entry.function.title}"
            + (f"\n\n{entry.function.guidance}" if entry.function.guidance else "")
            for entry in self.fitness_functions
        )


def select_context(fitness_functions: FitnessFunctions, name: str) -> ContextResult:
    """Select a registered context in definition order without running adapters.

    Args:
        fitness_functions: Loaded and validated definitions.
        name: Exact user-defined context name to select.

    Raises:
        FitnessError: The requested context is unregistered or has no functions.
    """
    if name not in fitness_functions.contexts:
        raise FitnessError(f"Context {name!r} not found")
    selected = [
        entry
        for entry in fitness_functions.fitness_functions
        if name in entry.function.include_in_context
    ]
    if not selected:
        raise FitnessError(
            f"No fitness functions assigned to context {name!r}. "
            f"Add include_in_context: {json.dumps(name, ensure_ascii=False)} "
            "to a function definition."
        )
    return ContextResult(context=name, fitness_functions=selected)
