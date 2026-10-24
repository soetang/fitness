import json
from collections import Counter
from collections.abc import Callable
from pathlib import Path
from subprocess import CompletedProcess

from pydantic import JsonValue

RunConfigured = Callable[[Path, dict[str, JsonValue]], CompletedProcess[str]]


def test_each_offender_is_reported_once_per_matching_function(
    tmp_path: Path,
    write_file: Callable[[str, str], Path],
    run_configured_adapter: RunConfigured,
):
    filenames = ["tests/test_first_adapter.py", "tests/test_second_adapter.py"]
    for filename in filenames:
        write_file(filename, "")
    selections: list[dict[str, JsonValue]] = [
        {
            "id": "first-function",
            "rules": ["adapter-test-location", "adapter-test-location"],
        },
        {"id": "second-function", "rules": ["adapter-test-location"]},
        {"id": "unmatched-function", "rules": ["adapter-folder"]},
        {"id": "empty-function", "rules": []},
    ]
    payload: dict[str, JsonValue] = {"selections": list(selections)}
    for selection in selections:
        selection["config"] = dict[str, JsonValue]()

    result = run_configured_adapter(tmp_path, payload)

    assert result.returncode == 0, result.stderr
    findings = json.loads(result.stdout)
    assert Counter((item["id"], item["filename"], item["rule_id"]) for item in findings) == Counter(
        (function_id, filename, "adapter-test-location")
        for function_id in ["first-function", "second-function"]
        for filename in filenames
    )
    assert all(item["tool"] == "layout" and item["tool_message"] for item in findings)
