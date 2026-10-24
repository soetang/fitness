---
name: fitness
description: Use the Fitness CLI to check codebase expectations, diagnose findings, add fitness functions, select agent context, or build Fitness adapters. Use when a project uses Fitness or the user asks to adopt it.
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

## Check and diagnose

Run `<fitness-command> lint --rules <definitions>` before running probes.
Then run `<fitness-command> check --rules <definitions>`. Use `--type <type>`
when the requested scope is one function type.

Read each reported function, its source definition, findings, and guidance.
Distinguish a violated expectation from an adapter or configuration error. Fix
the cause; do not raise limits, remove selectors, or exclude files merely to
make a check pass. Change the expectation when that is the user's intent.

Rerun the affected check after a fix and the project's required checks before
finishing. Report failures or errors concisely. A successful check with no
matching automated functions does not verify manual expectations.

## Add or change a fitness function

1. Establish the expectation, what counts as one offender, and the intended
   limit. Ask when these are unclear.
2. Look for an existing function or adapter that expresses the expectation.
   Read its definition before adding another selector or configuration setting.
3. Edit the appropriate definition file using the format reference. Give the
   function a title that names the expectation and guidance that explains how
   to fix a violation. Use the project's existing types when they fit.
4. If no automated check exists, decide whether to add a manual expectation or
   implement an adapter. A manual expectation is not a passing automated check.
5. Lint the definitions and run the affected checks. Inspect overlapping
   selections: each matching function retains its own limit.

Keep project rules in their definitions. Link to them from instructions rather
than copying their contents into this skill or other documentation.

## Build or change a Fitness adapter

Read the adapter guide and integration contract first. Discuss changes to the
protocol or data model before implementing them.

Keep native selector matching, configuration interpretation, and diagnostic
translation in the adapter. Fitness resolves attribution and evaluates limits.
For overlapping selectors, check which functions count each offender and which
function supplies guidance. Follow the contract's selection-ID rules.

Follow the target project's adapter layout. Register the command in its
definitions, then test it with real native-tool processes. Cover clean output,
findings, selected rules, configuration, and process failures. Include overlap
cases when selectors can match the same offender. Lint and check through Fitness
to verify the registered command and the full protocol.

## Deliver agent context

Read declared context names and function membership before requesting
`<fitness-command> context <name> --rules <definitions>`. Add `--json` when the
caller needs structured data. Context selection does not run probes or evaluate
expectations. Context names do not install hooks; follow the caller's integration
instructions for when and how to deliver them.

## Documentation

In a Fitness source checkout, read `docs/glossary.md`, `docs/reference.md`, and
`docs/adapters.md` from that checkout. Otherwise use these upstream documents:

- [Glossary](https://github.com/soetang/fitness/blob/main/docs/glossary.md)
- [Format, CLI, and integration contract](https://github.com/soetang/fitness/blob/main/docs/reference.md)
- [Adapter guide](https://github.com/soetang/fitness/blob/main/docs/adapters.md)

Prefer documentation matching the installed Fitness revision. If the installed
CLI or adapter contract differs from these documents, resolve that difference
before changing the integration.
