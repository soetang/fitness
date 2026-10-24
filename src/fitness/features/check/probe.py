"""Run adapter processes with a timeout and capture their output."""

import subprocess

from fitness.contracts import FitnessError


def probe(command: list[str], stdin: str | None) -> str:
    """Run an adapter with a sixty-second timeout and return standard output.

    Args:
        command: Executable and arguments passed directly to the subprocess.
        stdin: Request text, or None to provide immediate end-of-file.

    Raises:
        FitnessError: Process startup, execution, or exit status indicates failure.
    """
    try:
        result = subprocess.run(
            command,
            input=stdin,
            stdin=subprocess.DEVNULL if stdin is None else None,
            text=True,
            encoding="utf-8",
            capture_output=True,
            timeout=60,
            check=False,
        )
    except UnicodeDecodeError as error:
        raise FitnessError("adapter output could not be decoded as UTF-8") from error
    except (OSError, subprocess.SubprocessError) as error:
        raise FitnessError(str(error)) from error
    if result.returncode:
        raise FitnessError(f"exit {result.returncode}: {result.stderr.strip()}")
    return result.stdout
