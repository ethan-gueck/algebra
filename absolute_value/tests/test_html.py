import json
import re

from absolute_value.html import build_absolute_value_html
from absolute_value.style import ROLES


def _config(document: str) -> dict:
    return json.loads(re.search(r'<script id="pp-config" type="application/json">(.*?)</script>', document, re.S).group(1))


def test_page_inlines_its_scripts_and_has_the_code_popup():
    document = build_absolute_value_html(output_path=None)
    assert "{{" not in document and "window.AbsoluteValueMath" in document and "<script src=" not in document
    dialog = document.split('<dialog class="code-modal"')[1]
    for name in ("absolute-value", "abs-equation", "abs-less-than", "abs-greater-than", "triangle-inequality"):
        assert f'id="pp-code-0-{name}"' in dialog
    assert "mathematics behind every neuron" not in dialog and "_clean" not in dialog  # only the functions


def test_config_carries_solution_and_roles():
    config = _config(build_absolute_value_html({"a": 0, "r": 5, "x0": 2}, relation="gt", output_path=None))
    assert config["initial"]["relation"] == "gt" and config["solution"]["case"] == "rays"
    assert set(ROLES.values()) <= set(config["theme"]["stage"])
