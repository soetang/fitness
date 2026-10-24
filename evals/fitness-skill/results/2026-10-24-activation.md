# Natural skill discovery evaluation, 2026-10-24

See the [corrected fixture rerun](2026-10-24-corrected-activation.md) for the new
protocol, scores and results. The historical measurements below remain unchanged.

> **Protocol correction:** “Natural” here meant only that skill loading was not
> forced. Every experiment below still instructed agents to read README.md first;
> scenario prompts also directed README access, and READMEs supplied CLI commands.
> That differs from the user's ordinary AGENTS.md-driven workflow. These runs
> therefore do not establish natural end-to-end discovery or justify choosing a
> production setup on that basis. The measurements and failure traces remain
> accurate for the old protocol. Workflow-level recommendations are withdrawn
> pending evaluation without README directives or README command hints.

## Setup

This follows the [documentation-channel comparison](2026-10-24-channels.md).
Seven variants each ran five scenarios three times using GPT-6 Luna with default
settings: 105 measured runs. Four sessions ran concurrently in shuffled order.
Unlike previous experiments, the prompt did not request a skill read. Skills were
available through OpenCode's project discovery, letting the agent choose whether
to load them. Runtime setup stayed in fixture instructions.

All variants used the same CLI package and actionable empty-context errors.
File-based variants used the evaluation entry point with `docs` unregistered.
No-skill and CLI-guided variants retained CLI docs. This is a comparison of whole
guidance setups, not an isolation of skill descriptions from CLI availability.

Candidates were frozen before evaluation:

- No preinstalled skill.
- Adapter-first: the previous 1,569-token bundle.
- Lean adapter-first: 1,442 tokens after another unslop pass, preserving routing
  and contract details.
- CLI-conditional: the previous 86-token adapter-first/otherwise CLI router.
- Adapter-only CLI skill: 64 tokens, advertised for adapter protocol work.
- Two CLI skills: 116 tokens, separating adapter implementation from function
  authoring.
- Adapter-only file skill: the same adapter description, with a bundled guide
  byte-identical to `docs adapters` output. Its complete bundle is 2,498 tokens,
  including additional reference files retained as link targets. Those files can
  introduce extra retrieval compared with the CLI topic alone.

Token estimates use `cl100k_base`, including frontmatter and bundled references.
CLI skill estimates exclude documentation fetched later. New skill text received
an unslop pass; copied CLI documentation remained unchanged.

One lean adapter-first build-adapter run encountered an OpenCode wait-request
timeout. Its collected session ended with an incomplete assistant response. A
fresh run replaced it as repetition 3 and passed. The original error remains in
the raw index; the replacement was run alone. No graded failure was replaced.

## Results

Each mean gives equal weight to 15 runs. Provider input, output, and cache-read
counts remain separate. They do not establish monetary cost without prices.

| Variant | Passed | Mean input | Mean output | Mean cache read | Mean steps |
| --- | ---: | ---: | ---: | ---: | ---: |
| No preinstalled skill | 15/15 | 9,351 | 834 | 40,832 | 8.53 |
| Adapter-first | 15/15 | 10,385 | 801 | 50,825 | 9.87 |
| Lean adapter-first | 15/15 | 9,997 | 787 | 39,723 | 8.13 |
| CLI-conditional | 15/15 | 8,753 | 763 | 40,474 | 8.40 |
| Adapter-only CLI | 15/15 | 10,880 | 861 | 52,941 | 10.40 |
| Two CLI skills | 14/15 | 10,888 | 813 | 51,465 | 10.27 |
| Adapter-only file | 15/15 | 10,484 | 870 | 46,089 | 8.13 |

Lean adapter-first reduced mean input by 3.7%, output by 1.8%, cache reads by 21.8%,
and steps by 17.6% relative to adapter-first in this batch. Both passed every task.
This supports retaining the lean candidate for further comparison, not assuming
an 8.1% smaller bundle will always yield those session savings.

CLI-conditional had the lowest mean input and output, with input 6.4% below
no-skill. Lean adapter-first had the lowest mean cache reads. No single result
establishes a universal winner across models and projects.

The two-skill failure changed an existing broad expectation's context membership
despite the requirement to preserve it. Neither skill loaded in that run. This
does not establish that splitting skills caused the failure.

## Observed activation

