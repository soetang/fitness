---
name: fitness
description: Create or change Fitness functions that express codebase expectations. Use when a user wants to add a Fitness rule, choose selectors and limits, write corrective guidance, or connect an expectation to a tool. References adapter setup and its input/output contract when a new integration is needed.
---

# Fitness

Help the user express codebase expectations as fitness functions and verify them
with Fitness. A probe gathers findings. Evaluation compares each function's
finding count with its limit.

## Read the project first

1. Identify the target repository and work from its root. Adapter commands run in
   the caller's working directory.
2. Read its instructions and existing fitness definitions. Find the definitions
   path from project commands or configuration; the CLI defaults to `fitness/`.
3. Find the project's Fitness command. Use its existing runner or wrapper. In a
   uv project that declares Fitness, `uv run fitness` is an option. Check
   `<fitness-command> --help` before relying on flags. If Fitness is unavailable,
   report that and use the project's setup instructions.
4. Read the relevant documentation below before editing definitions or adapters.
   Specific adapters are documented in their fitness functions. Read those
   definitions for supported rules and settings.

In the command examples below, replace `<fitness-command>` with the project's
command and `<definitions>` with its definitions path.

## Define the expectation

1. Establish the expectation, what counts as one offender, and the intended
   limit. Ask when these are unclear.
2. Look for an existing function or adapter that expresses the expectation.
   Read its definition before adding another selector or configuration setting.
3. If no automated check exists, decide whether to add a manual expectation or
   implement an adapter. A manual expectation is not a passing automated check.

## Write the function

Read the format reference, then edit the appropriate YAML definition file.
Every document needs a nonempty `description` explaining its scope.

- `title` names the expectation, such as "Keep documentation links working".
- `type` classifies it. Reuse a project type when it fits.
- `tool` names a registered command. Omit it for manual expectations.
- `rules` selects native tool rules. Read the adapter's documented selectors;
  do not invent rule IDs. Omit this field only when all findings should count.
- `config` supplies settings understood by that adapter, when needed.
- `limit` is the acceptable finding count and defaults to zero. Choose it from
  the intended expectation, not merely from today's count.
- `guidance` tells the reader how to fix or prevent a violation.

For example, if the project already registers a `links` tool that supports
`broken-link`, add:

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

This example does not register the tool. If the tool is missing, follow the
adapter setup instructions below before checking the function.

For expectations that agents should receive as context, use `include_in_context`
with a context name declared by the project. See the format reference for context
registration. Context membership does not change which findings count.

Keep project rules in their definitions. Link to them from instructions rather
than copying their contents into this skill or other documentation.

## Validate the expectation

Run `<fitness-command> lint --rules <definitions>`, then
`<fitness-command> check --rules <definitions>`. Use `--type <type>` to check one
function type. Lint validates definitions; checking probes the registered tools.

Verify that an actual offender produces a finding and a compliant example does
not. For a new automated expectation, a clean repository alone does not prove
the selector works. Use a disposable example or the adapter's real-process tests.
Inspect overlapping selections: each matching function retains its own limit.

Distinguish violations from adapter or configuration errors. Do not raise limits,
remove selectors, or exclude files merely to make a check pass. Change the
expectation when that is the user's intent. Run the project's required checks
and report the outcome concisely. Manual expectations remain unevaluated.

## When an adapter is needed

Read the [adapter setup guide](https://github.com/soetang/fitness/blob/main/docs/adapters.md)
and the [Fitness/adapter input/output contract](https://github.com/soetang/fitness/blob/main/docs/reference.md#provisional-integration-contract)
before implementing an integration. The contract defines JSON requests and
findings, selection IDs, guidance attribution, UTF-8, exit codes, and errors.
Keep native tool behavior in the adapter. Discuss protocol or data-model changes
before implementing them.

## Documentation

In a Fitness source checkout, read `docs/glossary.md`, `docs/reference.md`, and
`docs/adapters.md` from that checkout. Otherwise use these upstream documents:

- [Glossary](https://github.com/soetang/fitness/blob/main/docs/glossary.md)
- [Format, CLI, and integration contract](https://github.com/soetang/fitness/blob/main/docs/reference.md)
- [Adapter guide](https://github.com/soetang/fitness/blob/main/docs/adapters.md)

Prefer documentation matching the installed Fitness revision. If the installed
CLI or adapter contract differs from these documents, resolve that difference
before changing the integration.
