# Writing an adapter

An adapter runs a native tool and translates its diagnostics into Fitness
findings. Keep tool-specific rule selection and configuration handling here.
Use selection IDs to tell Fitness which expectations count each finding and
which expectation supplies its guidance. Adapters without attribution use exact
`tool` + `rule_id` matching.

## Registration

Register its command in `fitness/config.yaml`:

```yaml
description: Commands for evaluating this project's fitness functions.
tools:
  example:
    command: [python, tools/example.py]
    send_input: true
```

Use `send_input: true` when the adapter accepts configuration and rule selections
through JSON stdin. Otherwise stdin is closed. See the
[integration contract](reference.md#provisional-integration-contract) for request
and response schemas, timeouts, and error handling.

## Implementation checklist

1. Read the selected rules and configuration, when input is enabled.
2. Translate them into native arguments or settings. Reject unsupported or
   conflicting settings instead of silently ignoring them.
3. Run the native tool. Distinguish diagnostic exit codes from execution failures.
4. Emit one finding per offender as a flat JSON array on stdout. Send diagnostic
   logs to stderr. Exit zero for successful evaluation, including violations.
5. Preserve useful tool messages and any available filename/location.

An empty array means no violations. Nonzero exits or malformed output are errors;
the core discards partial results. A failed test does not automatically equal one
violation: report each actual offender.

## Ruff example

[`fitness/tool/ruff/adapter.py`](../fitness/tool/ruff/adapter.py) accepts native rule IDs and
families such as `F`, `UP`, and `SIM`. With request selection IDs, it emits the
native code as `rule_id` and attributes each offender to every matching selection,
once per selection. Each function applies its own limit: `F: limit 0` still fails
on an unused import even alongside `F401: limit 1`.

Guidance comes from the most-specific matching selection: `F401` before `F4`
before `F`, then `ALL`, then omitted rules. Ties use request order. Guidance
selection does not change counting, even when that selection passes its limit.
For older callers without selection IDs, the adapter retains single-selector
attribution using the most-specific match across the invocation.

Tool config becomes top-level Ruff settings; function config becomes settings
under `lint`. The adapter encodes these as TOML overrides. Compatible settings
are combined into one invocation; conflicting settings produce an error.

## Testing adapters

Cover clean output, individual findings, rule selection, configuration, and
execution failures. Test normalization logic directly and use real subprocesses
to verify the native tool and JSON protocol. Batch compatible cases when tool
startup is expensive.
