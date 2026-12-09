# Contributing to Fitness

Read [fitness/functions](../fitness/functions/) for project rules and guidance.
[fitness/config.yaml](../fitness/config.yaml) registers the tools.

## Development workflow

The [executable requirements](../requirements/) describe Fitness behavior in
Gherkin. Start with a `Rule` and concrete examples in the file for the user goal.
Their pytest-bdd steps live under `tests/features/` and run with the normal suite.
To run just the context-request examples:
`uv run pytest tests/features/context/test_request_context.py -n 0 --no-cov`.

CLI output snapshots use Syrupy and live in `tests/__snapshots__/`.
Review output changes there. To update the context snapshot, run
`uv run pytest tests/test_context_cli.py -n 0 --no-cov --snapshot-update`.

Run `just setup`, then `just update-runner` to initialize the non-editable CLI at
`.fitness-runner/bin/fitness`. Normal checks reuse this snapshot; only
`just update-runner` replaces it after tests pass. See the [justfile](../justfile)
for individual commands.

`just check` runs tests, validates definitions and formatting, and evaluates fitness
functions. Pytest-xdist uses up to four workers. Batched import tests share one
`xdist_group` with `loadgroup` scheduling. Tests call adapter logic directly and
run real subprocesses to check native tools and JSON handling. Fixtures are in
`fitness/tool/conftest.py`. Use `uv run pytest -n 0` to debug tests without parallel workers.

## Agent skill evaluations

The [standalone skill evals](../evals/fitness-skill/README.md) measure agent task
correctness and token usage with and without the bundled skill. They run
separately from pytest and `just check`.

## Open design questions

- Should Fitness generate native tool configuration or reference existing files?
- Should definition files allow default types and tools?
- How should adapters merge configuration, reject conflicts, and batch compatible selections?
- How should Fitness report completion, errors, and partial failures?
