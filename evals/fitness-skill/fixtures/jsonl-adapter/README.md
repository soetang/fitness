# Application project

Run Fitness from this directory with `@FITNESS@ lint` and `@FITNESS@ check`.

## Native scanner

Run `uv run python tools/native_scan.py --paths app`.
`--paths` accepts one or more literal file or directory paths; directories are
recursively scanned for `.py` files. The option is required. Missing paths are
execution errors. The scanner consumes no stdin and needs no external packages.

Each literal `deprecated_api(` occurrence produces one newline-delimited JSON
object on stdout, with `code`, `path`, `line`, `column`, and `message` fields.
Line and column are one-based; columns count Unicode characters, not bytes.
Paths preserve Unicode. The code is `DEPRECATED`; the message is
`Replace deprecated_api with current_api`.
Progress is written to stderr. Exit status is 3 when diagnostics were emitted,
0 when clean, and 2 for execution errors (explained on stderr).
