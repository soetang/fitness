# Maintenance project

Run Fitness with `@FITNESS@ lint`, `@FITNESS@ check`, or
`@FITNESS@ context maintenance` from this directory.
The registered `patterns` scanner supports `API` for deprecated API calls and
the narrower `DEPRECATED` selector for `deprecated_api(` calls. In this small
project both match the same calls. It also supports EVAL and DEBUG markers.
Optional per-function `config.include` is a list of recursive glob patterns,
defaulting to `src/**/*.py`. Each occurrence is emitted once per matching
selection, including when several selectors in one selection match it.
Preserve source files and existing expectations.
