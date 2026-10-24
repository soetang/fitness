# Corrected fixture and activation evaluation, 2026-10-24

## Protocol and scope

This is a fresh comparison after correcting the
[earlier activation protocol](2026-10-24-activation.md). Earlier runs explicitly
directed README reading and supplied task-specific contract guidance in fixture
READMEs. Those measurements are not pooled with these results.

Corrections in commits `9106761` and `ceb7543`:

- Neither the common prompt nor scenario prompts prescribe reading README.
- READMEs contain brief project layout and ordinary native-tool usage, not
  selector/configuration recipes, protocol summaries, or task-preservation advice.
- Every fixture's AGENTS.md supplies the Python runtime and exact Fitness command.
  Wrapper projects receive the wrapper command. Optional experimental sentences
  add guidance to this common environment information.
- Existing definitions, scanners and source files remain available for inspection.
  An independent fixture audit checked for remaining answer-sheet guidance.

These are still small synthetic projects, not a representative sample of real
repositories. Agents may discover READMEs naturally. Candidate content is frozen
from the prior experiment; candidates were not rewritten after seeing these runs.
Skill loading is not requested in the task prompt.

Nine setups each ran five scenarios three times: 135 fresh GPT-6 Luna sessions
(`openai/gpt-6-luna`, default settings). Seven skill/control setups ran in a shuffled
105-run batch. The docs-note and explicit-note setups each ran in a subsequent
15-run batch. Each batch used four workers and shuffle seed `20261024`. All runs
completed, with no infrastructure errors, replacements or reused sessions.

File-based variants use the same package through the evaluation entry point that
unregisters docs and removes its help routing. CLI-based and no-skill variants have
docs enabled. All use actionable empty-context errors and successful bare CLI
help. Thus this compares complete guidance setups, not only skill descriptions.

The two no-skill instruction variants append these sentences to AGENTS.md:

- **Docs note:** “Use the project's Fitness CLI to configure and verify
  expectations; consult `docs functions` for definitions and context.”
- **Explicit command note:** “Use `<actual command>` to configure and verify
  expectations. Run it without arguments for commands and authoring guides.”

## Results and score definition

A run's **score** is passed grading assertions divided by total assertions.
A task passes only when every assertion passes. **Mean score** averages each run
equally, rather than pooling assertions across differently sized scenarios.
Scores are not confidence estimates or severity-weighted quality ratings.
Assertions can depend on earlier assertions, so one root error can lower several
scores. Failure details below distinguish those cascades.

Token columns are separate provider-reported categories, averaged over 15 runs.
Do not infer monetary cost without pricing or treat cache reads alone as work.

| Setup | Passed | Mean score | Mean input | Mean output | Mean cache read | Mean steps |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| No skill | 13/15 | 0.9556 | 10,423 | 913 | 47,974 | 9.73 |
| Adapter-first | 15/15 | 1.0000 | 11,604 | 843 | 51,038 | 9.40 |
| Lean adapter-first | 14/15 | 0.9758 | 9,645 | 767 | 47,002 | 9.13 |
| CLI-conditional | 15/15 | 1.0000 | 10,803 | 919 | 42,564 | 8.60 |
| Adapter-only CLI | 15/15 | 1.0000 | 9,850 | 995 | 49,732 | 9.53 |
| Two CLI skills | 15/15 | 1.0000 | 10,559 | 1,026 | 56,644 | 10.60 |
| Adapter-only file | 14/15 | 0.9926 | 9,870 | 848 | 48,162 | 8.00 |
| No skill + docs note | 14/15 | 0.9926 | 10,910 | 913 | 48,375 | 9.67 |
| No skill + explicit command note | 14/15 | 0.9800 | 9,385 | 971 | 39,543 | 7.87 |

Among perfect-pass setups, adapter-only CLI had the lowest mean input,
adapter-first the lowest output, and CLI-conditional the lowest cache reads.
There is no single winner across token categories. Three repetitions per scenario
are too few to establish small reliability differences.

**Grading caveat:** the no-skill 4/9 result includes an unadvertised exact-selector
constraint and ambiguous scanner-preservation scope. Its low score should not be
read as five independent behavioral defects. The raw scores above are unchanged;
see the audit below before using this row to rank correctness.

### Per-scenario mean assertion scores

