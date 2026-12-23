/*
 * induction_math.js — browser mirror of core/formula.py (A2.22) + induction/solver.py.
 *
 * The page recalculates as the statement and n change, so the math is ported here. Python stays
 * the source of truth: tests/test_js_parity.py runs this file and compares solve() with Python.
 * Exposes window.InductionMath (browser) or module.exports (Node).
 */
(function (global) {
  "use strict";

  // ---- core/formula.py--------------------------------------------------------
  const range = (a, b) => Array.from({ length: Math.max(0, b - a) }, (_, i) => a + i);
  const baseCase = (P, n0) => P(n0);                                              // P(n₀)
  const inductiveStep = (P, k) => !P(k) || P(k + 1);                              // P(k) ⇒ P(k + 1)
  const strongInductiveStep = (P, n0, k) => !range(n0, k + 1).every(P) || P(k + 1); // P(n₀), …, P(k) ⇒ P(k + 1)
  const induction = (P, n0, n) => baseCase(P, n0) && range(n0, n).every((k) => inductiveStep(P, k));
  const sumOfFirstN = (n) => (n * (n + 1)) / 2;                                   // 1 + ⋯ + n = n(n + 1) / 2

  // ---- induction/solver.py -------------------------------------------------------
  function fibonacci(n) {
    let a = 1, b = 1;
    for (let i = 0; i < n - 1; i++) [a, b] = [b, a + b];
    return a;
  }
  function isPrime(m) {
    if (m < 2) return false;
    for (let d = 2; d * d <= m; d++) if (m % d === 0) return false;
    return true;
  }
  const sum = (a, b, f) => range(a, b).reduce((s, i) => s + f(i), 0);

  const STATEMENTS = {
    sum: { claim: "1 + 2 + ⋯ + n = n(n + 1) / 2", n0: 1, bases: [1], strong: false, max_n: 40, compare: "=", provable: true,
      lhs: (n) => sum(1, n + 1, (i) => i), rhs: sumOfFirstN },
    odd: { claim: "1 + 3 + ⋯ + (2n − 1) = n²", n0: 1, bases: [1], strong: false, max_n: 40, compare: "=", provable: true,
      lhs: (n) => sum(1, n + 1, (i) => 2 * i - 1), rhs: (n) => n ** 2 },
    squares: { claim: "1² + 2² + ⋯ + n² = n(n + 1)(2n + 1) / 6", n0: 1, bases: [1], strong: false, max_n: 40, compare: "=", provable: true,
      lhs: (n) => sum(1, n + 1, (i) => i * i), rhs: (n) => Math.floor((n * (n + 1) * (2 * n + 1)) / 6) },
    geometric: { claim: "1 + 2 + 4 + ⋯ + 2ⁿ⁻¹ = 2ⁿ − 1", n0: 1, bases: [1], strong: false, max_n: 40, compare: "=", provable: true,
      lhs: (n) => sum(1, n + 1, (i) => 2 ** (i - 1)), rhs: (n) => 2 ** n - 1 },
    power: { claim: "2ⁿ > n", n0: 1, bases: [1], strong: false, max_n: 40, compare: ">", provable: true,
      lhs: (n) => 2 ** n, rhs: (n) => n },
    divisible: { claim: "3 divides 4ⁿ − 1", n0: 1, bases: [1], strong: false, max_n: 26, compare: "divisible", provable: true,
      lhs: (n) => 4 ** n - 1, rhs: () => 3 },
    fibonacci: { claim: "Fₙ < 2ⁿ (Fibonacci: F₁ = F₂ = 1, Fₙ₊₁ = Fₙ + Fₙ₋₁)", n0: 1, bases: [1, 2], strong: true, max_n: 40, compare: "<", provable: true,
      lhs: fibonacci, rhs: (n) => 2 ** n },
    euler: { claim: "n² − n + 41 is prime", n0: 1, bases: [1], strong: false, max_n: 45, compare: "prime", provable: false,
      lhs: (n) => n * n - n + 41, rhs: () => null },
    parity: { claim: "n² + n is odd", n0: 1, bases: [1], strong: false, max_n: 40, compare: "odd", provable: false,
      lhs: (n) => n * n + n, rhs: () => null },
  };

  function holds(key, n) {
    const s = STATEMENTS[key];
    const left = s.lhs(n), right = s.rhs(n);
    return {
      "=": () => left === right,
      ">": () => left > right,
      "<": () => left < right,
      divisible: () => left % right === 0,
      prime: () => isPrime(left),
      odd: () => left % 2 === 1,
    }[s.compare]();
  }

  /** Same shape as InductionSolution.to_dict() in Python. */
  function solve(n, statement = "sum") {
    if (!(statement in STATEMENTS)) throw new Error(`Unknown statement '${statement}': use one of ${Object.keys(STATEMENTS).join(", ")}.`);
    const s = STATEMENTS[statement];
    const n0 = s.n0;
    if (!Number.isInteger(n) || n < n0 || n > s.max_n) throw new Error(`n must be a whole number from ${n0} to ${s.max_n}.`);
    const P = (m) => holds(statement, m);
    const rows = range(n0, n + 1).map((m) => [m, s.lhs(m), s.rhs(m), P(m)]);
    const bases = s.bases.filter((m) => m <= n).map((m) => [m, baseCase(P, m)]);
    const baseHolds = bases.every(([, ok]) => ok);
    const firstStep = s.bases[s.bases.length - 1];
    const steps = range(firstStep, n).map((k) => [k, P(k), P(k + 1), s.strong ? strongInductiveStep(P, n0, k) : inductiveStep(P, k)]);
    const stepHolds = steps.every((t) => t[3]);
    const broken = steps.find((t) => !t[3]);
    const firstFalse = rows.find((t) => !t[3]);
    const chain = !s.strong ? induction(P, n0, n) : baseHolds && stepHolds;
    const fallen = !baseHolds ? 0 : firstFalse === undefined ? n - n0 + 1 : firstFalse[0] - n0;
    const verdict = !baseHolds ? "base fails" : !s.provable ? "step fails" : "proved";
    return {
      statement, claim: s.claim, n0, n, strong: s.strong, provable: s.provable, rows,
      bases, base_holds: baseHolds, steps, step_holds: stepHolds, broken_at: broken ? broken[0] : null,
      first_false: firstFalse ? firstFalse[0] : null, chain, fallen, verdict,
      window: { x_min: n0 - 1, x_max: n + 1, y_min: -1.5, y_max: 3.5, x_step: 1, y_step: 1 },
    };
  }

  const api = {
    solve, holds, STATEMENTS,
    base_case: baseCase, inductive_step: inductiveStep, strong_inductive_step: strongInductiveStep,
    induction, sum_of_first_n: sumOfFirstN,
  };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else global.InductionMath = api;
})(typeof window !== "undefined" ? window : globalThis);
