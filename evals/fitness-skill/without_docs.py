"""Evaluation-only CLI with documentation disclosure unregistered."""

from fitness.cli import create_app

app = create_app()
if app.registered_callback is not None:
    app.registered_callback.epilog = None
app.registered_commands = [
    command
    for command in app.registered_commands
    if command.callback is None or command.callback.__name__ != "docs"
]

if __name__ == "__main__":
    app(prog_name="fitness")
