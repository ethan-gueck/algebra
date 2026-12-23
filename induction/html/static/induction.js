/*
 * induction.js — page controller for mathematical induction.
 *
 * Reads the Python-built config, wires the controls, and turns a solution into a Manim-style
 * Timeline: a row of dominoes n₀ … n, one per case P(m); the base case is pushed, the inductive
 * step P(k) ⇒ P(k + 1) knocks each domino into the next, and the row falls as far as the
 * statement holds. A false case stands in a different colour and stops the chain. The URL hash
 * (#n=10&statement=sum) presets the inputs and is watched, so links and PP.embed(...).set()
 * update the page live.
 */
(function () {
  "use strict";
  const { ManimCanvas, Timeline, rate } = window.Manim;
  const { solve, STATEMENTS } = window.InductionMath;

  const config = JSON.parse(document.getElementById("pp-config").textContent);
  const C = Object.fromEntries(Object.entries(config.roles).map(([el, role]) => [el, config.theme.stage[role]]));

  const $ = (id) => document.getElementById(id);
  const el = {
    play: $("play"), finish: $("finish"), scrub: $("scrub"), speed: $("speed"), narration: $("narration"),
    results: $("results"), steps: $("steps"), error: $("error"), run: $("run"), glossary: $("glossary"),
    verdict: $("verdict"), statement: $("statement"), about: $("statement-about"), cases: $("cases"),
    nNum: $("n-num"), nRange: $("n-range"),
  };
  const IDLE = "Press run to animate.";

  const state = { ...config.initial, show: {} };
  document.querySelectorAll("[data-show]").forEach((box) => { state.show[box.dataset.show] = box.checked; });

  const scene = new ManimCanvas($("scene"), { theme: config.theme, view: config.solution.window });
  let timeline = null;

  // The algebra of each inductive step: how P(k) (or, for strong induction, every earlier case) gives P(k + 1).
  const PROOF = {
    sum: "1 + ⋯ + k + (k + 1) = k(k + 1)/2 + (k + 1) = (k + 1)(k + 2)/2, which is the formula for k + 1",
    odd: "1 + 3 + ⋯ + (2k − 1) + (2k + 1) = k² + 2k + 1 = (k + 1)²",
    squares: "k(k + 1)(2k + 1)/6 + (k + 1)² = (k + 1)(2k² + 7k + 6)/6 = (k + 1)(k + 2)(2k + 3)/6, the formula for k + 1",
    geometric: "(2ᵏ − 1) + 2ᵏ = 2 · 2ᵏ − 1 = 2ᵏ⁺¹ − 1",
    power: "2ᵏ⁺¹ = 2 · 2ᵏ > 2k = k + k ≥ k + 1, since k ≥ 1",
    divisible: "4ᵏ⁺¹ − 1 = 4(4ᵏ − 1) + 3: 3 divides 4ᵏ − 1 by the hypothesis, and 3 divides 3",
    fibonacci: "Fₖ₊₁ = Fₖ + Fₖ₋₁ < 2ᵏ + 2ᵏ⁻¹ < 2ᵏ + 2ᵏ = 2ᵏ⁺¹: it uses P(k) and P(k − 1), so it needs strong induction (and two base cases)",
    euler: "No algebra works: (k + 1)² − (k + 1) + 41 = k² + k + 41 is not built from P(k). At k = 40, 1601 is prime but 41² − 41 + 41 = 41² = 1681 is not",
    parity: "(k + 1)² + (k + 1) = (k² + k) + 2(k + 1): odd + even is odd, so P(k) ⇒ P(k + 1) does hold. But n² + n = n(n + 1) is always even",
  };
  const ABOUT = {
    sum: "The card's example: Gauss's sum of the first n whole numbers.",
    odd: "The odd numbers add up to perfect squares.",
    squares: "The sum of the first n squares.",
    geometric: "Doubling: each power of 2 is one more than the sum of all the powers below it.",
    power: "An inequality: 2ⁿ outgrows n.",
    divisible: "A divisibility fact: 4ⁿ − 1 is always a multiple of 3.",
    fibonacci: "Strong induction: Fₖ₊₁ = Fₖ + Fₖ₋₁ needs the two cases before it, so it starts from two base cases.",
    euler: "Euler's polynomial: prime for n = 1 … 40, then not. Checking many cases is not a proof; push n past 40.",
    parity: "Every step holds, yet the statement is false: without a base case the chain never starts.",
  };

  const TERMS = {
    "P(n)": "The statement about the integer n being proved.",
    "n₀": "The first integer covered (often 0 or 1).",
    "Base case": "P(n₀), checked directly: the first domino falls.",
    "Inductive hypothesis": "The assumption that P(k) holds for some arbitrary k ≥ n₀.",
    "Inductive step": "P(k) ⇒ P(k + 1): from the hypothesis, derive the statement for k + 1. Each falling domino knocks over the next.",
    "⇒ (implies)": "A ⇒ B is false only when A is true and B is false. A false P(k) makes the step hold trivially, which is why the base case matters.",
    "Strong induction": "The step may assume every earlier case P(n₀), …, P(k), not just P(k); natural for recursions such as Fibonacci.",
    "Checked vs proved": "The page checks finitely many cases; the proof is the step's algebra for an arbitrary k.",
  };
  function renderGlossary() {
    el.glossary.innerHTML = Object.entries(TERMS).map(([k, v]) => `<dt>${k}</dt><dd>${v}</dd>`).join("");
  }

  /** One case as text: both sides and how they compare. */
  function check(sol, [m, left, right, ok]) {
    switch (STATEMENTS[sol.statement].compare) {
      case "=": return `${left} ${ok ? "=" : "≠"} ${right}`;
      case ">": return `${left} ${ok ? ">" : "≤"} ${right}`;
      case "<": return `${left} ${ok ? "<" : "≥"} ${right}`;
      case "divisible": return ok ? `${left} = 3 · ${left / 3}` : `${left} is not a multiple of 3`;
      case "prime": {
        if (ok) return `${left} is prime`;
        let d = 2; while (left % d) d++;
        return `${left} = ${d} · ${left / d}`;
      }
      default: return `${left} is ${ok ? "odd" : "even"}`;
    }
  }
  const rowOf = (sol, m) => sol.rows[m - sol.n0];

  function verdictText(sol) {
    if (sol.verdict === "base fails") return `The base case fails: P(${sol.bases.find(([, ok]) => !ok)[0]}) is false, so no domino falls, even though every step holds.`;
    if (sol.verdict === "step fails") return sol.broken_at === null
      ? `Every case up to n = ${sol.n} holds, but there is no proof of the step. Push n past 40.`
      : `The step fails at k = ${sol.broken_at}: P(${sol.broken_at}) is true but P(${sol.broken_at + 1}) is false, so the chain stops.`;
    return `Proved: the base case holds and the step works for every k, so P(n) is true for all n ≥ ${sol.n0}.`;
  }

  function renderResults(sol) {
    const rows = [
      ["state", "P(n)", sol.claim],
      ["base", "Base case", sol.bases.map(([m, ok]) => `P(${m}) ${ok ? "✓" : "✗"}`).join(", ")],
      ["step", "Step", sol.strong ? `strong: P(${sol.n0}), …, P(k) ⇒ P(k + 1)` : "P(k) ⇒ P(k + 1)"],
      ["step", "Checked steps", sol.steps.length ? `${sol.steps.filter((t) => t[3]).length} of ${sol.steps.length} hold` : "none (n is a base case)"],
      ["fall", "Dominoes fallen", `${sol.fallen} of ${sol.n - sol.n0 + 1}`],
      ["conclude", "Verdict", sol.verdict === "proved" ? `proved for all n ≥ ${sol.n0}` : sol.verdict],
    ];
    el.results.innerHTML = rows.map(([id, k, v]) => `<dt data-step="${id}">${k}</dt><dd data-step="${id}">${v}</dd>`).join("");
    el.cases.innerHTML = sol.rows.map((row) => `<tr data-ok="${row[3]}"><td>${row[0]}</td><td>${check(sol, row)}</td><td>${row[3] ? "✓" : "✗"}</td></tr>`).join("");
    el.verdict.textContent = verdictText(sol);
    el.verdict.dataset.verdict = sol.verdict;
  }

  function renderSteps(sol) {
    const items = [
      ["state", "State P(n)", `P(n): ${sol.claim}, for every integer n ≥ ${sol.n0}`],
      ["base", sol.bases.length > 1 ? "Base cases" : "Base case", sol.bases.map(([m]) => `P(${m}): ${check(sol, rowOf(sol, m))}`).join("; ")],
      ["step", "Inductive hypothesis", sol.strong ? `Assume P(${sol.n0}), …, P(k) for some k ≥ ${STATEMENTS[sol.statement].bases.at(-1)}` : `Assume P(k) for some k ≥ ${sol.n0}`],
      ["fall", "Show P(k + 1)", PROOF[sol.statement]],
      ["conclude", "Conclusion", verdictText(sol)],
    ];
    el.steps.innerHTML = items.map(([id, title, math]) =>
      `<li class="steps__item" data-step="${id}"><p class="steps__title">${title}</p><p class="steps__math">${math}</p></li>`).join("");
  }

  function highlight(step) {
    el.narration.textContent = step ? step.caption : IDLE;
    document.querySelectorAll("[data-step]").forEach((node) => node.classList.toggle("is-active", !!step && node.dataset.step === step.id));
  }

  // ---- Drawing ----------------------------------------------------------------
  /**
   * The row of dominoes, with `fall` of them fallen (fractional mid-topple). Each tips clockwise
   * about its bottom-right corner until it leans on the next one; the last in the row lies flat.
   */
  function drawRow(sol, alpha, fall) {
    const { ctx } = scene;
    const unit = scene.px(1) - scene.px(0);
    const w = Math.min(16, unit * 0.32), H = scene.py(0) - scene.py(2.2);
    const lean = unit - w >= H ? Math.PI / 2 : Math.asin((unit - w) / H);
    scene.line(sol.n0 - 0.7, 0, sol.n + 0.7, 0, alpha, C.ground, { width: 2 });
    const bases = new Set(sol.bases.map(([m]) => m));
    const every = sol.n - sol.n0 > 20 ? 5 : 1;
    for (const [m, , , ok] of sol.rows) {
      const i = m - sol.n0;
      const t = Math.min(Math.max(fall - i, 0), 1);
      const rest = m === sol.n ? Math.PI / 2 : lean;
      const angle = rate.smooth(t) * rest;
      ctx.save();
      ctx.globalAlpha = alpha;
      ctx.translate(scene.px(m) + w / 2, scene.py(0));
      ctx.rotate(angle);
      ctx.fillStyle = !ok ? C.false : bases.has(m) ? C.base : C.domino;
      ctx.fillRect(-w, -H, w, H);
      ctx.restore();
      if (state.show.labels && (m % every === 0 || m === sol.n0 || m === sol.n)) scene.label(String(m), m, 0, alpha, config.theme.stage.text, { dx: 0, dy: 16, align: "center", size: 12 });
      if (state.show.marks && sol.n - sol.n0 <= 24 && t === 0) scene.label(ok ? "✓" : "✗", m, 2.5, alpha, ok ? C.mark : C.false, { dx: 0, dy: 0, align: "center", size: 13 });
    }
  }

  function buildTimeline(sol) {
    const tl = new Timeline(scene, {
      onFrame: (t, total) => { el.scrub.value = total ? Math.round((t / total) * 1000) : 1000; },
      onStep: highlight,
      onDone: () => setPlaying(false),
    });
    tl.speed = Number(el.speed.value);
    let fallStart = Infinity, fallDuration = 1;
    const fallen = () => (sol.fallen ? Math.min(Math.max((tl.time - fallStart) / fallDuration, 0), 1) * sol.fallen : 0);

    tl.add({ id: "state", caption: `P(n): ${sol.claim}. One domino per case, n = ${sol.n0} … ${sol.n}`, duration: 1.0, draw: (p) => drawRow(sol, p, fallen()) });
    const bases = sol.bases.map(([m]) => m);
    tl.add({ id: "base", caption: sol.bases.map(([m]) => `P(${m}): ${check(sol, rowOf(sol, m))}`).join("; ") + (sol.base_holds ? " ✓" : " ✗"), duration: 1.0,
      draw: (p) => bases.forEach((m) => scene.flash(m, 1.1, p, sol.base_holds ? C.base : C.false)) });
    if (!sol.base_holds) {
      tl.add({ id: "conclude", caption: "The first domino never falls, so nothing follows", duration: 1.2, rate: rate.linear, draw: () => {} });
      return tl;
    }
    tl.add({ id: "step", caption: sol.strong ? `Assume P(${sol.n0}), …, P(k); show P(k + 1)` : "Assume P(k); show P(k + 1)", duration: 1.2, rate: rate.linear, draw: () => {} });
    fallDuration = Math.min(0.45 * sol.fallen, 7);
    fallStart = tl.total;
    tl.add({ id: "fall", caption: "Each falling domino knocks over the next", duration: fallDuration, rate: rate.linear, draw: () => {} });
    if (sol.first_false !== null) {
      tl.add({ id: "conclude", caption: `P(${sol.first_false - 1}) is true but P(${sol.first_false}) is false: the chain stops`, duration: 1.0,
        draw: (p) => scene.flash(sol.first_false, 1.1, p, C.false) });
    } else {
      tl.add({ id: "conclude", caption: sol.verdict === "proved" ? `All of n = ${sol.n0} … ${sol.n} fall, and the step's algebra covers every k` : `All ${sol.fallen} fall, but no proof of the step exists`, duration: 1.0, rate: rate.linear, draw: () => {} });
    }
    return tl;
  }

  // ---- Controls ----------------------------------------------------------------
  function setPlaying(playing) { el.play.textContent = playing ? "❚❚ Pause" : "▶ Play"; }
  function syncInputs() {
    const max = STATEMENTS[state.statement].max_n;
    el.nRange.max = max; el.nNum.max = max;
    el.nRange.min = STATEMENTS[state.statement].n0; el.nNum.min = el.nRange.min;
    el.nNum.value = state.n; el.nRange.value = state.n;
    el.statement.value = state.statement;
    el.about.textContent = ABOUT[state.statement];
  }

  function update({ fromConfig = false } = {}) {
    if (timeline) timeline.stop();
    setPlaying(false);
    let sol;
    try {
      if (!Number.isFinite(state.n)) throw new Error("Enter a whole number for n.");
      sol = fromConfig ? config.solution : solve(state.n, state.statement);
    } catch (error) {
      el.error.textContent = error.message;
      el.error.hidden = false;
      return;
    }
    el.error.hidden = true;
    renderResults(sol);
    renderSteps(sol);
    timeline = buildTimeline(sol);
    timeline.finish();
    scene.moveTo(sol.window, { onFrame: () => { if (timeline && !timeline.playing) timeline.render(); } });
    PPParams.write({ n: state.n, statement: state.statement });
  }

  function readHash() {
    const values = PPParams.read(["n"]);
    const statement = new URLSearchParams(location.hash.slice(1)).get("statement");
    Object.assign(state, values);
    const known = statement in STATEMENTS;
    if (known) state.statement = statement;
    return Object.keys(values).length > 0 || known;
  }

  function play() {
    if (!timeline) return;
    el.run.hidden = true;
    timeline.play();
    setPlaying(true);
  }

  for (const input of [el.nNum, el.nRange]) {
    input.addEventListener("input", (event) => {
      state.n = event.target.value === "" ? NaN : Number(event.target.value);
      (input === el.nNum ? el.nRange : el.nNum).value = event.target.value;
      update();
    });
  }
  el.statement.addEventListener("change", () => {
    state.statement = el.statement.value;
    state.n = Math.min(state.n, STATEMENTS[state.statement].max_n);
    syncInputs();
    update();
  });
  document.querySelectorAll("[data-preset]").forEach((button) => {
    button.addEventListener("click", () => {
      const [n, statement] = button.dataset.preset.split(",");
      state.n = Number(n);
      state.statement = statement;
      syncInputs();
      update();
      play();
    });
  });
  document.querySelectorAll("[data-show]").forEach((box) => {
    box.addEventListener("change", () => { state.show[box.dataset.show] = box.checked; update(); });
  });
  el.play.addEventListener("click", () => {
    if (!timeline) return;
    if (timeline.playing) { timeline.stop(); setPlaying(false); return; }
    el.run.hidden = true;
    timeline.play({ from: timeline.time });
    setPlaying(true);
  });
  el.run.addEventListener("click", play);
  el.finish.addEventListener("click", () => { if (timeline) { timeline.finish(); setPlaying(false); } });
  el.scrub.addEventListener("input", () => { if (timeline) { timeline.seek(el.scrub.value / 1000); setPlaying(false); } });
  el.speed.addEventListener("change", () => { if (timeline) timeline.speed = Number(el.speed.value); });
  scene.onResize = () => { if (timeline) timeline.render(); };
  window.addEventListener("hashchange", () => { if (readHash()) { syncInputs(); update(); } });

  renderGlossary();
  const fromHash = readHash();
  syncInputs();
  update({ fromConfig: !fromHash });
})();
