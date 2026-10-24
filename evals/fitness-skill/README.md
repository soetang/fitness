# Fitness skill evaluation fixtures

Standalone agent evaluations with offline fixtures; these are not pytest tests. `evals.json`
contains five scenarios. Run each candidate on fresh, identically prepared
workspaces with the same model and execution settings.
Each fixture's `AGENTS.md` defines its Python runtime and Fitness commands. Environment setup
belongs to the fixture, not the skill being evaluated.

Task prompts do not prescribe reading README.md. Fixture READMEs describe project
layout and ordinary native-tool usage, not adapter contracts or task-preservation
instructions. Existing source and definitions remain available for inspection.
The Fitness executable is advertised in every fixture's AGENTS.md. Optional
`--instructions instructions/cli-command.md` adds proactive CLI/help guidance.
Agents may choose to read project files. Reports from the earlier README-directed
protocol are marked and must not be pooled with corrected-protocol results.

- `author-function`: add an expectation using an existing scanner.
- `build-adapter`: integrate a native TODO scanner.
- `manual-context`: combine overlapping expectations and manual context.
- `threshold-budget`: distinguish a byte threshold from an offender budget, using
  a project wrapper and a nondefault definitions directory.
- `jsonl-adapter`: normalize JSON Lines, native exit codes, Unicode locations,
  and multiple occurrences on one line.

From the repository root:

```sh
uv run python evals/fitness-skill/prepare.py author-function \
  --output /tmp/opencode/fitness-existing-author \
  --skill /absolute/path/to/candidate/fitness
uv run python evals/fitness-skill/run.py \
  /tmp/opencode/fitness-existing-author/workspace \
  /tmp/opencode/fitness-existing-author/prompt.txt \
  /tmp/opencode/fitness-existing-author/agent --with-skill
uv run python evals/fitness-skill/grade.py /tmp/opencode/fitness-existing-author
```

`prepare.py CASE --output RUN_DIR [--skill DIR] [--fitness EXECUTABLE]` requires
a new output directory. The candidate directory must contain `SKILL.md`; its
contents are copied into `workspace/.agents/skills/fitness/`. Omit `--skill` to
prepare a bare fixture. The default executable is the repository's
`.fitness-runner/bin/fitness`. Only selected project fixtures and the candidate
skill are copied into the workspace. Give the agent `prompt.txt` as its task and
`workspace/` as its working directory; do not expose sibling evaluator metadata.
Python input fixtures use `.py.fixture` filenames in this repository; preparation
restores `.py` names without changing their contents. They are task data, including
deliberate offenders, rather than evaluation-runner code.

`grade.py RUN_DIR [--output REPORT.json]` reads the finished workspace and writes
`RUN_DIR/grade.json` by default. Named assertions include evidence and continue
after failures; check `passed` and `score` in the JSON, rather than the process
exit code, for evaluation outcomes. Missing or invalid run metadata is a setup
error. Checks use public Fitness contracts and real subprocesses with a 30-second
per-process timeout. Compliant-input probes use disposable copies under
`/tmp/opencode`, leaving submitted sources intact. Fixture hashes and normalized
original expectations detect edits to supplied inputs. Guidance grading verifies
nonempty, independently resolved guidance; human review should assess wording.

## Agent runs and usage

`run.py WORKSPACE PROMPT_FILE OUTPUT_DIR [--with-skill] [--model PROVIDER/MODEL]` starts a fresh OpenCode
session using `openai/gpt-6-luna`, waits for completion, and saves the prompt,
session metadata, messages, and `usage.json`. It requires an authenticated OpenCode
installation. For a baseline, omit both preparation's `--skill` and the runner's
`--with-skill`. The task prompt and fixture files stay identical.
Use `--model openai/gpt-6.1-sol` for a separate model comparison.

Usage includes provider-reported input, output, reasoning, and cache tokens,
assistant steps, and elapsed time. These are totals across the session, not just
the final response. Keep cache and reasoning counts separate when comparing runs.
New runs also record explicit reference-file reads, unique reference files,
recognized `docs functions`/`docs adapters` shell commands, and total tool calls.
These describe observable tool activity, not private model reasoning. Inspect the
trace when documentation is accessed through an indirect script instead.

