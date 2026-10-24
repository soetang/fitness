# Writing an adapter

An adapter runs a native tool and translates its diagnostics into Fitness
findings. The adapter interprets the tool's rule selectors and configuration.
Echo a selection ID in each finding's optional `id` to identify one function.
Each function supplies its own guidance. Legacy findings without an ID are
matched by tool name and exact rule ID.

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
as JSON on stdin. Otherwise Fitness closes stdin. See the
[integration contract](reference.md#integration-contract) for request
and response schemas and error handling. A probe waits for completion without
an imposed timeout. Tool definitions accept only `command` and `send_input`.
The request contains only `selections`; each selection includes adapter-specific
function `config`, using `{}` when no settings are supplied.

## Implementation checklist

1. Read the selected rules and configuration when input is enabled.
2. Translate them into native arguments or settings. Reject unsupported or
   conflicting settings.
3. Run the native tool. Distinguish diagnostic exit codes from execution failures.
4. Emit one finding per offender per matching function as a flat JSON array on
   stdout, echoing that function's selection ID. Multiple matching selectors in
   one function still count the offender once. Send diagnostic logs to stderr.
   Exit zero for successful evaluation, including violations.
5. Preserve the tool's messages, filenames, and source locations when available.

An empty array means no violations. Fitness treats nonzero exits or malformed
output as errors and discards partial results. Report each offender as a finding.
A failed test may represent several offenders.

## Testing adapters

Cover clean output, individual findings, rule selection, configuration, and
execution failures. Test normalization logic directly and use real subprocesses
to verify the native tool and JSON protocol. Batch compatible cases when tool
startup is expensive.
