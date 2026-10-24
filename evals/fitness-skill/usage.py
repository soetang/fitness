"""Collect reported OpenCode usage for one completed agent evaluation."""

import argparse
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import urlencode


def message_page(session, query):
    response = subprocess.run(
        ["opencode", "api", "get", f"/api/session/{session}/message?{urlencode(query)}"],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(response.stdout)


def collect(session: str) -> list[dict]:
    messages = {}
    query = {"limit": "200", "order": "asc"}
    while True:
        page = message_page(session, query)
        fresh = [message for message in page["data"] if message["id"] not in messages]
        messages.update((message["id"], message) for message in fresh)
        cursor = page.get("cursor", {}).get("next")
        if not fresh or not cursor:
            return list(messages.values())
        query = {"limit": "200", "cursor": cursor}


def token_totals(reported):
    tokens = {
        key: sum(step["tokens"][key] for step in reported)
        for key in ["input", "output", "reasoning"]
    }
    tokens["cache"] = {
        key: sum(step["tokens"]["cache"][key] for step in reported) for key in ["read", "write"]
    }
    return tokens


def elapsed_seconds(steps):
    times = [step["time"] for step in steps]
    return (
        (
            max(time.get("completed", time["created"]) for time in times)
            - min(time["created"] for time in times)
        )
        / 1000
        if times
        else None
    )


def tool_activity(messages):
    calls = [
        part
        for message in messages
        for part in message.get("content", [])
        if part["type"] == "tool"
    ]
    paths = [
        call["state"].get("input", {}).get("path", "") for call in calls if call["name"] == "read"
    ]
    references = [path for path in paths if re.search(r"\.agents/skills/[^/]+/references/", path)]
    return {
        "calls": len(calls),
        "reference_reads": references,
        "unique_reference_files": len(set(references)),
        "docs_commands": documentation_commands(calls),
        "skill_calls": [
            call["state"].get("input", {}).get("id") for call in calls if call["name"] == "skill"
        ],
        "skill_file_reads": [path for path in paths if path.endswith("/SKILL.md")],
    }


def documentation_commands(calls):
    commands = [
        call["state"].get("input", {}).get("command", "")
        for call in calls
        if call["name"] == "shell"
    ]
    return [
        command for command in commands if re.search(r"\bdocs\s+(functions|adapters)\b", command)
    ]


def summarize(messages: list[dict]) -> dict:
    steps = [message for message in messages if message["type"] == "assistant"]
    reported = [step for step in steps if "tokens" in step]
    return {
        "steps": len(steps),
        "steps_with_usage": len(reported),
        "models": list({json.dumps(step["model"], sort_keys=True) for step in steps}),
        "tokens": token_totals(reported),
        "elapsed_seconds": elapsed_seconds(steps),
        "tools": tool_activity(messages),
        "note": (
            "Provider-reported totals across all steps. Cache and reasoning are reported "
            "separately; do not assume they are additional to input/output."
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("session")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    messages = collect(args.session)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "messages.json").write_text(json.dumps(messages, indent=2) + "\n")
    (args.output / "usage.json").write_text(json.dumps(summarize(messages), indent=2) + "\n")
    print(args.output / "usage.json")


if __name__ == "__main__":
    main()
