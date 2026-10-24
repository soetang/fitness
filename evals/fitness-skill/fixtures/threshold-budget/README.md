# Payload project

The project CLI is `sh tools/fitness.sh`; definitions live in `checks/`.
The registered `sizes` adapter accepts per-function `roots` (a list of file or
directory paths, recursively scanned) and `max_bytes` (an integer byte threshold).
Rule `oversized` reports each file whose exact byte length exceeds `max_bytes`.
Rule `empty` reports each zero-byte file and does not use the threshold.
Both accept `roots`; defaults are `["payloads"]` and `max_bytes: 64`.
The adapter reads JSON selections on stdin and emits a JSON array with each
finding attributed to its selection id. Missing roots and invalid settings fail.
