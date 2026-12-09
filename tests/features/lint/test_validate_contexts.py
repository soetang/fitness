from pathlib import Path

from click.testing import Result
from pytest_bdd import parsers, scenarios, then, when
from typer.testing import CliRunner

from fitness.cli import create_app

scenarios("lint/validate_contexts.feature")


@when("I lint the project definitions", target_fixture="response")
def lint_definitions(tmp_path: Path):
    return CliRunner().invoke(create_app(), ["lint", "--rules", str(tmp_path)])


@then(parsers.parse('lint fails with "{message}"'))
def lint_fails(response: Result, message: str):
    assert response.exit_code == 2, response.output
    assert message in response.stderr


@then("the definitions pass lint")
def lint_passes(response: Result):
    assert response.exit_code == 0, response.output
