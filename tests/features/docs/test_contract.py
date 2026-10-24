import re
from contextlib import chdir
from pathlib import Path

import pytest
import yaml

from fitness.contracts import Document
from fitness.features.docs.contract import Topic, get_documentation


@pytest.mark.parametrize("topic", list(Topic))
def test_documentation_is_available_without_project_files(topic: Topic, tmp_path: Path):
    with chdir(tmp_path):
        documentation = get_documentation(topic)
    assert documentation.startswith("# ")


@pytest.mark.parametrize("topic", list(Topic))
def test_documentation_yaml_examples_validate(topic: Topic):
    examples = re.findall(r"```yaml\n(.*?)```", get_documentation(topic), re.DOTALL)
    assert examples
    for example in examples:
        assert Document.model_validate(yaml.safe_load(example)).description


def test_adapters_includes_setup_and_full_process_contract_once():
    documentation = get_documentation(Topic.ADAPTERS)
    assert documentation.count("# Adapter setup") == 1
    assert documentation.count("# Fitness/adapter input/output contract") == 1
    assert "## Input" in documentation
    assert "## Output" in documentation
    assert "## Attribution and guidance" in documentation
