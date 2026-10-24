# Writing fitness functions

Fitness loads YAML recursively from `fitness/` by default, or accepts a single
YAML file. Project commands may supply another definitions path.

## Write a definition

Every YAML document needs a nonempty `description` of its scope.

- `title` names the expectation.
- `type` is one user-defined classification. Reuse a project type when it fits.
- `tool` names a registered command. Omit it for manual expectations.
- `rules` selects native rules using adapter-supported selectors. Omit it only
  when all findings should count.
- `config` supplies adapter settings for this function.
- `limit` is the acceptable finding count and defaults to zero.
- `guidance` explains how to fix or prevent a violation.

For a registered `links` tool supporting `broken-link` and `include`:

```yaml
description: Documentation links.
functions:
  - title: Keep links working
    type: documentation
    tool: links
    rules: [broken-link]
    config:
      include: ["docs/**"]
    limit: 0
    guidance: Update the link target or remove the obsolete link.
```

Without a suitable tool, use [Adapter setup](adapters.md) or a manual function.
Fitness neither evaluates manual functions nor reports them as passed.

## Include expectations in agent context

Declare context names in a loaded definition document:

```yaml
description: Context names for agent integrations.
contexts: [startup, documentation]
```

On a function, set `include_in_context: startup` or
`include_in_context: [startup, documentation]`. Names are case-sensitive and must
be declared exactly once across the loaded definitions. Omission means no inclusion.

Use the project's command and definitions path in
`<fitness-command> context startup --rules <definitions>`. Add `--json` for JSON
instead of Markdown. Context selection neither probes nor evaluates.
A context without member functions is an error.

## CLI commands

Run `<fitness-command> lint --rules <definitions>`, then
`<fitness-command> check --rules <definitions>`. Use `--type <type>` to check one
function type. Lint validates definitions offline; checking probes tools.

A narrower selector does not exempt offenders from a broader function.

CLI exits are 0 for success, 1 for violations, and 2 for configuration or evaluation
errors. Checks with no matching automated functions succeed without verifying
manual expectations.
