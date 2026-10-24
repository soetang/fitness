# Fitness

Fitness is a CLI for checking codebase expectations. Define each
expectation as a fitness function with a configurable violation limit.

- `fitness lint` validates definitions offline.
- `fitness check` runs tools and reports whether expectations pass.
- `fitness context <name>` supplies selected expectations as Markdown or `--json`.
- `fitness docs functions` explains definitions and CLI commands offline.
- `fitness docs adapters` provides the complete adapter guide, including definitions.

Run `fitness` or `fitness --help` to see commands and choose a guide. Both exit successfully.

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

## Agent skill

Fitness includes an agent skill for writing and validating fitness functions.
It includes references for function authoring, adapter setup, and the input/output
contract, available offline. Install it from your project's root:

```sh
fitness skill install
```

This writes `.agents/skills/fitness/SKILL.md` and its `references/` directory.
Use `--directory .opencode/skills`
to choose another skills directory. Rerun the command after upgrading Fitness
to replace installed skill files with the bundled versions. Other files are preserved.

In this source checkout, use `uv run fitness skill install`. Ask your agent to
load the `fitness` skill after installation.

## Planned work

These ideas still need design decisions:

- [ ] Deliver named agent contexts on file changes or events.
- [ ] Define expectations for agent tool use through hooks.
- [ ] Support shared and package-specific functions across multiple codebases.
- [ ] Allow projects to reuse fitness functions from remote Git collections.

## Documentation

- [Glossary](docs/glossary.md)
- [Definitions and CLI behavior](docs/reference.md#definitions)
- [Writing an adapter](docs/adapters.md)
- [Technical reference](docs/reference.md)
- [Contributing](docs/contributing.md)
