from pathlib import Path

import pytest

from fitness.contracts import FitnessError
from fitness.features.skill.contract import install_skill


def test_install_and_update_preserve_other_files(tmp_path: Path):
    directory = tmp_path / "skills"
    installed = install_skill(directory)
    original = installed.read_text(encoding="utf-8")
    assert installed == directory / "fitness" / "SKILL.md"
    assert "name: fitness" in original
    assert "## Write the function" in original
    assert "Fitness/adapter input/output contract" in original
    unrelated = installed.with_name("notes.md")
    unrelated.write_text("Keep these notes.")
    installed.write_text("Old skill version")
    assert install_skill(directory).read_text(encoding="utf-8") == original
    assert unrelated.read_text() == "Keep these notes."


def test_install_reports_unwritable_destination(tmp_path: Path):
    directory = tmp_path / "skills"
    directory.write_text("A file blocks the skills directory")
    with pytest.raises(FitnessError, match="Could not install Fitness skill"):
        install_skill(directory)
