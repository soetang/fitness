from pathlib import Path

import yaml
from pytest_bdd import given, parsers


@given(parsers.parse('the project declares the "{name}" context'))
@given(parsers.parse('the "{name}" context has no assigned rules'))
def declare_context(tmp_path: Path, name: str):
    (tmp_path / f"context-{name}.yaml").write_text(
        yaml.safe_dump({"description": "Context declaration", "contexts": [name]})
    )


@given(parsers.parse('The "{title}" rule is assigned to the "{context}" context'))
def assign_rule_to_context(tmp_path: Path, title: str, context: str):
    declare_context(tmp_path, context)
    assign_function(tmp_path, title, context)


@given(parsers.parse('another file assigns the "{title}" rule to the "{context}" context'))
def assign_function(tmp_path: Path, title: str, context: str):
    function = {"title": title, "type": "maintainability", "include_in_context": context}
    (tmp_path / f"function-{title}.yaml").write_text(
        yaml.safe_dump({"description": "Project guidance", "functions": [function]})
    )


@given(parsers.parse('The "{title}" rule has the guidance "{guidance}"'))
def set_guidance(tmp_path: Path, title: str, guidance: str):
    path = tmp_path / f"function-{title}.yaml"
    document = yaml.safe_load(path.read_text())
    document["functions"][0]["guidance"] = guidance
    path.write_text(yaml.safe_dump(document))
