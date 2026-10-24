"""Repeat skill evaluations in fresh Luna sessions with shuffled run order."""

import argparse
import json
import random
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--candidates", type=Path, required=True)
    parser.add_argument("--variants", nargs="+", required=True)
    parser.add_argument("--repetitions", type=int, default=3)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--reuse-first", type=Path)
    parser.add_argument("--cases", nargs="+", help="Run only these scenario IDs.")
    skill_arguments(parser)
    return parser.parse_args()


def skill_arguments(parser):
    parser.add_argument("--instructions", type=Path, help="Append text to fixture AGENTS.md.")
    parser.add_argument(
        "--natural-skills", action="store_true", help="Do not request skill loading."
    )
    parser.add_argument(
        "--cli-variants",
        nargs="+",
        default=["without-skill", "cli-led", "cli-conditional"],
        help="Variants using the docs-enabled CLI.",
    )
    parser.add_argument("--fitness", type=Path, help="CLI for no-skill and CLI-led variants.")
    parser.add_argument(
        "--skill-fitness", type=Path, help="CLI without docs for file-based skills."
    )


def invoke(script, *arguments):
    return subprocess.run(
        [sys.executable, str(ROOT / script), *map(str, arguments)],
        capture_output=True,
        text=True,
        check=True,
    ).stdout


def first_run(args, variant, case, repetition):
    existing = args.reuse_first / variant / case if args.reuse_first else None
    if repetition == 1 and existing and (existing / "grade.json").is_file():
        return existing
    return None


def prepare(args, variant, case, repetition):
    path = args.output / variant / case / f"repeat-{repetition}"
    candidate = args.candidates / variant
    flag = "--skill" if (candidate / "SKILL.md").is_file() else "--skills"
    if variant != "without-skill" and flag == "--skills" and not args.natural_skills:
        raise ValueError("Multiple-skill candidates require --natural-skills")
    skill = [flag, candidate] if variant != "without-skill" else []
    invoke("prepare.py", case, "--output", path, *skill, *fixture_options(args, variant))
    return path


def fixture_options(args, variant):
    cli_led = variant in args.cli_variants
    runner = args.fitness if cli_led else args.skill_fitness or args.fitness
    options = ["--fitness", runner] if runner else []
    if args.instructions:
        options.extend(["--instructions", args.instructions])
    return options


def execute(path, variant, natural_skills):
    flags = ["--with-skill"] if variant != "without-skill" and not natural_skills else []
    invoke("run.py", path / "workspace", path / "prompt.txt", path / "agent", *flags)
    invoke("grade.py", path)


def run(args, item):
    variant, case, repetition = item
    existing = first_run(args, variant, case, repetition)
    path = existing or prepare(args, variant, case, repetition)
    if existing is None:
        execute(path, variant, args.natural_skills)
    grade = json.loads((path / "grade.json").read_text())
    return {
        "variant": variant,
        "case": case,
        "repetition": repetition,
        "path": str(path),
        "reused": existing is not None,
        "natural_skills": args.natural_skills,
        "passed": grade["passed"],
        "score": grade["score"],
    }


def record(future, item):
    try:
        return future.result()
    except (subprocess.CalledProcessError, OSError, ValueError) as error:
        return {
            "variant": item[0],
            "case": item[1],
            "repetition": item[2],
            "error": str(error),
            "stderr": getattr(error, "stderr", None),
        }


def execute_matrix(args, items):
    records = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(run, args, item): item for item in items}
        for future in as_completed(futures):
            result = record(future, futures[future])
            records.append(result)
            (args.output / "run-index.json").write_text(json.dumps(records, indent=2) + "\n")
            print(json.dumps(result), flush=True)


def main():
    args = arguments()
    if args.natural_skills and args.reuse_first:
        raise ValueError("Natural-discovery batches require fresh runs")
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=True)
    cases = args.cases or [
        case["id"] for case in json.loads((ROOT / "evals.json").read_text())["cases"]
    ]
    items = list(product(args.variants, cases, range(1, args.repetitions + 1)))
    random.Random(20261024).shuffle(items)
    execute_matrix(args, items)


if __name__ == "__main__":
    main()
