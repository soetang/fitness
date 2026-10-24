"""Check where this repository configures and invokes Ruff."""

import re
import tomllib
from pathlib import Path

LINT_SETTINGS = {
    "lint",
    "select",
    "ignore",
    "extend-select",
    "extend-ignore",
    "fixable",
    "unfixable",
    "extend-fixable",
    "extend-safe-fixes",
    "extend-unsafe-fixes",
    "per-file-ignores",
    "extend-per-file-ignores",
    "allowed-confusables",
    "dummy-variable-rgx",
    "explicit-preview-rules",
    "external",
    "future-annotations",
    "ignore-init-module-imports",
    "isort",
    "logger-objects",
    "mccabe",
    "pep8-naming",
    "pycodestyle",
    "pydoclint",
    "pydocstyle",
    "pyflakes",
    "pylint",
    "pyupgrade",
    "ruff",
    "task-tags",
    "typing-extensions",
    "typing-modules",
}


def ruff_config_findings(root: Path) -> list[dict[str, str]]:
    results = []
    project = root / "pyproject.toml"
    config = (
        tomllib.loads(project.read_text()).get("tool", {}).get("ruff", {})
        if project.is_file()
        else {}
    )
    if any(key in LINT_SETTINGS or key.startswith("flake8-") for key in config):
        results.append(
            {
                "tool": "layout",
                "rule_id": "ruff-config-location",
                "tool_message": (
                    "Move Ruff lint rules and settings into fitness/functions/. "
                    "Formatting settings may stay in pyproject.toml."
                ),
                "filename": "pyproject.toml",
            }
        )
    return results


def ruff_check_findings(root: Path) -> list[dict[str, str]]:
    results = []
    justfile = root / "justfile"
    if justfile.is_file():
        results.extend(
            {
                "tool": "layout",
                "rule_id": "fitness-owns-ruff-check",
                "tool_message": f"Line {number}: run Ruff lint checks through Fitness.",
                "filename": "justfile",
            }
            for number, line in enumerate(justfile.read_text().splitlines(), start=1)
            if line[:1].isspace()
            and not line.lstrip().startswith("#")
            and re.search(r"\bruff\s+check\b", line)
        )
    return results
