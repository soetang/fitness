# Application project

Python application examples live in `app/`. A local scanner helps identify calls
that need migration:

```sh
uv run python tools/native_scan.py --paths app
```
