"""Summarize repeated eval grades and provider-reported token usage."""

import argparse
import json
from collections import defaultdict
from pathlib import Path
from statistics import mean


def sample(record):
    path = Path(record["path"])
    usage = json.loads((path / "agent/usage.json").read_text())
    return {
        "repetition": record["repetition"],
        "passed": record["passed"],
        "score": record["score"],
        "session_id": usage["session_id"],
        "input": usage["tokens"]["input"],
        "output": usage["tokens"]["output"],
        "reasoning": usage["tokens"]["reasoning"],
        "cache_read": usage["tokens"]["cache"]["read"],
        "cache_write": usage["tokens"]["cache"]["write"],
        "seconds": usage["wall_seconds"],
        "steps": usage["steps"],
        **tool_metrics(usage),
    }


def tool_metrics(usage):
    if "tools" not in usage:
        return {}
    tools = usage["tools"]
    return {
        "tool_calls": tools["calls"],
        "reference_reads": len(tools["reference_reads"]),
        "unique_reference_files": tools["unique_reference_files"],
        "docs_commands": len(tools["docs_commands"]),
        **{name: len(tools[name]) for name in ["skill_calls", "skill_file_reads"] if name in tools},
    }


def distribution(values):
    return {"mean": mean(values), "min": min(values), "max": max(values)}


def group_summary(key, samples):
    metrics = [
        "score",
        "input",
        "output",
        "reasoning",
        "cache_read",
        "cache_write",
        "seconds",
        "steps",
    ]
    metrics.extend(
        name
        for name in [
            "tool_calls",
            "reference_reads",
            "unique_reference_files",
            "docs_commands",
            "skill_calls",
            "skill_file_reads",
        ]
        if all(name in item for item in samples)
    )
    return {
        "variant": key[0],
        "case": key[1],
        "runs": len(samples),
        "passed": sum(item["passed"] for item in samples),
        "metrics": {metric: distribution([item[metric] for item in samples]) for metric in metrics},
        "samples": sorted(samples, key=lambda item: item["repetition"]),
    }


def summarize(records):
    groups = defaultdict(list)
    for record in records:
        if "error" not in record:
            groups[(record["variant"], record["case"])].append(sample(record))
    return {
        "groups": [group_summary(key, samples) for key, samples in sorted(groups.items())],
        "errors": [record for record in records if "error" in record],
        "note": (
            "Provider token categories are separate. Model prices are unavailable; "
            "token counts do not establish monetary cost."
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    report = summarize(json.loads(args.index.read_text()))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(args.output)


if __name__ == "__main__":
    main()
