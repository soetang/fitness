---
name: fitness
description: Create or change Fitness functions that express codebase expectations. Use when adding a Fitness rule, choosing selectors and limits, writing corrective guidance, or connecting an expectation to a tool.
---

# Fitness

A fitness function defines an expectation. A probe gathers findings; evaluation
compares each function's finding count with its limit.

1. Work from the target repository's root. Read its instructions and existing
   fitness definitions. Use its established Fitness command, such as
   `uv run fitness`, rather than assuming `fitness` is on PATH.
2. Establish the expectation, what counts as one offender, and the intended limit.
   Look for an existing function or tool before adding one.
3. Read [Writing fitness functions](references/functions.md) before editing a
   definition. It covers fields, examples, contexts, and validation.
4. If a new integration is needed, read [Adapter setup](references/adapters.md)
   and the [input/output contract](references/adapter-contract.md). Keep native
   tool behavior in the adapter. Discuss protocol changes before implementing them.
5. Lint the definitions and check the expectation with both an offender and a
   compliant example. Run the project's required checks and report the outcome.

Keep project rules in their definitions and link to them. Read specific adapters'
fitness functions for supported selectors and settings. Do not weaken an
expectation merely to make a check pass.
