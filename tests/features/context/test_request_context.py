from pathlib import Path

from click.testing import Result
from pytest_bdd import parsers, scenarios, then, when
from typer.testing import CliRunner

from fitness.cli import create_app

scenarios("context/request_context.feature")


@when(parsers.parse('I ask for the "{name}" context'), target_fixture="response")
def request_context(tmp_path: Path, name: str):
    return CliRunner().invoke(create_app(), ["context", name, "--rules", str(tmp_path)])


@then(parsers.parse('I see the "{title}" rule'))
def see_rule(response: Result, title: str):
    assert response.exit_code == 0, response.output
    assert f"## {title}" in response.stdout.splitlines()


@then(parsers.parse('I see only the "{title}" rule'))
def see_only_rule(response: Result, title: str):
    assert response.exit_code == 0, response.output
    headings = [line for line in response.stdout.splitlines() if line.startswith("## ")]
    assert headings == [f"## {title}"]


@then(parsers.parse('the "{title}" rule shows the guidance "{guidance}"'))
def see_rule_guidance(response: Result, title: str, guidance: str):
    assert response.exit_code == 0, response.output
    assert f"## {title}\n\n{guidance}\n" in response.stdout


@then(parsers.parse('the request fails with "{message}"'))
def request_fails(response: Result, message: str):
    assert response.exit_code == 2, response.output
    assert response.stdout == ""
    assert message in response.stderr
