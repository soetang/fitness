# Fitness/adapter input/output contract

## Process boundary

Commands are argument lists. Fitness invokes each selected tool once without a
shell in the caller's working directory. Probes wait for completion with no timeout. Stdin, stdout, and stderr
use UTF-8. Invalid UTF-8 on either output stream is an evaluation error even if
the process exits successfully.

## Input

With `send_input: false`, the default, Fitness closes stdin. With
`send_input: true`, it sends one JSON object:

```json
{
  "selections": [
    {"id": "selection-0", "rules": ["broken-link"], "config": {"include": ["docs/**"]}},
    {"id": "selection-1", "rules": null, "config": {}}
  ]
}
```

The request contains only `selections`, with no top-level `config`. Each selection
represents one function and always includes its adapter-specific `config`, or `{}`
if omitted. Omitted rules become `null`.

The first selection represents the [function example](functions.md#write-a-definition).

Fitness passes `config` unchanged. The adapter defines `include`, not Fitness.
Configuration applies to all selectors in the function.
Split functions when settings differ.

Selection IDs are opaque, temporary, and unique within an invocation. Return the
supplied IDs; do not construct, interpret, or persist them. Each identifies a
whole function, not an individual rule.

## Output

Adapters exit 0 even with violations and write one flat JSON array to stdout.
An empty array means no findings. Send logs to stderr. Nonzero exits and malformed
responses are evaluation errors; Fitness discards partial results.

```json
[
  {
    "tool": "links",
    "rule_id": "broken-link",
    "tool_message": "Link target was not found.",
    "id": "selection-0",
    "filename": "docs/guide.md",
    "location": {"row": 12, "column": 5}
  }
]
```

`tool`, `rule_id`, and `tool_message` are required. `tool` must match the invoked
registered tool. Filename and location are optional; rows and columns start at
one. Preserve native rule IDs and useful diagnostic text.

## Attribution and guidance

Each result's optional `id` echoes a single selection sent to this tool. Unknown
IDs are evaluation errors. Emit a separate result for each function matching an
offender. Here, emit another result with `id: "selection-1"` for the same offender.
Count it once per function even if several selectors match.
Each function applies its own limit and displays only its own guidance, or none
if absent.

For legacy responses with `id` omitted or null, Fitness matches the reported rule
ID exactly against each function's rules. Functions with omitted rules count all
findings in this fallback, which also supports `send_input: false`.

The adapter matches selectors; Fitness resolves references and applies limits.
