"""Run one isolated agent evaluation through the OpenCode API."""

import argparse
import json
import subprocess
import time
from pathlib import Path

from usage import collect, summarize


def api(method: str, path: str, data: dict | None = None) -> dict:
    command = ["opencode", "api", method, path]
    if data is not None:
        command.extend(["--data", json.dumps(data)])
    try:
        result = subprocess.run(command, check=True, capture_output=True, text=True)
    except subprocess.CalledProcessError as error:
        raise RuntimeError(error.stderr or error.stdout or str(error)) from error
    return json.loads(result.stdout) if result.stdout.strip() else {}


def model_reference(value):
    provider, model = value.split("/", 1)
    return {"providerID": provider, "id": model}


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    parser.add_argument("prompt", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--with-skill", action="store_true")
    parser.add_argument("--model", type=model_reference, default="openai/gpt-6-luna")
    return parser.parse_args()


def task_prompt(args):
    prompt = (
        "Complete the task in this fixture project. Read README.md first. "
        "Work only within this directory; do not inspect parent directories, evaluation "
        "scripts, other runs, or the installed Fitness source. You may invoke the supplied "
        "Fitness CLI. Do not use network access, install dependencies, or delegate. "
        "Finish the implementation and verify it.\n\n"
    )
    if args.with_skill:
        prompt += "First read .agents/skills/fitness/SKILL.md and follow it.\n\n"
    prompt += args.prompt.read_text()
    return prompt


def create_session(args, prompt):
    (args.output / "prompt.txt").write_text(prompt)
    session = api(
        "post",
        "/api/session",
        {
            "title": f"Fitness skill eval: {args.output.name}",
            "location": {"directory": str(args.workspace.resolve())},
            "model": args.model,
        },
    )["data"]
    (args.output / "session.json").write_text(json.dumps(session, indent=2) + "\n")
    return session["id"]


def execute_prompt(session_id, prompt):
    started = time.monotonic()
    api("post", f"/api/session/{session_id}/prompt", {"text": prompt})
    api("post", f"/api/experimental/session/{session_id}/wait")
    return time.monotonic() - started


def save_results(output, session_id, wall_seconds):
    messages = collect(session_id)
    usage = summarize(messages)
    usage["wall_seconds"] = wall_seconds
    usage["session_id"] = session_id
    (output / "messages.json").write_text(json.dumps(messages, indent=2) + "\n")
    (output / "usage.json").write_text(json.dumps(usage, indent=2) + "\n")
    print(json.dumps({"session_id": session_id, "wall_seconds": round(wall_seconds, 2)}))


def main():
    args = arguments()
    args.output.mkdir(parents=True, exist_ok=True)
    prompt = task_prompt(args)
    session_id = create_session(args, prompt)
    save_results(args.output, session_id, execute_prompt(session_id, prompt))


if __name__ == "__main__":
    main()
