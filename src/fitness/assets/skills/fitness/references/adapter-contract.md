# Fitness/adapter input/output contract

## Process boundary

Fitness invokes each selected tool once without a shell, in the caller's working
directory. Fitness imposes no timeout; a probe waits for completion.
Stdin, stdout, and stderr use UTF-8.
Invalid UTF-8 on either output stream is an evaluation error, even on a
successful exit.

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

The request contains only `selections`. Each selection represents one selected
fitness function's rules and configuration and always includes `config`: the
function's adapter-specific settings, or `{}` when no settings are supplied.
Omitted function rules become `null`. The adapter interprets selectors and native
settings. YAML tool definitions accept only `command` and `send_input`.

For an adapter that supports an `include` setting, the first selection's settings
come from a function such as:

```yaml
description: Expectations for documentation links.
functions:
  - title: Keep documentation links working
    type: documentation
    tool: links
    rules: [broken-link]
    config:
      include: ["docs/**"]
    limit: 0
```

Fitness passes `config` through unchanged. `include` is illustrative adapter
configuration, not a built-in Fitness setting. Configuration belongs to the whole
selection, including all its rule selectors. Split functions when their settings
need to differ.

Selection IDs are opaque, temporary, and unique within the invocation. Return
the supplied IDs for attribution; do not construct, interpret, or persist them.
A selection represents the whole function, not one individual rule string.

## Output

Successful adapters exit with code 0, including when they find violations, and
write one flat JSON array to stdout. Write diagnostic logs to stderr. An empty
array means no findings. Nonzero exits and malformed responses are
evaluation errors; Fitness discards partial results.

```json
[
  {
    "tool": "links",
    "rule_id": "broken-link",
    "tool_message": "Link target was not found.",
    "id": "selection-0",
    "filename": "docs/guide.md",
    "location": {"row": 12, "column": 5}
  },
  {
    "tool": "links",
    "rule_id": "broken-link",
    "tool_message": "Link target was not found.",
    "id": "selection-1",
    "filename": "docs/guide.md",
    "location": {"row": 12, "column": 5}
  }
]
```

`tool`, `rule_id`, and `tool_message` are required. The tool name must match the
registered tool being invoked. Filename and location are optional. Row and column
numbers start at one. Preserve the native rule ID and useful diagnostic text.

## Attribution and guidance

Each result's optional single `id` echoes the request selection ID for one
function. It must belong to a selection sent to this tool; an unknown ID is an
evaluation error. Emit a separate result for each function matching an offender,
as above. Count that offender once within each function even if several of its
selectors match. Each function independently applies its limit.

For legacy responses with `id` omitted or null, Fitness matches the reported rule
ID exactly against each function's rules. A function with omitted rules counts
all findings in this fallback mode. This compatibility fallback also supports
`send_input: false`.

Each function uses only its own guidance. If it has no guidance, none is
displayed. The adapter determines selector matches; Fitness resolves references
and applies limits.
