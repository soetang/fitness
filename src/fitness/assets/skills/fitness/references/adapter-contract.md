# Fitness/adapter input/output contract

## Process boundary

Fitness invokes each selected tool once without a shell, in the caller's working
directory. The timeout is 60 seconds. Stdin, stdout, and stderr use UTF-8.
Invalid UTF-8 on either output stream is an evaluation error, even on a
successful exit.

## Input

With `send_input: false`, the default, Fitness closes stdin. With
`send_input: true`, it sends one JSON object:

```json
{
  "config": {},
  "selections": [
    {"id": "selection-0", "rules": ["broken-link"], "config": {}},
    {"id": "selection-1", "rules": null, "config": {}}
  ]
}
```

Top-level `config` applies to the whole invocation. Each selection represents
one selected fitness function's rules and configuration. Omitted function rules
become `null`. The adapter interprets selectors and native settings.

Selection IDs are opaque, temporary, and unique within the invocation. Return
the supplied IDs for attribution; do not construct, interpret, or persist them.
A selection represents the whole function, not one individual rule string.

## Output

Successful adapters exit with code 0, including when they find violations, and
write one flat JSON array to stdout. Write diagnostic logs to stderr. An empty
array means no findings. Nonzero exits, timeouts, and malformed responses are
evaluation errors; Fitness discards partial results.

```json
[
  {
    "tool": "links",
    "rule_id": "broken-link",
    "tool_message": "Link target was not found.",
    "selection_ids": ["selection-0", "selection-1"],
    "guidance_selection_id": "selection-0",
    "filename": "docs/guide.md",
    "location": {"row": 12, "column": 5}
  }
]
```

`tool`, `rule_id`, and `tool_message` are required. The tool name must match the
registered tool being invoked. Filename and location are optional. Row and column
numbers start at one. Preserve the native rule ID and useful diagnostic text.

## Attribution and guidance

List every matching function's selection ID in `selection_ids`. Report one
finding per offender with all its matching IDs, rather than duplicating it per
selector. An offender counts once within a selection even if several of that
selection's rules match. Each matched function independently applies its limit.

IDs must be unique in the list and belong to the selections sent to this tool.
Unknown or duplicate IDs are errors. An empty list counts nowhere.

If `selection_ids` is omitted or null, Fitness matches the reported rule ID
exactly against each function's rules. A function with omitted rules counts all
findings in this fallback mode. This also supports tools without stdin input.

Optional `guidance_selection_id` must name one of the finding's `selection_ids`.
Fitness displays that function's guidance even if the function passes its limit.
If it has no guidance, none is displayed. Without a guidance ID, Fitness uses
each counted function's own guidance. The adapter decides selector specificity;
Fitness only resolves references and applies limits.
