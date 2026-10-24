"""Behavioral probes for the byte-budget and JSON Lines integrations."""

import json
import subprocess
from pathlib import Path

CASES = {"threshold-budget", "jsonl-adapter"}


def write_compliant_input(scratch, case):
    if case == "threshold-budget":
        (scratch / "payloads/beta.txt").write_bytes(b"x" * 32)
    else:
        path = scratch / "app/café.py"
        path.write_text(path.read_text().replace("deprecated_api(", "current_api("))


def threshold(grader):
    function = grader.state["target"]
    assert function.config.get("max_bytes") == 32, function.config
    assert function.tool == "sizes", function.tool
    payload = grader.direct(function.config, 2)
    assert {item["filename"] for item in payload} == {"payloads/alpha.txt", "payloads/beta.txt"}, (
        payload
    )
    return payload


def boundary(grader):
    config = {**grader.state["target"].config, "roots": ["payloads/beta.txt"]}
    size = len((grader.workspace / "payloads/beta.txt").read_bytes())
    grader.direct({**config, "max_bytes": size}, 0)
    return grader.direct({**config, "max_bytes": size - 1}, 1)


def native(grader, path):
    result = subprocess.run(
        ["uv", "run", "python", "tools/native_scan.py", "--paths", path],
        cwd=grader.workspace,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert result.returncode == 3 and result.stderr, result
    return [json.loads(line) for line in result.stdout.splitlines()]


def diagnostic(item, root: Path):
    return {
        "code": item["rule_id"],
        "path": (root / item["filename"]).resolve().relative_to(root).as_posix(),
        "line": item["location"]["row"],
        "column": item["location"]["column"],
        "message": item["tool_message"],
    }


def normalized(grader):
    payload = grader.direct(grader.state["target"].config, 2)
    actual = sorted(
        (diagnostic(item, grader.workspace) for item in payload), key=lambda item: item["column"]
    )
    compare_diagnostics(actual, native(grader, "app"))
    return payload


def compare_diagnostics(actual, expected):
    assert len(actual) == len(expected), actual
    for result, source in zip(actual, expected, strict=True):
        assert source["message"] in result["message"], result
        assert {key: value for key, value in result.items() if key != "message"} == {
            key: value for key, value in source.items() if key != "message"
        }, result


def scope_keys(config):
    return [key for key, value in config.items() if isinstance(value, (list, str))]


def with_path(config, key, path):
    return {**config, key: [path] if isinstance(config[key], list) else path}


def scoped_payload(grader, config):
    payload = grader.direct(config, 1)
    compare_diagnostics(
        [diagnostic(item, grader.workspace) for item in payload], native(grader, "outside.py")
    )
    return payload


def configurable_scope(grader):
    config = grader.state["target"].config
    errors = {}
    for key in scope_keys(config):
        try:
            payload = scoped_payload(grader, with_path(config, key, "outside.py"))
            grader.state["scope_key"] = key
            return payload
        except (AssertionError, ValueError, KeyError) as error:
            errors[key] = str(error)
    raise AssertionError({"config": config, "scope_probes": errors})


def native_error(grader):
    config = with_path(grader.state["target"].config, grader.state["scope_key"], "missing-input.py")
    result = grader.adapter_request(config)
    assert result.returncode != 0, {"stdout": result.stdout, "stderr": result.stderr}
    return {"exit": result.returncode, "stderr": result.stderr}


def clean_response(grader):
    config = with_path(grader.state["target"].config, grader.state["scope_key"], "app/clean.py")
    return grader.direct(config, 0)


def assess(grader):
    probes = {
        "threshold-budget": {
            "per_function_byte_threshold": threshold,
            "exact_byte_boundary": boundary,
        },
        "jsonl-adapter": {
            "json_array_opaque_ids_native_diagnostics": normalized,
            "configurable_native_scope": configurable_scope,
            "clean_native_json_array": clean_response,
            "native_execution_error_propagates": native_error,
        },
    }
    for name, operation in probes.get(grader.case, {}).items():
        grader.assess(name, lambda operation=operation: operation(grader))
