# Contributing to Fitness

Project policies live in [fitness/functions](../fitness/functions/), with
integrations in [fitness/config.yaml](../fitness/config.yaml). Read those definitions
for the current rules and guidance.

## Development workflow

CLI output snapshots use Syrupy and live in `tests/__snapshots__/`.
Review output changes there. To intentionally update the context snapshot, run
`uv run pytest tests/test_context_cli.py -n 0 --no-cov --snapshot-update`.

Run `just setup`, then `just update-runner` to initialize the non-editable CLI at
`.fitness-runner/bin/fitness`. Normal checks reuse this snapshot; only
`just update-runner` replaces it after tests pass. See the [justfile](../justfile)
for individual commands.

`just check` runs source and adapter tests, definition/format validation, and fitness
evaluation. Pytest-xdist uses up to four workers; batched import cases share one
`xdist_group` with `loadgroup` scheduling. Pure adapter logic is tested directly;
native execution and JSON handling retain real subprocess tests. Fixtures are in
`fitness/tool/conftest.py`. Use `uv run pytest -n 0` for serial debugging.

## Open prototype questions

- Generate native configuration versus reference existing tool configuration.
- File-level defaults for type/tool.
- Config merging, conflicting selections, and compatible adapter batching.
- Richer completion/error reporting and partial failures.
