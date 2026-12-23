"""The browser module (html/static/induction_math.js) must match solver.py exactly."""

import json

import pytest

from general.jsrun import AVAILABLE, assert_close, run_js
from induction.api import TOPIC
from induction.solver import STATEMENTS, solve

MODULE = TOPIC.modules[0]
CASES = [(n, key) for key, s in STATEMENTS.items() for n in sorted({s["n0"], 2, 10, s["max_n"]})] + [(42, "euler")]

pytestmark = pytest.mark.skipif(not AVAILABLE, reason="no JavaScript runtime (node or osascript)")


def test_solve_matches_python():
    calls = f"{json.dumps(CASES)}.map(function (t) {{ return window.{MODULE.global_name}.solve(t[0], t[1]); }})"
    for case, js in zip(CASES, run_js(list(MODULE.scripts), calls)):
        assert_close(json.loads(json.dumps(solve(*case).to_dict())), js, str(case))


def test_every_published_function_exists_in_js():
    assert set(MODULE.functions) <= set(run_js(list(MODULE.scripts), f"Object.keys(window.{MODULE.global_name})"))
