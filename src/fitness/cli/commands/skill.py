"""Install the Fitness agent skill through the CLI."""

from pathlib import Path
from typing import Annotated

import typer

from fitness.contracts import FitnessError
from fitness.features.skill.contract import install_skill


def install(
    directory: Annotated[
        Path, typer.Option("--directory", help="Parent directory for installed skills.")
    ] = Path(".agents/skills"),
):
    """Install or update the bundled skill and references in DIRECTORY/fitness/.

    Args:
        directory: Parent directory for installed skills.
    """
    try:
        destination = install_skill(directory)
    except FitnessError as error:
        typer.echo(f"ERROR  {error}", err=True)
        raise typer.Exit(2) from error
    typer.echo(f"Installed Fitness skill at {destination}")


def register(app: typer.Typer) -> None:
    """Bind skill installation to the application.

    Args:
        app: Command-line application receiving skill commands.
    """
    skill = typer.Typer(no_args_is_help=True, help="Manage the Fitness agent skill.")
    skill.command()(install)
    app.add_typer(skill, name="skill")