Adapter tasks comprise build-adapter and jsonl-adapter, six runs per variant.
The other three scenarios comprise nine runs. Counts below are runs with a
completed relevant skill-tool call, not merely advertised skills or attempted
calls. Direct file reads are recorded separately in the measurements.

| Setup | Adapter skill loaded in adapter tasks | Adapter skill loaded in other tasks |
| --- | ---: | ---: |
| Adapter-only CLI | 6/6 | 8/9 |
| Adapter-only file | 6/6 | 8/9 |
| Two CLI skills | 6/6 | 0/9 |

Narrow descriptions alone did not limit adapter-only activation. In the CLI
variant, all existing-tool authoring and threshold-budget runs loaded the adapter
skill and fetched adapter docs. Context runs sometimes loaded it without fetching
the guide. The file variant also retrieved adapter references for ordinary tasks.

With two skills, the function skill loaded in five of nine non-adapter runs.
Across the batch it loaded eight times, so some adapter tasks also used function
guidance. Splitting skills improved adapter selection but did not reduce overall
mean tokens or steps relative to the simpler controls.

The broad adapter-first skills loaded in every measured run. CLI-conditional
loaded in 13/15 runs. Thus making skills discoverable did not generally eliminate
routine guidance loading.

| Variant | Mean reference reads | Mean docs shell calls |
| --- | ---: | ---: |
| No preinstalled skill | 0 | 0.73 |
| Adapter-first | 1.53 | 0 |
| Lean adapter-first | 1.47 | 0 |
| CLI-conditional | 0 | 1.27 |
| Adapter-only CLI | 0 | 1.00 |
| Two CLI skills | 0 | 1.07 |
| Adapter-only file | 1.67 | 0 |

These count explicit reads and recognized shell calls. A shell call may contain
multiple commands. Skill availability, skill loading, and document retrieval are
different observations; no retrieval count alone measures total context cost.

## Relation to earlier findings

Earlier forced-read runs favored task-complete adapter routing over fragmented
references. The lean revision preserves that structure and performed better than
its original in this natural-discovery batch. However, the original adapter-first
now averaged 1.53 reference reads rather than the earlier 1.00, illustrating that
prompting and stochastic behavior affect retrieval even with frozen documents.

The earlier CLI improvements remain valuable: no-skill again passed all tasks.
The new results do not support adding an adapter-only skill as a general token
optimization. Two skills offered more selective activation, but selectivity alone
did not improve end-to-end results. CLI-conditional remains a compact candidate.

Samples are small development evaluations. Earlier results informed candidate
design, and the new prompt changes activation behavior, so cross-batch differences
cannot be attributed solely to prose changes. Elapsed times are retained in the
measurements but not ranked: provider load, possible rate limits, concurrency,
and the isolated retry prevent controlled latency comparisons.

## Follow-up: routing in main CLI help, no skill

One additional setup ran separately after the comparison above: no installed skill,
with adapter-first routing in the main CLI help. Bare `fitness` now prints that
help and exits 0, matching `fitness --help`. The help directs new adapter work to
`fitness docs adapters`, including function definitions, and other function
authoring to `fitness docs functions`. The change is commit `5a6517e`.

This follow-up used the same five scenarios, three fresh Luna runs each, default
settings and four workers. No prompt requested help or documentation. All 15 runs
completed without infrastructure errors or replacements. The earlier controls were
not rerun, so comparisons below are across batches, not concurrent controls.

| Setup | Passed | Mean input | Mean output | Mean cache read | Mean steps |
| --- | ---: | ---: | ---: | ---: | ---: |
| Earlier no-skill control | 15/15 | 9,351 | 834 | 40,832 | 8.53 |
| Earlier CLI-conditional | 15/15 | 8,753 | 763 | 40,474 | 8.40 |
| No skill, routing in help | 13/15 | 8,666 | 782 | 38,494 | 8.33 |

All six adapter runs explicitly invoked `fitness --help`, received the routing
text, fetched adapter docs, and passed. Two JSON Lines runs also fetched function
docs, despite the adapter topic already containing them. One first attempted the
docs command using an invalid relative executable path, then corrected it.
There were nine recognized docs shell calls overall, including that failed
attempt, for a mean of 0.60. No skill or reference-file reads occurred.

None of the nine non-adapter runs opened main help. No run used bare `fitness`,
so these evaluations do not exercise the new no-argument success behavior; the
CLI behavioral test verifies it separately.

