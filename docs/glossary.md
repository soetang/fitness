# Glossary

Fitness uses these terms:

- **Fitness function**: an expectation defined by the user. Prefer this term over
  calling our definitions "rules." Each function requires a short title.
- **Type**: one user-defined classification per function, such as architecture,
  security, maintainability, or problem. Each function has one type, and users choose the names.
- **Tool**: a named command definition referenced by functions. Integrations
  interpret native configuration and translate results into common findings.
- **Fitness adapter**: a program that translates a tool's diagnostics into Fitness
  findings. Use the full name when "adapter" could refer to another integration.
- **Probe**: gather findings by invoking a Fitness adapter. For example, probing
  documentation links reports broken links without deciding whether their count
  is acceptable. Prefer "probe" over "execution" for this step.
- **Function evaluation**: comparison of a function's attributed finding count
  with its limit. For example, two broken links exceed a limit of one, so the
  function fails even though the adapter ran successfully.
- **Tool rule / rule ID**: an identifier understood by a tool, such as
  `broken-link`. A fitness function can reference multiple IDs through `rules`.
- **Guidance**: optional plain-text advice that supplements tool messages,
  to explain the expectation or how to fix a violation. Each function supplies
  only its own guidance for its findings.
- **Context**: a registered, user-defined name grouping fitness functions for
  delivery to an agent. Inclusion is explicit and independent of type or checking.
- **Selection**: one fitness function's requested tool rules and configuration
  for an evaluation. Multiple matching rules within a selection count an offender once.
- **Finding**: an individual reported offender attributed to one fitness function.
  An offender matching several functions has a separate finding for each.
- **Violation count**: the number of findings attributed to a function. An offender
  counts once within each matching function, even when several selectors match.
- **Violation limit**: a fixed nonnegative integer in the definition, defaulting
  to zero. One shared limit covers all referenced rule IDs. A function passes
  when its count is at or below its limit. Users set and change limits themselves.
  Fitness does not derive limits from current findings or lower them automatically.
- **Not automated**: a valid function that omits `tool`. It is not evaluated or
  reported as passed.
- **Error**: invalid configuration or inability to evaluate, distinct from
  violations.
- **Lint**: offline validation of definition shape and references. Never invokes
  tools to validate native rule IDs or settings. Overlapping references are
  allowed and produce a warning.
- **Check**: run adapters for selected automated functions, assign findings to
  functions, and compare counts with limits. Functions without tools remain unevaluated.
- **Config**: adapter-specific settings supplied by one fitness function and
  interpreted by the integration. Settings apply to the function's whole selection.
  Native thresholds determine what is a finding; `limit` determines how many
  findings are acceptable.

A failed test may represent several offenders. Integrations report each offender
as a finding.

See [the technical reference](reference.md) for the YAML format and adapter contract.
