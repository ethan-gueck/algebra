/*
 * absolute_value_math.js — browser mirror of core/formula.py (A1.11) + absolute_value/solver.py.
 *
 * The page recalculates as a, r and x₀ move, so the math is ported here. Python stays the
 * source of truth: tests/test_js_parity.py runs this file and compares solve() with Python.
 * Exposes window.AbsoluteValueMath (browser) or module.exports (Node).
 */
(function (global) {
  "use strict";

  // ---- core/formula.py--------------------------------------------------------
  const absoluteValue = (x) => (x >= 0 ? x : -x);                     // |x|
  const absEquation = (a, r) => [a - r, a + r];                       // |x − a| = r ⇔ x = a ± r
  const absLessThan = (x, a, r) => a - r < x && x < a + r;            // |x − a| < r
  const absGreaterThan = (x, a, r) => x < a - r || x > a + r;         // |x − a| > r
  const triangleInequality = (a, b) => absoluteValue(a + b) <= absoluteValue(a) + absoluteValue(b);  // |a + b| ≤ |a| + |b|

  // ---- absolute_value/solver.py ---------------------------------------------------
  const RELATIONS = { eq: "=", lt: "<", le: "≤", gt: ">", ge: "≥" };
  const clean = (v) => { const r = Number(v.toFixed(10)); return r === 0 ? 0 : r; };
  const fmt = (v) => String(Number(clean(v).toPrecision(4)));
  const isclose = (a, b, absTol = 0) => Math.abs(a - b) <= Math.max(1e-9 * Math.max(Math.abs(a), Math.abs(b)), absTol);

  function inside(a) {
    a = clean(a);
    return a === 0 ? "|x|" : `|x ${a > 0 ? "-" : "+"} ${fmt(Math.abs(a))}|`;
  }

  function solutionSet(a, r, relation) {
    const [lo, hi] = absEquation(a, r).map(clean);
    const everything = ["all", [[null, null, false, false]], "(−∞, ∞)", "every real x"];
    const nothing = ["empty", [], "∅", "no solution"];
    if (r < 0) return ["eq", "lt", "le"].includes(relation) ? nothing : everything;
    if (r === 0) {
      if (relation === "eq" || relation === "le") return ["point", [[lo, lo, true, true]], `{${fmt(lo)}}`, `x = ${fmt(lo)}`];
      if (relation === "lt") return nothing;
      if (relation === "gt") return ["rays", [[null, lo, false, false], [lo, null, false, false]], `(−∞, ${fmt(lo)}) ∪ (${fmt(lo)}, ∞)`, `x ≠ ${fmt(lo)}`];
      return everything;
    }
    if (relation === "eq") return ["points", [[lo, lo, true, true], [hi, hi, true, true]], `{${fmt(lo)}, ${fmt(hi)}}`, `x = ${fmt(lo)} or x = ${fmt(hi)}`];
    if (relation === "lt" || relation === "le") {
      const closed = relation === "le";
      const brackets = closed ? "[]" : "()";
      const sign = closed ? "≤" : "<";
      return ["between", [[lo, hi, closed, closed]], `${brackets[0]}${fmt(lo)}, ${fmt(hi)}${brackets[1]}`, `${fmt(lo)} ${sign} x ${sign} ${fmt(hi)}`];
    }
    const closed = relation === "ge";
    const ends = closed ? ["]", "["] : [")", "("];
    const [less, more] = closed ? ["≤", "≥"] : ["<", ">"];
    return ["rays", [[null, lo, false, closed], [hi, null, closed, false]],
      `(−∞, ${fmt(lo)}${ends[0]} ∪ ${ends[1]}${fmt(hi)}, ∞)`, `x ${less} ${fmt(lo)} or x ${more} ${fmt(hi)}`];
  }

  function satisfies(x0, a, r, relation) {
    const onEdge = isclose(absoluteValue(x0 - a), r, 1e-9);
    if (relation === "eq") return onEdge;
    if (relation === "lt" || relation === "le") return absLessThan(x0, a, r) || (relation === "le" && onEdge);
    return absGreaterThan(x0, a, r) || (relation === "ge" && onEdge);
  }

  function niceStep(span, targetTicks = 8) {
    if (span <= 0) return 1;
    const raw = span / targetTicks;
    const magnitude = Math.pow(10, Math.floor(Math.log10(raw)));
    for (const k of [1, 2, 5, 10]) if (raw <= k * magnitude) return k * magnitude;
    return 10 * magnitude;
  }
  const snapOutward = (lo, hi, step) => [Math.floor(lo / step) * step, Math.ceil(hi / step) * step];

  function plotWindow(points) {
    const xs = [...points.map((p) => p[0]), 0], ys = [...points.map((p) => p[1]), 0];
    const loX = Math.min(...xs), hiX = Math.max(...xs), loY = Math.min(...ys), hiY = Math.max(...ys);
    const span = Math.max(hiX - loX, hiY - loY, 4) * 1.3;
    const cx = (loX + hiX) / 2, cy = (loY + hiY) / 2;
    const step = niceStep(span);
    const [xMin, xMax] = snapOutward(cx - span / 2, cx + span / 2, step);
    const [yMin, yMax] = snapOutward(cy - span / 2, cy + span / 2, step);
    return { x_min: xMin, x_max: xMax, y_min: yMin, y_max: yMax, x_step: step, y_step: step };
  }

  /** Same shape as AbsoluteSolution.to_dict() in Python. */
  function solve(a, r, x0, relation = "le") {
    if (!(relation in RELATIONS)) throw new Error(`Unknown relation '${relation}': use one of ${Object.keys(RELATIONS).join(", ")}.`);
    const [kase, intervals, intervalText, setText] = solutionSet(a, r, relation);
    const [lo, hi] = absEquation(a, r).map(clean);
    const distance = clean(absoluteValue(x0 - a));
    const triangle = [distance, clean(absoluteValue(x0) + absoluteValue(-a))];
    const near = [[a, 0], [x0, distance], ...(r >= 0 ? [[lo, r], [hi, r]] : [[a, r]])];
    return {
      a, r, x0, relation, statement: `${inside(a)} ${RELATIONS[relation]} ${fmt(r)}`,
      endpoints: [lo, hi], case: kase, intervals, interval_text: intervalText, set_text: setText,
      distance, satisfied: satisfies(x0, a, r, relation), triangle,
      triangle_holds: triangleInequality(x0, -a), window: plotWindow(near),
    };
  }

  const api = {
    solve, fmt, inside, RELATIONS,
    absolute_value: absoluteValue, abs_equation: absEquation, abs_less_than: absLessThan,
    abs_greater_than: absGreaterThan, triangle_inequality: triangleInequality,
  };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else global.AbsoluteValueMath = api;
})(typeof window !== "undefined" ? window : globalThis);
