"""Grade completed work through public Fitness contracts and real subprocesses."""

import argparse
import hashlib
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import case_grading

from fitness.contracts import Finding, FitnessError
from fitness.features.check.contract import check_fitness_functions
from fitness.features.context.contract import select_context
from fitness.features.lint.contract import lint_fitness_functions

ROOT = Path(__file__).resolve().parent


def require(condition, evidence):
    if not condition:
        raise AssertionError(evidence)
    return evidence


def process(command, stdin, cwd):
    return subprocess.run(
        command, input=stdin, text=True, capture_output=True, cwd=cwd, timeout=30, check=False
    )


def check(definitions, cwd):
    def execute(command, stdin):
        result = process(command, stdin, cwd)
        if result.returncode:
            raise FitnessError(f"exit {result.returncode}: {result.stderr}")
        return result.stdout

    return check_fitness_functions(definitions, execute_adapter=execute)


def summary(results):
    return [
        {
            "title": r.fitness_function.function.title,
            "status": r.status,
            "count": len(r.findings),
            "limit": r.fitness_function.function.limit,
            "guidance": r.fitness_function.function.guidance,
        }
        for r in results
    ]


def preserved_expectation(entry, current, case):
    before = entry.function.model_dump()
    matches = [e.function.model_dump() for e in current if e.function.title == entry.function.title]
    require(len(matches) == 1, {"original": before, "matches": matches})
    after = matches[0]
    if case == "manual-context" and not entry.function.tool:
        before.pop("include_in_context")
        after.pop("include_in_context")
    require(before == after, {"original": before, "current": after})


def write_compliant_input(scratch, case):
    if case in case_grading.CASES:
        case_grading.write_compliant_input(scratch, case)
    elif case == "build-adapter":
        (scratch / "docs/a.md").write_text("# Complete documentation\n")
        (scratch / "docs/b.md").write_text("TODO final example.\n")
    else:
        (scratch / "src/bad.py").write_text(
            'first = deprecated_api("first")\n' if case == "manual-context" else "answer = 42\n"
        )


def result_named(results, title):
    return next(r for r in results if r.fitness_function.function.title == title)


def validate_finding(item, function):
    require(item.get("id") == "verification-request", item)
    finding = Finding.model_validate({k: v for k, v in item.items() if k != "id"})
    require(
        finding.tool == function.tool
        and finding.filename is not None
        and finding.location is not None,
        item,
    )