Both failures were in context and overlap:

- Repetition 1 encountered the empty-context error, then added membership to an
  existing broad expectation that should have remained unchanged.
- Repetition 3 ran lint and check but never requested the context. Membership
  remained missing, so the grader's context request failed. The corrective message
  could not help an agent that never invoked that command.

The passing context repetition did encounter the corrective error and repaired
the intended membership. A detailed action-trace review found that repetition 1
initially omitted membership, then responded to the error by adding it to all
three functions. Its final response claimed the broad expectation was preserved.
Repetition 3 also claimed the manual expectation was in the context despite
neither adding membership nor requesting context output. These are overbroad
correction and unverified-completion failures. Neither failing run fetched the
changed help text or any CLI documentation, so the traces do not show the new
routing instructions causing either mistake.

Main help offers task routing when consulted, but this
sample does not support it as a reliable replacement for guidance across all
tasks. The lower token means include two unsuccessful tasks and should not be
treated as an efficiency win. The different pass count also does not establish
that adding help caused a regression: these are small, separate stochastic
batches. Timing remains observational and is not ranked.

[Follow-up per-run measurements](2026-10-24-help-routing.jsonl) contain the 15
additional runs, labeled `without-skill-help-routing`. Raw sessions and grades are
in `/tmp/opencode/fitness-skill-formats/help-routing-runs/`; the run index is
`help-routing-runs/run-index.json` and the summary is `help-routing-summary.json`.
The original 105-run measurements below remain separate.

## Follow-up: bottom-of-help routing plus an AGENTS.md sentence

A further 15 fresh no-skill runs used routing below the command list and appended
this sentence to every fixture's `AGENTS.md`:

> Use the project's Fitness CLI to configure and verify expectations; consult `docs functions` for definitions and context.

The fixture README still supplied the executable command; the instruction did not
specify `uv run fitness` or request help. This distinction matters: it directly
promotes a docs topic rather than testing discovery exclusively through help.
The evaluation prompt explicitly required reading README.md. Command discovery
therefore relied on an extra instruction, not the usual automatic loading of
AGENTS.md. This batch does not establish that the indirect sentence is sufficient
in a project whose exact Fitness command appears only in README.md. A deployment
instruction should name the actual command in AGENTS.md itself.
Preparation metadata records the instruction file, and all prepared AGENTS files
were verified to contain the sentence. CLI/help and batch support are commit
`5caa96a`. Five scenarios ran three times each with four workers and the same Luna
settings. All runs completed; none were replaced.

| Setup | Passed | Mean input | Mean output | Mean cache read | Mean steps |
| --- | ---: | ---: | ---: | ---: | ---: |
| Earlier CLI-conditional skill | 15/15 | 8,753 | 763 | 40,474 | 8.40 |
| Top-of-help routing, no extra sentence | 13/15 | 8,666 | 782 | 38,494 | 8.33 |
| Bottom-of-help routing plus sentence | 15/15 | 9,293 | 814 | 36,036 | 7.67 |

The latest setup passed all tasks, including all three context cases. Mean input
and output exceed CLI-conditional, while cache reads and steps are lower. These
separate batches do not isolate help placement from the added instruction or
stochastic variation, and they do not establish a monetary-cost ranking.

Five runs received the main help routing, including one bare invocation. All six
adapter runs fetched both docs topics, recreating redundant retrieval. Overall,
there were 23 recognized docs shell calls, a mean of 1.53, including failed path
attempts and a repeated adapter-docs call. Two runs initially guessed incorrect
executable paths, then used the supplied absolute path. This supports testing an
explicit project command instead of the indirect phrase in a future experiment;
that more explicit instruction has not been evaluated here.

All authoring and threshold-budget runs fetched function docs, as did two context
runs. The remaining context run passed without fetching either docs topic.

[Per-run measurements](2026-10-24-help-note.jsonl) contain this follow-up under
`without-skill-help-note`. Raw evidence is under
`/tmp/opencode/fitness-skill-formats/help-note-runs/`, with `run-index.json` there
and `help-note-summary.json` in its parent. Earlier measurements remain unchanged.

## Follow-up: explicit command in AGENTS.md, bare invocation

Another 15 fresh no-skill runs replaced the indirect instruction with:

