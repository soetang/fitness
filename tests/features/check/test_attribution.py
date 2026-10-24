import json
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

from fitness.contracts import FitnessError, FitnessFunctions, Tool
from fitness.features.check.contract import check_fitness_functions


def test_explicit_attribution_is_authoritative(suite: FitnessFunctions):
    """Native IDs need not equal selectors; guidance can come from a passing match."""
    suite.fitness_functions[0].function.guidance = "Broad guidance"
    suite.fitness_functions[1].function.guidance = "Specific guidance"

    def execute(command: list[str], stdin: str | None):
        assert stdin is not None
        ids = [s["id"] for s in json.loads(stdin)["selections"]]
        return json.dumps(
            [
                {
                    "tool": "example",
                    "rule_id": "native-code",
                    "tool_message": "Offender",
                    "selection_ids": ids,
                    "guidance_selection_id": ids[1],
                },
                {
                    "tool": "example",
                    "rule_id": "API001",
                    "tool_message": "Not selected",
                    "selection_ids": [],
                },
            ]
        )

    results = check_fitness_functions(suite, execute)
    assert [r.status for r in results] == ["FAIL", "PASS", "NOT AUTOMATED"]
    assert [len(r.findings) for r in results] == [1, 1, 0]
    assert results[0].findings[0].guidance == "Specific guidance"
    assert results[1].findings[0].guidance == "Specific guidance"


@pytest.mark.parametrize(
    "attribution",
    [
        {"selection_ids": ["unknown"]},
        {"selection_ids": ["selection-0", "selection-0"]},
        {"selection_ids": ["selection-0"], "guidance_selection_id": "selection-1"},
        {"guidance_selection_id": "selection-0"},
        {"selection_ids": [0]},
    ],
)
def test_invalid_attribution_is_an_evaluation_error(
    suite: FitnessFunctions, attribution: dict[str, object]
):
    output = json.dumps(
        [
            {
                "tool": "example",
                "rule_id": "API001",
                "tool_message": "Offender",
                **attribution,
            }
        ]
    )
    with pytest.raises(FitnessError, match="tool 'example'"):
        check_fitness_functions(suite, lambda command, stdin: output)


def test_ids_cannot_reference_another_tools_selection(suite: FitnessFunctions):
    suite.tools["other"] = Tool(command=["other"], send_input=True)
    suite.fitness_functions[1].function.tool = "other"

    def execute(command: list[str], stdin: str | None):
        assert stdin is not None
        ids = [s["id"] for s in json.loads(stdin)["selections"]]
        assert ids == ["selection-0"]
        return json.dumps(
            [
                {
                    "tool": "example",
                    "rule_id": "API001",
                    "tool_message": "Offender",
                    "selection_ids": ["selection-1"],
                }
            ]
        )

    with pytest.raises(FitnessError, match="unknown selection ID"):
        check_fitness_functions(suite, execute)


def test_ids_require_sent_input(suite: FitnessFunctions):
    suite.tools["example"].send_input = False
    output = (
        '[{"tool":"example","rule_id":"API001","tool_message":"Offender",'
        '"selection_ids":["selection-0"]}]'
    )
    with pytest.raises(FitnessError, match="unknown selection ID"):
        check_fitness_functions(suite, lambda command, stdin: output)


@pytest.mark.parametrize("explicit", [True, False])
def test_omitted_guidance_uses_the_counted_functions_guidance(
    suite: FitnessFunctions, explicit: bool
):
    output = json.dumps(
        [
            {
                "tool": "example",
                "rule_id": "API001",
                "tool_message": "Offender",
                **({"selection_ids": ["selection-0", "selection-1"]} if explicit else {}),
            }
        ]
    )
    results = check_fitness_functions(suite, lambda command, stdin: output)
    assert [r.findings[0].guidance for r in results[:2]] == [
        f.function.guidance for f in suite.fitness_functions[:2]
    ]


@pytest.mark.parametrize("type_", [None, "broad", "narrow"])
def test_real_ruff_overlap_counts_and_guidance(
    tmp_path: Path,
    fitness_functions_from_text: Callable[[str], FitnessFunctions],
    type_: str | None,
):
    source = tmp_path / "example.py"
    source.write_text("import os\n")
    suite = fitness_functions_from_text("""
tools:
  ruff: {command: [placeholder], send_input: true}
functions:
  - title: All F violations
    type: broad
    tool: ruff
    rules: [F]
    limit: 0
    guidance: Fix correctness violations.
  - title: Unused imports
    type: narrow
    tool: ruff
    rules: [F401]
    limit: 1
    guidance: Remove unused imports.
""")
    suite.tools["ruff"].command = [
        sys.executable,
        "fitness/tool/ruff/adapter.py",
        str(source),
    ]
    results = check_fitness_functions(suite, type_=type_)
    assert [r.status for r in results] == (
        ["FAIL", "PASS"] if type_ is None else ["FAIL"] if type_ == "broad" else ["PASS"]
    )
    assert all(len(r.findings) == 1 for r in results)
    assert all(r.findings[0].rule_id == "F401" for r in results)
    guidance = "Fix correctness violations." if type_ == "broad" else "Remove unused imports."
    assert all(r.findings[0].guidance == guidance for r in results)