For a channel-separated comparison, pass `--fitness` and `--skill-fitness` to
`batch.py`. The former serves `without-skill`, `cli-led`, and `cli-conditional`;
the latter serves file-based skill candidates. Run `without_docs.py` with the
same installed Fitness Python environment to provide the second CLI: it removes
the docs command from registration and help while retaining the other commands.
Record both executable paths with the results. This measures documentation
delivery channels, unlike the earlier shared-CLI comparison.

Use `--natural-skills` to make skills available without requesting a skill read
in the task prompt. Candidates can contain a single `SKILL.md` or multiple skill
directories. Multiple-skill candidates require natural discovery. `--cli-variants`
lists the candidates receiving the docs-enabled executable; other candidates use
`--skill-fitness`. Natural-discovery batches use fresh runs.

Usage records skill-tool calls and direct `SKILL.md` reads separately from
reference reads and docs commands. Calls record attempts; inspect tool results
before treating them as successful loads. Skill availability is recorded through
the prepared candidate paths. These runs test activation as well as content and
are distinct from earlier runs that explicitly requested a skill read.

`--instructions FILE` appends optional fixture instructions to AGENTS.md.
`@FITNESS_COMMAND@` in that file resolves to `sh tools/fitness.sh` for wrapper
fixtures, or the supplied Fitness executable otherwise. The exact command can
therefore be advertised directly in AGENTS.md without assuming an installation.
`usage.py SESSION_ID OUTPUT_DIR` can collect the same data from an existing session.

Repeat for `build-adapter`. Edit a copy of the skill, prepare fresh workspaces,
and compare grades and usage. Reject revisions that lose task correctness.
Run `manual-context` alongside the other scenarios. A single run per case gives
exploratory evidence, not a stable benchmark.

To repeat every case in fresh Luna sessions:

```sh
uv run python evals/fitness-skill/batch.py /tmp/opencode/fitness-repeated \
  --candidates /tmp/opencode/fitness-candidates \
  --variants without-skill original candidate --repetitions 3
```

Candidate names identify subdirectories beneath `--candidates`; `without-skill`
uses no skill. Run order is shuffled with a fixed seed. `--reuse-first DIR` can
reuse completed first runs laid out as `DIR/VARIANT/CASE`. Reuse only runs with
identical prompts, fixtures, candidate contents, model, and settings. Results are
listed in `run-index.json`; inspect recorded errors as well as grades.
Use `--cases CASE ...` to run a subset when extending the scenario set.

Keep candidates fixed during repeated runs.
Compare correctness before token counts. Report token categories and timing by
model; token counts alone do not establish relative monetary cost across models.

`summarize.py RUN_INDEX OUTPUT.json` calculates pass counts and per-case token/time
means and ranges. See [the 2026-10-24 results](results/2026-10-24.md) for the first
repeated comparison and a separate Sol spot-check.
The [documentation-channel comparison](results/2026-10-24-channels.md) covers
150 fresh runs with CLI docs unavailable to file-based skills and actionable
empty-context errors for all variants. Its elapsed times are observational;
concurrency and possible provider limits prevent a reliable speed ranking.
The [natural-discovery comparison](results/2026-10-24-activation.md) tests lean
adapter-first, adapter-only, and separate adapter/function skills without forced
skill reads, including observed activation and 105 per-run measurements.
Those earlier reports retain their README-directed protocol warnings. The
[corrected fixture comparison](results/2026-10-24-corrected-activation.md) records
135 fresh runs without forced README reading or answer-sheet fixture guidance,
including strict pass counts, mean assertion scores and failure evidence.

Keep generated workspaces and transcripts under `/tmp/opencode/`. Only fixtures,
prompts, graders, and summarized results belong in the repository. Preparation
and grading do not launch agents, install dependencies, or access the network.
