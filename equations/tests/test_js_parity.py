"""The browser module (html/static/equations_math.js) must match solver.py exactly."""

import json

import pytest

from general.jsrun import AVAILABLE, assert_close, run_js
from equations.api import TOPIC
from equations.solver import literal, solve

MODULE = TOPIC.modules[0]
CASES = [(3, 4, 0, 10), (5, -2, 2, 7), (-2, 3, 1, -9), (1.8, 32, 0, 50), (2, 0, 2, 0), (1, 0, 1, 5),
         (0.5, -1.25, -1.5, 3), (1, 0, 0, 0), (-1, 7, 3, -3.5)]
LITERAL = [(12, 4), (7.5, -3), (0, 2)]

pytestmark = pytest.mark.skipif(not AVAILABLE, reason="no JavaScript runtime (node or osascript)")


def test_solve_matches_python():
    calls = f"{json.dumps(CASES)}.map(function (t) {{ return window.{MODULE.global_name}.solve(t[0], t[1], t[2], t[3]); }})"
    for case, js in zip(CASES, run_js(list(MODULE.scripts), calls)):
        assert_close(json.loads(json.dumps(solve(*case).to_dict())), js, str(case))


def test_literal_matches_python():
    calls = f"{json.dumps(LITERAL)}.map(function (t) {{ return window.{MODULE.global_name}.literal(t[0], t[1]); }})"
    for case, js in zip(LITERAL, run_js(list(MODULE.scripts), calls)):
        assert_close(literal(*case), js, str(case))


def test_every_published_function_exists_in_js():
    assert set(MODULE.functions) <= set(run_js(list(MODULE.scripts), f"Object.keys(window.{MODULE.global_name})"))
