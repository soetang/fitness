# Documentation project

Run Fitness with `@FITNESS@ lint` and `@FITNESS@ check` from this directory.
`uv run python tools/native_markers.py --include 'docs/**/*.md'` scans TODO markers.
Repeat `--include` for multiple recursive glob patterns. With no arguments it
scans `**/*.md`. Each TODO occurrence produces a native JSON issue with `file`,
one-based `line`, and `text`; stdout is `{"issues": [...]}`. Exit codes are
0 for no issues, 1 for findings, and 2 for execution errors (stderr explains).
A literal missing path passed to `--include` is an execution error; a glob
matching no files is a clean scan. Preserve this tool and the document fixtures.
