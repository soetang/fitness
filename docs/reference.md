# Technical reference

This page describes Fitness's configuration format, adapter protocol, and Python
API. For work on Fitness itself, see [Contributing](contributing.md).

## Definitions

`--rules` defaults to `fitness` and accepts a YAML file or recursive directory.
`--type` filters check execution by function type.

```yaml
description: Expectations for the quality of documentation links.
tools:
  links:
    command: [python, integrations/links.py]
    send_input: true
functions:
  - title: Keep documentation links working
    type: documentation
    tool: links
    rules: [broken-link]
    limit: 0
    guidance: Update or remove broken links.
```

Every YAML document requires a nonempty `description` explaining its scope,
including documents that only define tools. Files may group functions by subject
and contain multiple types. Descriptions do not affect selection or execution.
Fitness does not send them to adapters.

Functions require `title` and `type`. Omit `tool` for manual expectations. Omit
`rules` to count all findings from a tool. `limit` defaults to zero. Optional
guidance supplements tool messages. See the [glossary](glossary.md) for terminology.
Lint validates definitions offline, including references and unknown fields.

## Agent context

Register user-defined context names in any loaded definition document:

```yaml
description: Context names for agent integrations.
contexts: [startup, python]
```

On a function, use `include_in_context: startup` or
`include_in_context: [startup, python]`. Omission or `[]` means no inclusion.
Names are case-sensitive. Lint rejects undeclared references and duplicate context
declarations, including duplicates across files. Fitness loads all YAML files
under `--rules` recursively. It treats `config.yaml` like any other definition file.

```sh
fitness context startup
fitness context python --json
fitness context startup --rules path/to/definitions
```

Markdown output contains each selected function's title and optional guidance in
definition-loading order. JSON contains `context` and `fitness_functions`; each
entry contains the complete normalized `function` and its `source` location.
A registered empty context succeeds with no Markdown output or an empty
`fitness_functions` array. The command exits with code 2 for unknown contexts or invalid definitions.
Selection never executes adapters. Context membership does not affect checking.

Fitness does not assign behavior to context names. The caller decides when to
request context, how to deliver it, and whether to suppress repeated delivery.
The agent's tools determine whether instructions can expand shell commands.

## Agent skill installation

`fitness skill install` installs the skill bundled with the Python package into
`.agents/skills/fitness/`, relative to the current directory. It installs a short
`SKILL.md` and a `references/` directory containing function-authoring guidance,
adapter setup, and the input/output contract. It works
without a source checkout or network access.

Use `--directory <path>` to select the parent skills directory. Running the
command again replaces bundled files, including local edits to those files.
It preserves other files. Installation errors exit
with code 2.

## Provisional integration contract

Each selected tool runs once, without a shell, in the caller's working directory.
Commands have a 60-second timeout. Fitness closes stdin when `send_input` is false,
the default.
Adapter stdin, stdout, and stderr use UTF-8. Invalid UTF-8 output is an evaluation
error, even on stderr when the command succeeds.
With `send_input: true`, stdin receives JSON:

```json
{"config": {}, "selections": [{"id": "selection-0", "rules": ["broken-link"], "config": {}}]}
```

Top-level config applies to the whole invocation. Selections hold each function's
settings. Omitted rules become `null`. Adapters interpret configuration and
selectors. See the [adapter guide](adapters.md). Fitness sends no configuration
when input is disabled.

Each selection has a temporary `id`, unique within the invocation. It identifies
one function's complete selection. Adapters return these IDs to assign findings
to functions. Do not interpret or persist the IDs.

Successful integrations exit with code 0, even when findings exist, and emit only a flat
JSON array on stdout. Send diagnostics to stderr. An empty array means zero
violations. Fitness treats nonzero exits, timeouts, and malformed output as
evaluation errors and discards partial results. Wrappers must translate native
tool exit codes to this convention.

```json
[
  {
    "tool": "links",
    "rule_id": "broken-link",
    "tool_message": "Link target was not found.",
    "selection_ids": ["selection-0"],
    "guidance_selection_id": "selection-0",
    "filename": "docs/guide.md",
    "location": {"row": 12, "column": 5}
  }
]
```

Filename and location are optional. Row and column numbers start at one. The tool
name must match the invoked tool. A function passes when its finding count is at
or below its limit.

Use `selection_ids` to list every function that counts this offender.
An offender counts once per listed selection, even when several selectors within
that selection match. IDs must be unique in the list and belong to selections
sent to this tool. An empty list counts nowhere. Unknown or duplicate IDs are
evaluation errors. When `selection_ids` is omitted or null, Fitness uses exact
reported `rule_id` matching. A function that omits rules counts all findings in this fallback mode.
This fallback also supports integrations with `send_input: false`.

Use `guidance_selection_id` to choose guidance from one of the finding's
`selection_ids`. Fitness shows that guidance with the diagnostic, even if the
chosen function passes its limit. Without this field, guidance comes from each
counted function. If the chosen function has no guidance, none is shown.
The adapter decides specificity and overlap. Fitness resolves references
and applies each function's independent limit. Report one finding per offender,
with all matching IDs, rather than duplicating findings per selector.

The CLI exits with code 0 when validation or checks pass, 1 for violations, and 2
for configuration or execution errors. Check prints only failures or `success`.
It also prints `success` when no automated functions match. Fitness does not
evaluate manual expectations.

## Python API

`fitness.features.lint.contract.lint_fitness_functions(path)` loads and validates
fitness functions offline. It returns `FitnessFunctions` with source locations
and overlap warnings. The check contract exposes
`check_fitness_functions(fitness_functions, execute_adapter=..., type_=...)`,
returning `CheckResult` objects whose findings include resolved `guidance`.
Both raise `FitnessError` for errors. Neither prints output nor exits the process.

`fitness.features.context.contract.select_context(fitness_functions, name)` accepts
validated definitions and returns a `ContextResult` containing the context name
and selected functions with their source locations. Use `.markdown()` for instructions
or `.model_dump_json()` for full JSON. Unknown contexts raise `FitnessError`.

`execute_adapter` accepts a command and optional JSON stdin and returns stdout.
The check contract also provides `execute_adapter_process`, which runs the command
in a subprocess. `Tool` holds the YAML command definition. An adapter is the
program that command runs. Shared domain models live in `fitness.contracts`.
