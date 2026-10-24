import json
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

from fitness.contracts import FitnessError, FitnessFunctions, Tool
from fitness.features.check.contract import check_fitness_functions


def test_explicit_attribution_is_authoritative(suite: FitnessFunctions):
    """Count each result only for its ID and use that function's guidance."""
    tool_name = "example-tool-with-a-descriptive-name-for-testing-value-based-tool-matching"
    suite.tools[tool_name] = suite.tools.pop("example")
    for function in suite.fitness_functions[:2]:
        # Equal names must work without sharing a Python string object.
        function.function.tool = tool_name.encode().decode()
    suite.fitness_functions[0].function.guidance = "Broad guidance"
    suite.fitness_functions[1].function.guidance = "Specific guidance"

    def execute(command: list[str], stdin: str | None):
        assert stdin is not None
        ids = [s["id"] for s in json.loads(stdin)["selections"]]
        return json.dumps(
            [
                {
                    "tool": tool_name,
                    "rule_id": "native-code",
                    "tool_message": "Offender",
                    "id": id_,
                }
                for id_ in ids
            ]
        )

    results = check_fitness_functions(suite, execute)
    assert [r.status for r in results] == ["FAIL", "PASS", "NOT AUTOMATED"]
    assert [len(r.findings) for r in results] == [1, 1, 0]
    assert results[0].findings[0].guidance == "Broad guidance"
    assert results[1].findings[0].guidance == "Specific guidance"


def test_repeated_ids_count_distinct_offenders_only_for_that_function(suite: FitnessFunctions):
    output = json.dumps(
        [
            {"id": "selection-0", "tool": "example", "rule_id": "API001", "tool_message": message}
            for message in ["First offender", "Second offender"]
        ]
    )
    results = check_fitness_functions(suite, lambda command, stdin: output)
    assert [len(result.findings) for result in results] == [2, 0, 0]


def test_function_settings_are_sent_with_each_selection(suite: FitnessFunctions):
    suite.fitness_functions[0].function.config = {"threshold": 7}

    def execute(command: list[str], stdin: str | None):
        assert stdin is not None
        request = json.loads(stdin)
        assert request == {
            "selections": [
                {"id": "selection-0", "rules": ["API001"], "config": {"threshold": 7}},
                {"id": "selection-1", "rules": ["API001"], "config": {}},
            ]
        }
        return "[]"

    assert all(result.status != "FAIL" for result in check_fitness_functions(suite, execute))


def test_unknown_id_is_an_evaluation_error(suite: FitnessFunctions):
    output = json.dumps(
        [
            {
                "tool": "example",
                "rule_id": "API001",
                "tool_message": "Offender",
                "id": "unknown",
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
                    "id": "selection-1",
                }
            ]
        )

    with pytest.raises(FitnessError, match="unknown request ID"):
        check_fitness_functions(suite, execute)


def test_ids_require_sent_input(suite: FitnessFunctions):
    suite.tools["example"].send_input = False
    output = '[{"tool":"example","rule_id":"API001","tool_message":"Offender","id":"selection-0"}]'
    with pytest.raises(FitnessError, match="unknown request ID"):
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
                **({"id": id_} if explicit else {}),
            }
            for id_ in (["selection-0", "selection-1"] if explicit else [None])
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
    assert all(r.findings[0].guidance == r.fitness_function.function.guidance for r in results)
