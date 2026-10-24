import subprocess
import sys
from pathlib import Path

import pytest

from fitness.contracts import FitnessError
from fitness.features.check.contract import execute_adapter_process


def test_process_failure_is_not_a_violation():
    with pytest.raises(FitnessError, match="exit 7: failure-context"):
        execute_adapter_process(
            [
                sys.executable,
                "-c",
                "import sys; print('failure-context', file=sys.stderr); sys.exit(7)",
            ],
            None,
        )


def test_process_without_input_receives_eof():
    # Give the outer process readable stdin, so inheriting it cannot accidentally pass.
    outer = subprocess.run(
        [
            sys.executable,
            "-c",
            """
import sys
from fitness.features.check.contract import execute_adapter_process
print(execute_adapter_process(
    [sys.executable, '-c', 'import sys; print(repr(sys.stdin.read()))'], None
), end='')
""",
        ],
        input="parent-input-sentinel",
        capture_output=True,
        text=True,
        check=True,
        timeout=5,
    )
    assert outer.stdout == "''\n"


def test_missing_executable(tmp_path: Path):
    with pytest.raises(FitnessError, match="No such file"):
        execute_adapter_process([str(tmp_path / "nonexistent-command")], None)


def test_probe_preserves_utf8_input_and_output():
    text = "caf\u00e9 / \u65e5\u672c\u8a9e"
    output = execute_adapter_process(
        [
            sys.executable,
            "-c",
            "import sys; sys.stdout.buffer.write(sys.stdin.buffer.read())",
        ],
        text,
    )
    assert output == text
