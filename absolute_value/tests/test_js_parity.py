"""The browser module (html/static/absolute_value_math.js) must match solver.py exactly."""

import json

import pytest

from general.jsrun import AVAILABLE, assert_close, run_js
from absolute_value.api import TOPIC
from absolute_value.solver import RELATIONS, solve

MODULE = TOPIC.modules[0]
POINTS = [(3, 2, 4), (1, 4, -3), (0, 5, 2), (10, 0.05, 10.02), (-2, -3, 0), (1, -2, 4), (2, 0, 2), (-1.5, 2.25, 0.75)]
CASES = [(*p, rel) for p in POINTS for rel in RELATIONS]

pytestmark = pytest.mark.skipif(not AVAILABLE, reason="no JavaScript runtime (node or osascript)")


def test_solve_matches_python():
    calls = f"{json.dumps(CASES)}.map(function (t) {{ return window.{MODULE.global_name}.solve(t[0], t[1], t[2], t[3]); }})"
    for case, js in zip(CASES, run_js(list(MODULE.scripts), calls)):
        assert_close(json.loads(json.dumps(solve(*case).to_dict())), js, str(case))


def test_every_published_function_exists_in_js():
    assert set(MODULE.functions) <= set(run_js(list(MODULE.scripts), f"Object.keys(window.{MODULE.global_name})"))
