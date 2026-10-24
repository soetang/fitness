import json
from collections import Counter
from collections.abc import Callable
from pathlib import Path
from subprocess import CompletedProcess

import pytest
from pydantic import JsonValue

RunConfigured = Callable[[Path, dict[str, JsonValue]], CompletedProcess[str]]

pytestmark = pytest.mark.xdist_group("pyrefly_native_examples")


@pytest.mark.parametrize("all_rules", [False, True])
def test_native_offenders_are_attributed_to_every_matching_function(
    write_file: Callable[[str, str], Path],
    run_configured_adapter: RunConfigured,
    all_rules: bool,
):
    path = write_file(
        "offenders.py",
        'from typing import Any\nfirst: int = "wrong"\nsecond: int = "wrong"\nother: Any = 1\n',
    )
    result = run_configured_adapter(
        path,
        {
            "selections": [
                {"id": "assignments", "rules": ["bad-assignment"], "config": {}},
                {
                    "id": "overlapping",
                    "rules": None if all_rules else ["bad-assignment"],
                    "config": {},
                },
                {"id": "any-types", "rules": ["explicit-any"], "config": {}},
                {"id": "unmatched", "rules": ["implicit-any-parameter"], "config": {}},
                {"id": "empty", "rules": [], "config": {}},
            ]
        },
    )

    assert result.returncode == 0, result.stderr
    findings = json.loads(result.stdout)
    expected = [
        (function_id, "bad-assignment", row)
        for function_id in ["assignments", "overlapping"]
        for row in [2, 3]
    ]
    expected.append(("any-types", "explicit-any", 4))
    if all_rules:
        expected.append(("overlapping", "explicit-any", 4))
    assert Counter(
        (item["id"], item["rule_id"], item["location"]["row"]) for item in findings
    ) == Counter(expected)
    assert all(Path(item["filename"]).resolve() == path for item in findings)
    assert all(
        item["tool"] == "pyrefly" and item["rule_id"] in item["tool_message"] for item in findings
    )
