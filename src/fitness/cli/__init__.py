"""Assemble the fitness command-line application."""

import typer

from fitness.cli.commands import check, context, docs, lint, skill
from fitness.features.check.contract import ExecuteAdapter, execute_adapter_process


def show_help_without_command(ctx: typer.Context) -> None:
    """Show help when no subcommand was supplied.

    Args:
        ctx: Invocation context identifying the selected subcommand.
    """
    if ctx.invoked_subcommand is None:
        typer.echo(ctx.get_help())


def create_app(execute_adapter: ExecuteAdapter = execute_adapter_process) -> typer.Typer:
    """Build the CLI with an injectable adapter transport.

    Args:
        execute_adapter: Transport used by the check command to invoke adapters.
    """
    app = typer.Typer(
        no_args_is_help=False, invoke_without_command=True, pretty_exceptions_enable=False
    )
    app.callback(
        help="Validate and evaluate codebase expectations.",
        epilog=(
            "For a new adapter, run `fitness docs adapters` for the complete guide, "
            "including function definitions.\n\n"
            "Otherwise, run `fitness docs functions` for writing or changing fitness functions."
        ),
    )(show_help_without_command)
    lint.register(app)
    context.register(app)
    check.register(app, execute_adapter)
    skill.register(app)
    docs.register(app)
    return app


app = create_app()
