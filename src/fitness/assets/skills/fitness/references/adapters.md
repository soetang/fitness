# Adapter setup

A Fitness adapter runs a native tool and translates its diagnostics into Fitness
findings. It interprets that tool's selectors and configuration. Fitness resolves
finding attribution and compares counts with function limits.

## Register the command

Follow the target project's adapter layout. Register the command in a loaded
definition file, conventionally `fitness/config.yaml`:

```yaml
description: Commands for checking documentation.
tools:
  links:
    command: [python, integrations/links.py]
    send_input: true
```

Commands are argument lists, run without a shell from the caller's working
directory. Use the project's established runtime and dependency setup.

Set `send_input: true` when the adapter reads configuration and selections from
stdin. Otherwise Fitness closes stdin. Read the bundled
[input/output contract](adapter-contract.md) before implementing the adapter.

## Implement and verify

1. Interpret requested selectors and configuration. Reject unsupported or
   conflicting settings rather than silently ignoring them.
2. Run the native tool. Distinguish its diagnostic exit codes from process failures.
3. Translate each offender into one finding with useful native messages and
   source locations. Match selections and choose guidance inside the adapter.
4. Emit the contract's JSON response and normalize native exit codes.
5. Test clean output, findings, selection, configuration, and errors with real
   subprocesses. Test overlapping selections when the tool supports them.
6. Lint the definitions, then check through Fitness to verify the registered
   command and the full request/response exchange.

Document a specific adapter's supported rules and settings in its fitness
functions. Keep this generic protocol separate from native tool semantics.
