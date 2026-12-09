from pathlib import Path

from click.testing import Result
from pytest_bdd import parsers, scenarios, then, when
from typer.testing import CliRunner

from fitness.cli import create_app

scenarios("context/request_context.feature")


@when(parsers.parse('I ask for the "{name}" context'), target_fixture="response")
def request_context(tmp_path: Path, name: str):
    return CliRunner().invoke(create_app(), ["context", name, "--rules", str(tmp_path)])


@then(parsers.parse('I see "{text}"'))
def see_text(response: Result, text: str):
    assert response.exit_code == 0, response.output
    assert text in response.stdout


@then(parsers.parse('I do not see "{text}"'))
def do_not_see_text(response: Result, text: str):
    assert text not in response.stdout


@then(parsers.parse('the request fails with "{message}"'))
def request_fails(response: Result, message: str):
    assert response.exit_code == 2, response.output
    assert response.stdout == ""
    assert message in response.stderr