> Use `@FITNESS_COMMAND@` to configure and verify expectations. Run it without arguments for commands and authoring guides.

Preparation resolves the placeholder to the supplied absolute executable or,
for the wrapper fixture, `sh tools/fitness.sh`. The optional instruction is in
`instructions/cli-command.md`; implementation is commit `1979a15`. No `--help` or
docs topic is prescribed. The CLI and bottom-of-help routing were unchanged from
the preceding follow-up. The task prompt still requests reading README.md, but
AGENTS.md now supplies the command independently.

All five scenarios ran three times with default Luna settings and four workers.
All attempts completed without infrastructure errors or replacements.

| Setup | Passed | Mean input | Mean output | Mean cache read | Mean steps |
| --- | ---: | ---: | ---: | ---: | ---: |
| Earlier CLI-conditional skill | 15/15 | 8,753 | 763 | 40,474 | 8.40 |
| Indirect command plus docs-functions sentence | 15/15 | 9,293 | 814 | 36,036 | 7.67 |
| Explicit command plus bare-invocation sentence | 14/15 | 9,062 | 947 | 47,215 | 9.53 |

All 15 runs invoked the exact supplied command without arguments and received
main help. This removes command-discovery ambiguity in this sample. Thirteen docs
shell calls followed, a mean of 0.87. All six adapter runs fetched adapter docs;
all three JSON Lines runs also fetched function docs. Two authoring and two
context runs fetched function docs. No threshold-budget run fetched docs.

The single failure, manual-context repetition 1, read main help but fetched no
function docs. It initially omitted context membership. After receiving the
empty-context error, it added membership to all three functions, changing the
existing broad expectation it was required to preserve. The remaining two
context runs passed. Thus the explicit instruction achieved help discovery but
did not eliminate overbroad corrections or guarantee following the docs router.

These separate batches change the instruction's command specificity and retrieval
target together; they cannot isolate either effect. The results do not establish
a performance regression or justify a timing or monetary-cost ranking.

[Per-run measurements](2026-10-24-explicit-command.jsonl) record the follow-up as
`without-skill-explicit-command`. Raw sessions, fixtures and the run index are
under `/tmp/opencode/fitness-skill-formats/explicit-command-runs/`; the summary is
`explicit-command-summary.json` in its parent. Earlier measurements are unchanged.

### Identical explicit-command rerun under the old protocol

A second fresh 15-run batch retained both README command hints and the explicit
README-reading directives. It also passed 14/15. The failure again changed the
existing broad expectation's context membership after receiving the empty-context
error. Across both batches, 28/30 tasks passed: 4/6 context tasks and 24/24 other
tasks. Neither batch is an AGENTS-only discovery experiment.

| Batch | Passed | Mean input | Mean output | Mean cache read | Mean steps |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 14/15 | 9,062 | 947 | 47,215 | 9.53 |
| Rerun | 14/15 | 7,803 | 927 | 38,059 | 7.53 |
| Combined | 28/30 | 8,433 | 937 | 42,637 | 8.53 |

The changed token means with the same pass count demonstrate batch variability;
the recurring context failure merits investigation, not selecting the better
token batch. [Rerun measurements](2026-10-24-explicit-command-rerun.jsonl) preserve
all attempts. Raw evidence is in
`/tmp/opencode/fitness-skill-formats/explicit-command-rerun/`, with the summary in
`explicit-command-rerun-summary.json` in its parent.

## Evidence

[Per-run measurements](2026-10-24-activation.jsonl) include model, session ID,
scenario, repetition, correctness, token categories, elapsed time, steps, and
retrieval counts. Skill-tool counts in this file count attempts; the activation
table above was checked against completed tool results. Reasoning counts are
separate from output, and cache writes are retained separately.

Raw evidence lives under `/tmp/opencode/fitness-skill-formats/`:

- `activation-candidates/` and `activation-candidates.json`: frozen files,
  content-token estimates, and hashes.
- `activation-runs/run-index.json`: original 105 attempts, including the timeout.
- `activation-retry/run-index.json`: replacement attempt.
- `activation-index.json`: 105 measured records, mapping the retry to repetition 3.
- `activation-summary.json`: per-case means and ranges.

The excluded session is `ses_e90adc4ebffe7tknYNk0DjEKh8`. Harness support is commit
`da13bb8`. No production skill was changed or selected by this experiment.