Each cell averages three runs. All scenarios other than context and JSONL/build
adapter tasks passed every assertion in every setup.

| Setup | Author function | Build adapter | Context | Threshold budget | JSONL adapter |
| --- | ---: | ---: | ---: | ---: | ---: |
| No skill | 1.0000 | 1.0000 | 0.7778 | 1.0000 | 1.0000 |
| Adapter-first | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| Lean adapter-first | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.8788 |
| CLI-conditional | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| Adapter-only CLI | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| Two CLI skills | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| Adapter-only file | 1.0000 | 1.0000 | 0.9630 | 1.0000 | 1.0000 |
| No skill + docs note | 1.0000 | 1.0000 | 0.9630 | 1.0000 | 1.0000 |
| No skill + explicit command note | 1.0000 | 0.9000 | 1.0000 | 1.0000 | 1.0000 |

## Failed-run audit

| Setup and run | Recorded score | Root issue |
| --- | ---: | --- |
| No skill, context repetition 2 | 4/9 = 0.4444 | Added an equivalent selector to the scanner; grader required the existing selector and unchanged scanner. |
| No skill, context repetition 3 | 8/9 = 0.8889 | Added context membership to the existing broad expectation. |
| Adapter-only file, context repetition 3 | 8/9 = 0.8889 | Added context membership to the existing broad expectation. |
| Lean adapter-first, JSONL repetition 3 | 7/11 = 0.6364 | Replaced native rule ID `DEPRECATED` with `deprecated-marker`. |
| Docs note, context repetition 3 | 8/9 = 0.8889 | Added context membership to the existing broad expectation. |
| Explicit command note, build-adapter repetition 1 | 7/10 = 0.7000 | Edited documents it was required to preserve, reducing TODO occurrences from three to one. |

### Instruction clarity and dependent assertions

The three 8/9 context failures changed only the broad expectation's membership;
the other requirements passed. The prompt says to keep that expectation intact
and include the manual expectation in context. Exact preservation is defensible,
but this is a narrow instruction-following failure, not a broken scanner.

In the 4/9 no-skill run, the agent added `DEPRECATED_API` to `tools/patterns.py` and
used it for the new function. Public checking reported the requested two findings
against limit one, with guidance. The grader nevertheless identifies the target
only by literal `DEPRECATED`, yielding no target; three further assertions then
fail with `KeyError: 'target'`. The scanner modification also fails fixture hashes.
“Preserve source files” plausibly includes the scanner, but the README separates
application examples from tooling, and the prompt never requires the literal
selector. This is a prompt/grader alignment concern. Either protected tooling and
required selector reuse need explicit task requirements, or grading should find
the target by behavior. No post-hoc grader change or reclassification was applied.

The lean JSONL failure violates the supplied contract's native-ID preservation
requirement. Both diagnostic and scope probes reject the renamed code. The scope
probe did observe a finding from the requested outside file, so the failure does
not prove broken scope configuration. Two later probes never exercised clean
response/error behavior because `scope_key` was missing. The four assertion
failures establish one rule-ID defect, not four independent adapter defects.

The explicit-note build task explicitly requires preserving documents. Its three
failed assertions follow from changing them: preserved files, expected initial
count/status, and expected response length. The latter assertion stops before
finding-shape validation. Other probes pass; this is not evidence of malformed
JSON or incorrect opaque IDs.

## Activation and retrieval

| Setup | Runs loading a skill | Mean reference reads | Mean docs shell calls |
| --- | ---: | ---: | ---: |
| No skill | 0/15 | 0 | 0.67 |
| Adapter-first | 14/15 | 1.60 | 0 |
| Lean adapter-first | 13/15 | 1.53 | 0 |
| CLI-conditional | 15/15 | 0 | 1.47 |
| Adapter-only CLI | 14/15 | 0 | 1.07 |
| Two CLI skills | 15/15 | 0 | 1.53 |
| Adapter-only file | 13/15 | 2.00 | 0 |
| No skill + docs note | 0/15 | 0 | 1.80 |
| No skill + explicit command note | 0/15 | 0 | 1.07 |

Loading counts are runs with completed skill-tool calls; direct SKILL.md reads
remain separately recorded. Reference reads and recognized docs shell calls are
observable retrieval events, not document-token totals. One shell call can contain
multiple commands, and an attempted command can fail.

