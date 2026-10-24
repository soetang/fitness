from contextlib import chdir
from pathlib import Path

from typer.testing import CliRunner

from fitness.cli import create_app


def test_install_uses_default_skills_directory(tmp_path: Path):
    runner = CliRunner()
    with chdir(tmp_path):
        result = runner.invoke(create_app(), ["skill", "install"])
        assert result.exit_code == 0, result.output
        assert Path(".agents/skills/fitness/SKILL.md").is_file()
        assert "Installed Fitness skill at .agents/skills/fitness/SKILL.md" in result.output


def test_install_custom_directory_and_error(tmp_path: Path):
    directory = tmp_path / "custom-skills"
    runner = CliRunner()
    args = ["skill", "install", "--directory", str(directory)]
    result = runner.invoke(create_app(), args)
    assert result.exit_code == 0, result.output
    installed = directory / "fitness" / "SKILL.md"
    assert installed.is_file()
    installed.unlink()
    installed.mkdir()
    result = runner.invoke(create_app(), args)
    assert result.exit_code == 2
    assert "ERROR" in result.stderr
    assert "Could not install Fitness skill" in result.stderr
    assert "Installed" not in result.stdout
