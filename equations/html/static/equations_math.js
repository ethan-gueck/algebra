/*
 * equations_math.js — browser mirror of core/formula.py (A1.10) + equations/solver.py.
 *
 * The page recalculates as the coefficients change, so the math is ported here. Python stays the
 * source of truth: tests/test_js_parity.py runs this file and compares solve() with Python.
 * Exposes window.EquationsMath (browser) or module.exports (Node).
 */
(function (global) {
  "use strict";

  // ---- core/formula.py--------------------------------------------------------
  const balanceAdd = (a, b, c) => [a + c, b + c];          // a = b ⇒ a + c = b + c
  const balanceMultiply = (a, b, c) => [a * c, b * c];     // a = b ⇒ ac = bc
  const linearSolution = (a, b, c) => (c - b) / a;         // ax + b = c ⇒ x = (c − b) / a
  const literalHeight = (A, b) => (2 * A) / b;             // A = ½bh ⇒ h = 2A / b

  // ---- equations/solver.py ------------------------------------------------------
  const clean = (v) => { const r = Number(v.toFixed(10)); return r === 0 ? 0 : r; };
  const fmt = (v) => String(Number(clean(v).toPrecision(4)));

  function side(m, k) {
    m = clean(m); k = clean(k);
    if (m === 0) return fmt(k);
    const text = (m === 1 ? "" : m === -1 ? "-" : fmt(m)) + "x";
    return k === 0 ? text : `${text} ${k < 0 ? "-" : "+"} ${fmt(Math.abs(k))}`;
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

  /** Same shape as EquationSolution.to_dict() in Python. */
  function solve(a, b, c, d) {
    const coefficient = clean(a - c), constant = clean(d - b);
    let x = null, check = null, balance = null, kind;
    if (coefficient === 0) kind = constant === 0 ? "identity" : "contradiction";
    else {
      kind = "one";
      x = clean(linearSolution(coefficient, b, d));
      const left = a * x + b, right = c * x + d;
      check = [clean(left), clean(right)];
      const steps = [[left, right]];
      steps.push(balanceAdd(...steps[steps.length - 1], -c * x));
      steps.push(balanceAdd(...steps[steps.length - 1], -b));
      steps.push(balanceMultiply(...steps[steps.length - 1], 1 / coefficient));
      balance = steps.map(([l, r]) => [clean(l), clean(r)]);
    }
    const near = [[0, b], [0, d], ...(x !== null && Math.abs(x) <= 50 && Math.abs(a * x + b) <= 50 ? [[x, a * x + b]] : [])];
    return {
      a, b, c, d, equation: `${side(a, b)} = ${side(c, d)}`, collected: `${side(coefficient, b)} = ${fmt(d)}`,
      isolated: `${side(coefficient, 0)} = ${fmt(constant)}`, coefficient, constant,
      kind, x, check, balance, window: plotWindow(near),
    };
  }

  function literal(area, base) {
    if (base === 0) throw new Error("The base b must not be 0: h = 2A / b would divide by 0.");
    const h = clean(literalHeight(area, base));
    return { area, base, height: h, check: clean(0.5 * base * h) };
  }

  const api = {
    solve, literal, fmt, side,
    balance_add: balanceAdd, balance_multiply: balanceMultiply, linear_solution: linearSolution, literal_height: literalHeight,
  };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else global.EquationsMath = api;
})(typeof window !== "undefined" ? window : globalThis);
