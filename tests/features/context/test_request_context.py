from collections.abc import Callable
from pathlib import Path
from string import ascii_lowercase

import yaml
from click.testing import Result
from hypothesis import given as for_all
from hypothesis import settings
from hypothesis import strategies as st
from pytest_bdd import given, parsers, scenarios, then, when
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


@given(
    parsers.parse(
        "{project_count:d} projects that each declare between {minimum:d} and {maximum:d} "
        "contexts with no rules assigned"
    ),
    target_fixture="project_cases",
)
def project_cases_with_empty_contexts(project_count: int, minimum: int, maximum: int):
    name = st.text(alphabet=ascii_lowercase, min_size=1, max_size=12)
    context_names = st.lists(name, min_size=minimum, max_size=maximum, unique=True)
    return project_count, context_names


@when("I request guidance for each context in each project", target_fixture="ask_for_guidance")
def request_each_context(tmp_path: Path):
    def ask(names: list[str]):
        project = {"description": "Contexts without rules", "contexts": names}
        (tmp_path / "project.yaml").write_text(yaml.safe_dump(project))
        return {name: request_context(tmp_path, name) for name in names}

    return ask


@then("every request fails with a message naming the context and saying it has no rules")
def check_empty_context(
    project_cases: tuple[int, st.SearchStrategy[list[str]]],
    ask_for_guidance: Callable[[list[str]], dict[str, Result]],
):
    project_count, context_names = project_cases

    @settings(max_examples=project_count)
    @for_all(names=context_names)
    def property_holds(names: list[str]):
        responses = ask_for_guidance(names)
        for name in names:
            request_fails(responses[name], f"No fitness functions assigned to context {name!r}")

    property_holds()
