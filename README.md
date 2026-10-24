# Fitness

Fitness is a CLI prototype for checking codebase expectations. Define each
expectation as a fitness function with a configurable violation limit.

- `fitness lint` validates definitions offline.
- `fitness check` runs tools and reports whether expectations pass.
- `fitness context <name>` supplies selected expectations as Markdown or `--json`.

## Quick start

Requires Python 3.11+ and [uv](https://docs.astral.sh/uv/).

```sh
uv sync --locked
uv run fitness lint --rules tests/fixtures/definitions --verbose
uv run fitness check --rules tests/fixtures/definitions --type migration
```

Remove `--type migration` to check all example functions. One example fails by
design. Use `--rules` to point to your own YAML file or directory.

## Development

With [just](https://just.systems/) installed:

```sh
just setup
just update-runner  # Install the runner. Rerun after checked changes.
just check
```

## Planned work

These ideas still need design decisions:

- [ ] Deliver named agent contexts on file changes or events.
- [ ] Define expectations for agent tool use through hooks.
- [ ] Package a skill for using Fitness and adding functions and adapters.
- [ ] Support shared and package-specific functions across multiple codebases.
- [ ] Allow projects to reuse fitness functions from remote Git collections.

## Documentation

- [Glossary](docs/glossary.md)
- [Definitions and CLI behavior](docs/reference.md#definitions)
- [Writing an adapter](docs/adapters.md)
- [Technical reference](docs/reference.md)
- [Contributing](docs/contributing.md)
