# Adapter setup

A Fitness adapter runs a native tool and translates diagnostics into findings.

## Register the command

Register the command in a loaded definition file, conventionally `fitness/config.yaml`:

```yaml
description: Commands for checking documentation.
tools:
  links:
    command: [python, integrations/links.py]
    send_input: true
```

Tool definitions accept only `command` and `send_input`; adapter settings belong
in each function's `config`.

Set `send_input: true` to receive selections and configuration on stdin as defined
in the [input/output contract](adapter-contract.md).

## Native tool mapping

The adapter interprets selectors and configuration and rejects unsupported or
conflicting settings. Map native diagnostic exit codes to findings and process
failures to evaluation errors. Preserve native messages and locations.

Document supported rules and settings in the adapter's fitness functions.
