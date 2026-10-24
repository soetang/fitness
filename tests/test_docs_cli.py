from contextlib import chdir
from pathlib import Path

import pytest
from typer.testing import CliRunner

from fitness.cli import create_app


@pytest.mark.parametrize(
    ("topic", "headings"),
    [
        ("functions", ["# Writing fitness functions", "## Write a definition"]),
        ("adapters", ["# Adapter setup", "## Input", "## Output", "## Attribution and guidance"]),
    ],
)
def test_docs_reads_topics_outside_repository(topic: str, headings: list[str], tmp_path: Path):
    with chdir(tmp_path):
        result = CliRunner().invoke(create_app(), ["docs", topic])
    assert result.exit_code == 0, result.output
    assert all(heading in result.stdout for heading in headings)


def test_docs_help_lists_topics():
    result = CliRunner().invoke(create_app(), ["docs", "--help"])
    assert result.exit_code == 0, result.output
    assert "functions" in result.stdout
    assert "adapters" in result.stdout


def test_docs_is_discoverable():
    result = CliRunner().invoke(create_app(), ["--help"])
    assert result.exit_code == 0, result.output
    assert "docs" in result.stdout


@pytest.mark.parametrize("arguments", [["docs", "unknown"], ["docs"]])
def test_docs_requires_a_valid_topic(arguments: list[str]):
    result = CliRunner().invoke(create_app(), arguments)
    assert result.exit_code == 2
    assert "Error" in result.stderr
