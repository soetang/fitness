"""Prepare one isolated agent workspace; evaluator data remains in its parent."""

import argparse
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "case", choices=[c["id"] for c in json.loads((ROOT / "evals.json").read_text())["cases"]]
    )
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--skill", type=Path, help="Directory containing candidate SKILL.md")
    parser.add_argument(
        "--skills", type=Path, help="Directory containing multiple skill directories."
    )
    parser.add_argument("--instructions", type=Path, help="Append this text to fixture AGENTS.md.")
    parser.add_argument(
        "--fitness", type=Path, default=ROOT.parents[1] / ".fitness-runner/bin/fitness"
    )
    return parser, parser.parse_args()


def validate(parser, args, run):
    if run.exists():
        parser.error(f"Output already exists: {run}")
    if args.skill and not (args.skill / "SKILL.md").is_file():
        parser.error("--skill must contain SKILL.md")
    if args.skill and args.skills:
        parser.error("Use --skill or --skills, not both")
    if args.skills and not list(args.skills.glob("*/SKILL.md")):
        parser.error("--skills must contain skill directories")
    if not args.fitness.is_file():
        parser.error(f"Fitness executable missing: {args.fitness}")


def prepare_workspace(args, workspace):
    shutil.copytree(ROOT / "fixtures" / args.case, workspace)
    for template in workspace.rglob("*.fixture"):
        template.rename(template.with_suffix(""))
    if args.case in {"author-function", "manual-context"}:
        (workspace / "tools").mkdir()
        shutil.copy2(ROOT / "fixtures/patterns.py.fixture", workspace / "tools/patterns.py")
    configure_commands(args, workspace)
    append_instructions(args, workspace)


def append_instructions(args, workspace):
    if args.instructions:
        path = workspace / "AGENTS.md"
        instructions = (
            args.instructions.read_text()
            .strip()
            .replace("@FITNESS_COMMAND@", fitness_command(args, workspace))
        )
        path.write_text(path.read_text().rstrip() + "\n\n" + instructions + "\n")


def configure_commands(args, workspace):
    agents = workspace / "AGENTS.md"
    agents.write_text(
        agents.read_text().replace("@FITNESS_COMMAND@", fitness_command(args, workspace))
    )
    wrapper = workspace / "tools/fitness.sh"
    if wrapper.is_file():
        wrapper.write_text(wrapper.read_text().replace("@FITNESS@", str(args.fitness.resolve())))


def fitness_command(args, workspace):
    return (
        "sh tools/fitness.sh"
        if (workspace / "tools/fitness.sh").is_file()
        else str(args.fitness.resolve())
    )


def baseline_files(workspace):
    return {
        str(p.relative_to(workspace)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in workspace.rglob("*")
        if p.is_file() and not {"fitness", "checks"}.intersection(p.relative_to(workspace).parts)
    }


def write_metadata(args, run, workspace, baseline):
    if args.skill:
        shutil.copytree(args.skill, workspace / ".agents/skills/fitness")
    if args.skills:
        shutil.copytree(args.skills, workspace / ".agents/skills")
    case = next(
        c for c in json.loads((ROOT / "evals.json").read_text())["cases"] if c["id"] == args.case
    )
    (run / "prompt.txt").write_text(case["prompt"] + "\n")
    (run / "metadata.json").write_text(
        json.dumps(
            {
                **case,
                "workspace": str(workspace),
                "skill": str(args.skill.resolve()) if args.skill else None,
                "skills": str(args.skills.resolve()) if args.skills else None,
                "fitness": str(args.fitness.resolve()),
                "instructions": str(args.instructions.resolve()) if args.instructions else None,
                "baseline": baseline,
            },
            indent=2,
        )
        + "\n"
    )
    print(
        json.dumps(
            {
                "workspace": str(workspace),
                "prompt": str(run / "prompt.txt"),
                "metadata": str(run / "metadata.json"),
            }
        )
    )


def main():
    parser, args = arguments()
    run = args.output.resolve()
    validate(parser, args, run)
    workspace = run / "workspace"
    prepare_workspace(args, workspace)
    write_metadata(args, run, workspace, baseline_files(workspace))


if __name__ == "__main__":
    main()
