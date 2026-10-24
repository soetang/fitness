"""Batch selected functions into adapter requests and validate their findings."""

import json
from collections.abc import Callable

from pydantic import TypeAdapter, ValidationError

from fitness.contracts import Finding, FitnessError, FitnessFunction, Function, Text, Tool

ExecuteAdapter = Callable[[list[str], str | None], str]


class AdapterFinding(Finding):
    """Accept optional adapter-owned attribution using invocation-local IDs."""

    selection_ids: list[Text] | None = None
    guidance_selection_id: Text | None = None


class EvaluatedFinding(Finding):
    """Pair a diagnostic with the guidance resolved for its expectation."""

    guidance: str | None = None


def _encode_request(tool: Tool, functions: dict[str, Function]) -> str | None:
    """Encode selected rules and configuration when the tool accepts input.

    Args:
        tool: Adapter configuration and input preference.
        functions: Selected functions evaluated by this adapter.
    """
    if not tool.send_input:
        return None
    return json.dumps(
        {
            "config": tool.config,
            "selections": [
                {"id": id_, "rules": f.rules, "config": f.config} for id_, f in functions.items()
            ],
        }
    )


def _run_selected_tool(
    name: str, tool: Tool, functions: dict[str, Function], execute_adapter: ExecuteAdapter
) -> list[AdapterFinding]:
    """Execute one tool and reject malformed or incorrectly attributed findings.

    Args:
        name: Registered tool name expected on every returned finding.
        tool: Adapter command and configuration.
        functions: Selected functions to send in the request.
        execute_adapter: Transport accepting command and optional request text.

    Raises:
        FitnessError: Execution or validation fails, with the tool identified.
    """
    try:
        output = execute_adapter(tool.command, _encode_request(tool, functions))
        findings = TypeAdapter(list[AdapterFinding]).validate_json(output)
        if any(f.tool != name for f in findings):
            raise FitnessError("finding tool does not match the invoked tool")
        for finding in findings:
            _validate_attribution(finding, functions if tool.send_input else {})
    except (ValidationError, FitnessError) as error:
        raise FitnessError(f"tool {name!r}: {error}") from error
    return findings


def _validate_attribution(finding: AdapterFinding, functions: dict[str, Function]) -> None:
    """Reject ambiguous or foreign references before evaluating any findings."""
    ids = finding.selection_ids
    if ids is not None:
        if len(ids) != len(set(ids)):
            raise FitnessError("duplicate selection IDs in a finding")
        if set(ids) - functions.keys():
            raise FitnessError("finding references an unknown selection ID")
    if finding.guidance_selection_id is not None and finding.guidance_selection_id not in (
        ids or []
    ):
        raise FitnessError("guidance selection ID must be one of the finding's selection IDs")


def _attribute_findings(
    functions: dict[str, Function], findings: list[AdapterFinding]
) -> dict[str, list[EvaluatedFinding]]:
    """Resolve attribution and guidance without interpreting native selectors."""
    attributed: dict[str, list[EvaluatedFinding]] = {id_: [] for id_ in functions}
    for finding in findings:
        for id_, function in functions.items():
            matches = (
                id_ in finding.selection_ids
                if finding.selection_ids is not None
                else function.rules is None or finding.rule_id in function.rules
            )
            if matches:
                guide = (
                    functions[finding.guidance_selection_id]
                    if finding.guidance_selection_id
                    else function
                )
                attributed[id_].append(
                    EvaluatedFinding(
                        **finding.model_dump(exclude={"selection_ids", "guidance_selection_id"}),
                        guidance=guide.guidance,
                    )
                )
    return attributed


def collect_findings(
    tools: dict[str, Tool], selected: list[FitnessFunction], execute_adapter: ExecuteAdapter
) -> list[list[EvaluatedFinding]]:
    """Invoke adapters once and attribute findings in selected-function order.

    Args:
        tools: Registered adapters in invocation order.
        selected: Functions remaining after classification filtering.
        execute_adapter: Transport used to run each selected adapter.
    """
    attributed: list[list[EvaluatedFinding]] = [[] for _ in selected]
    for name, tool in tools.items():
        functions = [
            (index, f.function) for index, f in enumerate(selected) if f.function.tool == name
        ]
        if functions:
            selections = {f"selection-{index}": function for index, function in functions}
            findings = _run_selected_tool(name, tool, selections, execute_adapter)
            by_selection = _attribute_findings(selections, findings)
            for index, _ in functions:
                attributed[index] = by_selection[f"selection-{index}"]
    return attributed