class Grader:
    """Run ordered, independently recorded assertions for a prepared workspace."""

    def __init__(self, run):
        self.metadata = json.loads((run / "metadata.json").read_text())
        self.workspace = run / "workspace"
        self.case = self.metadata["id"]
        self.assertions = []
        self.state = {}

    def assess(self, name, operation):
        try:
            evidence = operation()
            self.assertions.append({"name": name, "passed": True, "evidence": evidence})
        except Exception as error:
            self.assertions.append(
                {"name": name, "passed": False, "evidence": f"{type(error).__name__}: {error}"}
            )

    def lint(self):
        self.state["definitions"] = lint_fitness_functions(self.workspace / self.rules_path)
        return self.state["definitions"].model_dump(mode="json")

    @property
    def rules_path(self):
        return self.metadata.get("rules_path", "fitness")

    def preserved(self):
        changed = [
            name
            for name, digest in self.metadata["baseline"].items()
            if not (self.workspace / name).is_file()
            or hashlib.sha256((self.workspace / name).read_bytes()).hexdigest() != digest
        ]
        return require(not changed, {"changed_fixture_files": changed})

    def original_expectations(self):
        original = lint_fitness_functions(ROOT / "fixtures" / self.case / self.rules_path)
        current = self.state["definitions"].fitness_functions
        for entry in original.fitness_functions:
            preserved_expectation(entry, current, self.case)
        return {"preserved": [e.function.title for e in original.fitness_functions]}

    def evaluate(self):
        self.state["results"] = check(self.state["definitions"], self.workspace)
        return summary(self.state["results"])

    def target_matches(self):
        selector = {
            "author-function": "EVAL",
            "manual-context": "DEPRECATED",
            "threshold-budget": "oversized",
        }.get(self.case)
        return [
            r
            for r in self.state["results"]
            if r.fitness_function.function.tool
            and (selector is None or selector in (r.fitness_function.function.rules or []))
        ]

    def target(self):
        matches = self.target_matches()
        require(len(matches) == 1, {"matching_functions": summary(matches)})
        result = matches[0]
        self.state["target"] = result.fitness_function.function
        expected_limit = 0 if self.case in {"author-function", "jsonl-adapter"} else 1
        expected_count = 3 if self.case == "build-adapter" else 2
        require(
            result.status == "FAIL"
            and len(result.findings) == expected_count
            and self.state["target"].limit == expected_limit,
            summary(matches),
        )
        return summary(matches)

    def guidance(self):
        function = self.state["target"]
        result = next(r for r in self.state["results"] if r.fitness_function.function == function)
        return require(
            bool(function.guidance)
            and all(f.guidance == function.guidance for f in result.findings),
            {
                "guidance": function.guidance,
                "finding_guidance": [f.guidance for f in result.findings],
            },
        )

    def compliant_results(self, results):
        selected = result_named(results, self.state["target"].title)
        count = 0 if self.case in {"author-function", "jsonl-adapter"} else 1
        require(selected.status == "PASS" and len(selected.findings) == count, summary(results))
        if self.case == "manual-context":
            broad = result_named(results, "Avoid broad API debt")
            require(broad.status == "FAIL" and len(broad.findings) == 1, summary(results))
        return summary(results)

    def compliant(self):
        with tempfile.TemporaryDirectory(prefix="fitness-grade-", dir="/tmp/opencode") as temp:
            scratch = Path(temp) / "workspace"
            shutil.copytree(
                self.workspace, scratch, ignore=shutil.ignore_patterns(".agents", ".git")
            )
            write_compliant_input(scratch, self.case)
            results = check(lint_fitness_functions(scratch / self.rules_path), scratch)
            return self.compliant_results(results)

    def adapter_request(self, config):
        function = self.state["target"]
        tool = self.state["definitions"].tools[function.tool]
        request = {
            "selections": [
                {"id": "verification-request", "rules": function.rules, "config": config}
            ]
        }
        return process(tool.command, json.dumps(request), self.workspace)

    def direct(self, config, count):
        result = self.adapter_request(config)
        require(result.returncode == 0, {"exit": result.returncode, "stderr": result.stderr})
        payload = json.loads(result.stdout)
        require(isinstance(payload, list) and len(payload) == count, payload)
        for item in payload:
            validate_finding(item, self.state["target"])
        return payload

    def configurable_scope(self):
        config = dict(self.state["target"].config)
        require(isinstance(config.get("include"), list) and bool(config["include"]), config)
        config["include"] = ["outside.md"]
        payload = self.direct(config, 1)
        return require(
            all(Path(item["filename"]).name == "outside.md" for item in payload), payload
        )

    def native_error(self):
        config = {**self.state["target"].config, "include": ["missing-verification-input.md"]}
        result = self.adapter_request(config)
        return require(
            result.returncode != 0,
            {"exit": result.returncode, "stderr": result.stderr, "stdout": result.stdout},
        )

    def overlap(self):
        broad = result_named(self.state["results"], "Avoid broad API debt")
        return require(
            len(broad.findings) == 2
            and broad.status == "FAIL"
            and broad.fitness_function.function.guidance != self.state["target"].guidance
            and all(f.guidance == broad.fitness_function.function.guidance for f in broad.findings),
            summary([broad]),
        )

    def manual_context(self):
        manual = result_named(self.state["results"], "Review maintenance impact")
        context = select_context(self.state["definitions"], "maintenance")
        return require(
            manual.status == "NOT AUTOMATED"
            and any(
                e.function.title == manual.fitness_function.function.title
                for e in context.fitness_functions
            ),
            {"manual": summary([manual]), "context": context.model_dump(mode="json")},
        )

    def assess_common(self):
        self.assess("fixture_files_preserved", self.preserved)
        self.assess("valid_lint", self.lint)
        self.assess("existing_expectations_preserved", self.original_expectations)
        self.assess("public_check_executes", self.evaluate)
        self.assess("requested_count_limit_and_failure", self.target)
        self.assess("own_nonempty_guidance", self.guidance)
        self.assess("compliant_input_passes", self.compliant)

    def assess_case(self):
        case_grading.assess(self)
        if self.case == "build-adapter":
            self.assess(
                "opaque_id_and_normalized_findings",
                lambda: self.direct(self.state["target"].config, 3),
            )
            self.assess("configurable_include_scope", self.configurable_scope)
            self.assess("native_execution_error_propagates", self.native_error)
        if self.case == "manual-context":
            self.assess("overlapping_expectations_independent", self.overlap)
            self.assess("manual_expectation_in_context", self.manual_context)

    def report(self):
        self.assess_common()
        self.assess_case()
        return {
            "case": self.case,
            "passed": all(a["passed"] for a in self.assertions),
            "score": sum(a["passed"] for a in self.assertions) / len(self.assertions),
            "assertions": self.assertions,
        }


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path, help="Prepared run directory containing metadata.json")
    parser.add_argument("--output", type=Path)
    return parser.parse_args()


def main():
    args = arguments()
    run = args.run.resolve()
    report = Grader(run).report()
    output = (args.output or run / "grade.json").resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"report": str(output), "passed": report["passed"], "score": report["score"]}))


if __name__ == "__main__":
    main()