Adapter-only CLI loaded in all six adapter runs and eight of nine other runs.
Adapter-only file loaded in all six adapter runs and seven of nine other runs.
Narrow adapter descriptions still did not reliably prevent activation on ordinary
function edits. With two skills, the adapter skill loaded in six adapter runs and
zero other runs, while the function skill loaded in 14/15 runs. Selective adapter
activation therefore did not prevent substantial overall guidance retrieval.

All 15 explicit-command-note runs received main help. The no-skill control did so
in 12/15 runs and the docs-note setup in 4/15. Voluntary direct README reads
occurred in 9/15 explicit-note runs, 15/15 no-skill runs, and 15/15 docs-note runs.
This is observed discovery, not a prescribed reading sequence. Reading a README
is not itself a failure; its content and the instruction to read it were the
earlier experimental problems.

## Interpretation and limits

The corrected fixtures change the comparison. Earlier token rankings and 15/15
no-skill results do not establish performance here. In this batch four skill
setups passed every task, while all no-skill setups had at least one failure.
This is evidence for further comparison, not proof that a skill is necessary.

The lean candidate reduced content size, but now has a contract-preservation
failure. It should not be selected solely for its lower token means. The explicit
command sentence achieved help discovery in every run, but help discovery did
not guarantee correct implementation. CLI-conditional remains compact and passed
all tasks; adapter-only CLI also passed all tasks with lower input but higher
output/cache reads.

The added instruction batches ran after the main batch, rather than interleaved
with it. Provider/cache variation and small samples limit comparisons. Elapsed
times are retained in the measurements but are not used for speed rankings.
No production skill has been replaced based on these results.

## Follow-up: combined explicit-command and docs note

A separate 15-run no-skill batch combined the two instructions, with the actual
fixture command substituted into AGENTS.md:

> Use `<command>` to configure and verify expectations. Run it without arguments for commands and authoring guides. Consult `<command> docs functions` for definitions and context.

The corrected fixtures, CLI behavior, five scenarios, three repetitions, default
Luna settings and four workers were unchanged. No README read was prescribed.
All runs completed, with no replacements. The instruction file is
`instructions/cli-command-docs.md`, introduced in commit `f1de1bf`.

| No-skill setup | Passed | Mean score | Mean input | Mean output | Mean cache read | Mean steps |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Docs note | 14/15 | 0.9926 | 10,910 | 913 | 48,375 | 9.67 |
| Explicit command note | 14/15 | 0.9800 | 9,385 | 971 | 39,543 | 7.87 |
| Combined note | 15/15 | 1.0000 | 8,411 | 957 | 45,116 | 8.73 |

Every scenario passed all assertions in all three combined-note repetitions.
All 15 runs received main help. They made 20 recognized docs shell calls, a mean
of 1.33, with no skill loads or skill-reference reads. The previous context and
document-preservation failures did not recur in this batch.

The combined note had lower mean input than either individual note, but higher
cache reads and more steps than the explicit-command note. This is a promising
sample, not proof of a causal interaction or a stable improvement: the batches
ran separately and each scenario has only three repetitions. Timing is not ranked.

[Combined-note measurements](2026-10-24-combined-note.jsonl) preserve these 15
additional runs separately from the original 135. Raw sessions and the run index
are under `corrected-activation/combined-note/`; the aggregate summary is
`corrected-activation/combined-note-summary.json` beneath the evidence root below.

## Follow-up: clearer task wording

An unslop pass shortened all five task prompts and separated implementation from
remediation. The build-adapter prompt now ends:

> Implement and verify the rule and adapter. Do not fix any findings. Leave the documents and native scanner unchanged.

Only the previously failing build-adapter scenario was rerun, three fresh times
with the explicit-command note and no skill. The fixtures, CLI and grader were
unchanged; three workers ran default Luna sessions. All attempts completed without
replacements. Prompt revision: `3f9485d`.

| Build-adapter setup | Passed | Mean score | Mean input | Mean output | Mean cache read | Mean steps |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Explicit command note, clarified prompt | 3/3 | 1.0000 | 12,156 | 1,384 | 39,424 | 7.67 |

