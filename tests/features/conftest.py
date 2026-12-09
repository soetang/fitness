from pathlib import Path

import yaml
from pytest_bdd import given, parsers


@given(parsers.parse('the project declares the "{name}" context'))
def declare_context(tmp_path: Path, name: str):
    (tmp_path / f"context-{name}.yaml").write_text(
        yaml.safe_dump({"description": "Context declaration", "contexts": [name]})
    )


@given(parsers.parse('"{title}" is assigned to the "{context}" context'))
@given(parsers.parse('"{title}" is assigned to the "{context}" context with guidance "{guidance}"'))
@given(parsers.parse('another file assigns "{title}" to the "{context}" context'))
def assign_function(tmp_path: Path, title: str, context: str, guidance: str | None = None):
    function = {"title": title, "type": "maintainability", "include_in_context": context}
    if guidance is not None:
        function["guidance"] = guidance
    (tmp_path / f"function-{title}.yaml").write_text(
        yaml.safe_dump({"description": "Project guidance", "functions": [function]})
    )
