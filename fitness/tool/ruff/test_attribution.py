import json
from collections.abc import Callable
from pathlib import Path
from subprocess import CompletedProcess

import pytest
from pydantic import JsonValue

RunConfigured = Callable[[Path, dict[str, JsonValue]], CompletedProcess[str]]


@pytest.mark.parametrize(
    ("selectors", "expected", "guide"),
    [
        ([["F"], ["F401"]], ["0", "1"], "1"),
        ([["F401"], ["F"]], ["0", "1"], "0"),
        ([["F", "F401"], ["E"]], ["0"], "0"),
        ([None, ["ALL"], ["F"], ["F4"], ["F401"]], ["0", "1", "2", "3", "4"], "4"),
        ([["F401"], ["F401"]], ["0", "1"], "0"),
        ([None, None], ["0", "1"], "0"),
        ([["F"]], ["0"], "0"),
    ],
)
def test_each_offender_matches_all_selections_once(
    tmp_path: Path,
    run_configured_adapter: RunConfigured,
    selectors: list[list[str] | None],
    expected: list[str],
    guide: str,
):
    path = tmp_path / "example.py"
    path.write_text("import os\n")
    result = run_configured_adapter(
        path,
        {
            "config": {},
            "selections": [
                {"id": str(index), "rules": None if rules is None else [*rules], "config": {}}
                for index, rules in enumerate(selectors)
            ],
        },
    )
    assert result.returncode == 0, result.stderr
    findings = [f for f in json.loads(result.stdout) if f["rule_id"] == "F401"]
    assert len(findings) == 1
    assert findings[0]["selection_ids"] == expected
    assert findings[0]["guidance_selection_id"] == guide
