import json
import re

from induction.html import build_induction_html
from induction.style import ROLES


def _config(document: str) -> dict:
    return json.loads(re.search(r'<script id="pp-config" type="application/json">(.*?)</script>', document, re.S).group(1))


def test_page_inlines_its_scripts_and_has_the_code_popup():
    document = build_induction_html(output_path=None)
    assert "{{" not in document and "window.InductionMath" in document and "<script src=" not in document
    dialog = document.split('<dialog class="code-modal"')[1]
    for name in ("base-case", "inductive-step", "strong-inductive-step", "induction", "sum-of-first-n"):
        assert f'id="pp-code-0-{name}"' in dialog
    assert "mathematics behind every neuron" not in dialog and "_is_prime" not in dialog  # only the functions


def test_config_carries_solution_and_roles():
    config = _config(build_induction_html({"n": 42}, statement="euler", output_path=None))
    assert config["initial"]["statement"] == "euler" and config["solution"]["broken_at"] == 40
    assert set(ROLES.values()) <= set(config["theme"]["stage"])
