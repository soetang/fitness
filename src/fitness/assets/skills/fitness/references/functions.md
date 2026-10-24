# Writing fitness functions

## Read existing definitions

Find the project's definitions path from its commands or configuration. Fitness
defaults to `fitness/` and loads YAML files recursively. A path may also name one
YAML file. Read related functions and registered tools before adding a definition.

Choose the expectation and the unit being counted. For example, a link check
might count each broken link rather than each file containing one. Choose the
limit from the intended expectation, not merely from today's count.

## Write a definition

Every YAML document needs a nonempty `description` explaining its scope.

- `title` names the expectation.
- `type` is one user-defined classification. Reuse an existing project type when
  it fits.
- `tool` names a registered command. Omit it for manual expectations.
- `rules` selects native tool rules. Use selectors supported by the adapter.
  Omit this field only when all findings should count.
- `config` supplies settings understood by that adapter, when needed. It belongs
  to the function; its request selection always includes `config`, using `{}`
  when settings are omitted.
- `limit` is the acceptable finding count and defaults to zero.
- `guidance` explains how to fix or prevent a violation.

If the project already registers a `links` tool that supports `broken-link`:

```yaml
description: Expectations for documentation links.
functions:
  - title: Keep documentation links working
    type: documentation
    tool: links
    rules: [broken-link]
    limit: 0
    guidance: Update the link target or remove the obsolete link.
```

If no tool checks the expectation, decide whether to add a manual expectation
or follow [Adapter setup](adapters.md). A function without `tool` is manual;
Fitness does not evaluate it or report it as passed.

## Include expectations in agent context

Declare context names in a loaded definition document:

```yaml
description: Context names for agent integrations.
contexts: [startup, documentation]
```

On a function, set `include_in_context: startup` or a list such as
`include_in_context: [startup, documentation]`. Names are case-sensitive and must
be declared exactly once across the loaded definitions. Omission means no inclusion.

Use `<fitness-command> context startup --rules <definitions>` to get Markdown,
or add `--json` for structured data. Replace the placeholders with the project's
command and definitions path. Context selection does not probe tools or evaluate
expectations. The caller decides when to request and deliver context.

## Validate the expectation

Run `<fitness-command> lint --rules <definitions>`, then
`<fitness-command> check --rules <definitions>`. Use `--type <type>` to check one
function type. Lint validates definitions offline; checking probes tools.

Verify that an offender produces a finding and a compliant example does not.
A clean repository alone does not prove a selector works. Use a disposable
example or real-process adapter tests.

Inspect overlaps: each matching function retains its own limit and guidance.
An offender counts once within each matching function. A narrower
selector does not exempt an offender from a broader function. See the
[input/output contract](adapter-contract.md) for attribution details.

CLI exit codes are 0 for success, 1 for violations, and 2 for configuration or
evaluation errors. A check with no matching automated functions also succeeds;
it does not verify manual expectations. Fix the cause of failures rather than
changing limits or selectors unless the user intends to change the expectation.
