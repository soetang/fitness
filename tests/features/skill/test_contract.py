import re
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
    assert "references/functions.md" in original
    reference = installed.parent / "references" / "adapter-contract.md"
    contract = reference.read_text(encoding="utf-8")
    assert '"selection_ids"' in contract
    assert (reference.parent / "functions.md").is_file()
    assert (reference.parent / "adapters.md").is_file()
    unrelated = installed.with_name("notes.md")
    unrelated.write_text("Keep these notes.")
    installed.write_text("Old skill version")
    reference.write_text("Old contract version")
    assert install_skill(directory).read_text(encoding="utf-8") == original
    assert unrelated.read_text() == "Keep these notes."
    assert reference.read_text(encoding="utf-8") == contract


def test_install_reports_unwritable_destination(tmp_path: Path):
    directory = tmp_path / "skills"
    directory.write_text("A file blocks the skills directory")
    with pytest.raises(FitnessError, match="Could not install Fitness skill"):
        install_skill(directory)


def test_installed_skill_references_are_available_offline(tmp_path: Path):
    skill = install_skill(tmp_path).parent
    for document in skill.rglob("*.md"):
        links = re.findall(r"\]\(([^)]+)\)", document.read_text(encoding="utf-8"))
        for link in links:
            assert not link.startswith(("https://", "http://")), link
            assert (document.parent / link).is_file(), (document, link)
