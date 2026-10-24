"""Display bundled documentation through the CLI."""

from typing import Annotated

import typer

from fitness.features.docs.contract import Topic, get_documentation


def docs(topic: Annotated[Topic, typer.Argument(help="Documentation topic to display.")]) -> None:
    """Read function authoring or adapter setup and input/output documentation offline.

    Args:
        topic: Bundled documentation topic to display.
    """
    typer.echo(get_documentation(topic))


def register(app: typer.Typer) -> None:
    """Bind documentation reading to the application.

    Args:
        app: Command-line application receiving the docs command.
    """
    app.command()(docs)