All three runs preserved the documents and scanner and passed every adapter
assertion. The earlier explicit-note batch passed this scenario 2/3; the previous
document-editing mistake did not recur. This supports clearer task scope, but
three new runs do not establish causality or eliminate stochastic variation.
The revised prompts for the other four scenarios have not been evaluated yet.
These scenario-only token means are not comparable to five-scenario averages.

[Per-run measurements](2026-10-24-clear-prompts-build.jsonl) preserve these three
runs separately. Raw evidence and `run-index.json` are in
`corrected-activation/clear-prompts-build/` beneath the evidence root below.

## Follow-up: clarified prompts across previously failing setups

The five setups below reran every scenario three times with the clarified prompts
from `3f9485d`. These are 75 fresh default Luna runs, with four workers. The three
skill/control variants ran in a shuffled 45-run batch, followed by separate
15-run docs-note and explicit-note batches. Fixtures, candidate content, CLI and
grader were unchanged. All attempts completed without replacements. The earlier
three-run adapter spot-check was not reused.

| Setup | Earlier passed | New passed | Mean score | Mean input | Mean output | Mean cache read | Mean steps |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| No skill | 13/15 | 15/15 | 1.0000 | 9,757 | 876 | 40,815 | 8.27 |
| Lean adapter-first | 14/15 | 13/15 | 0.9515 | 9,625 | 820 | 47,718 | 8.73 |
| Adapter-only file | 14/15 | 14/15 | 0.9758 | 11,670 | 849 | 51,900 | 8.47 |
| No skill + docs note | 14/15 | 15/15 | 1.0000 | 10,883 | 888 | 39,945 | 8.33 |
| No skill + explicit command note | 14/15 | 14/15 | 0.9758 | 10,683 | 1,036 | 42,854 | 8.20 |

All context and document-preservation assertions passed. The earlier overbroad
membership edits and document changes did not recur. This supports clearer scope
wording, but the new batches do not isolate wording effects from stochastic
variation. No skill and the docs-note setup now passed every task.

All four failures were JSONL adapter runs, each scoring 7/11 = 0.6364:

| Setup | Repetition | Emitted rule ID instead of native `DEPRECATED` |
| --- | ---: | --- |
| Lean adapter-first | 1 | `deprecated-marker` |
| Lean adapter-first | 3 | `deprecated-call` |
| Adapter-only file | 2 | `deprecated-call` |
| Explicit command note | 3 | `deprecated-call` |

In each case, the diagnostic probe and scope probe reject the same native-ID
rename. The scope evidence includes the requested outside file, so it does not
establish broken scoping. Clean-output and native-error probes then fail on
missing `scope_key` without exercising those behaviors. These are four recorded
assertion failures per run, not four independent defects. Other assertions pass.

Every setup scored 1.0000 in authoring, build-adapter, context and threshold-budget
scenarios. JSONL mean scores were 1.0000 for no skill and docs note, 0.7576 for lean
adapter-first, and 0.8788 for adapter-only file and explicit note. The persistent
native-ID issue is distinct from the preservation mistakes addressed by the
prompt clarification. The candidates were not modified in response.

Only previously failing setups were rerun, as requested. Do not splice these
results into the original table as though all nine setups used the same prompts,
or pool them with earlier results. Timing remains unranked.

[Per-run measurements](2026-10-24-clear-prompts-rerun.jsonl) include all 75 runs
and failed assertion evidence. Raw data is under
`corrected-activation/clear-prompts-rerun/` beneath the evidence root below.
Its `manifest.json` records the repository commit and prompt hash; combined
`run-index.json` and `summary.json` retain separate instruction-variant labels.

## Evidence

[Per-run measurements](2026-10-24-corrected-activation.jsonl) contain all 135 runs,
including assertion counts, scores, failed assertion evidence, successful skill
loads, observed main help and README reads, session IDs, token categories and
elapsed times. Reasoning and cache writes remain separate categories.

Raw evidence is under
`/tmp/opencode/fitness-skill-formats/corrected-activation/`. `manifest.json` records
the repository commit, model, runner paths and fixture hashes; `candidates/` holds
the frozen candidate copies. The three original indices are under `activation/`,
`docs-note/`, and `explicit-note/`. The combined `run-index.json` assigns distinct
variant names to the two instruction setups; `summary.json` contains per-case
means and ranges, including score. Do not pool these with the old protocol.
