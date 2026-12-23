import json
import re

from equations.html import build_equations_html
from equations.style import ROLES


def _config(document: str) -> dict:
    return json.loads(re.search(r'<script id="pp-config" type="application/json">(.*?)</script>', document, re.S).group(1))


def test_page_inlines_its_scripts_and_has_the_code_popup():
    document = build_equations_html(output_path=None)
    assert "{{" not in document and "window.EquationsMath" in document and "<script src=" not in document
    dialog = document.split('<dialog class="code-modal"')[1]
    for name in ("balance-add", "balance-multiply", "linear-solution", "literal-height"):
        assert f'id="pp-code-0-{name}"' in dialog
    assert "mathematics behind every neuron" not in dialog and "_clean" not in dialog  # only the functions


def test_config_carries_solution_literal_and_roles():
    config = _config(build_equations_html({"a": 1, "b": 0, "c": 1, "d": 5, "area": 10, "base": 5}, output_path=None))
    assert config["solution"]["kind"] == "contradiction" and config["literal"]["height"] == 4
    assert set(ROLES.values()) <= set(config["theme"]["stage"])
