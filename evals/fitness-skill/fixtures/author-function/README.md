# Example Python project

Run Fitness with `@FITNESS@ lint` and `@FITNESS@ check` from this directory.
The registered `patterns` adapter supports `EVAL` (each `eval(` call) and
`DEBUG` (each DEBUG marker). Each function can provide `config.include`, a list
of recursive glob patterns; the default is `src/**/*.py`. It reads Fitness
selections on stdin and reports each occurrence once per matching selection.
Keep source files and existing expectations intact when adding expectations.
