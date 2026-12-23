/*
 * equations.js — page controller for linear & literal equations.
 *
 * Reads the Python-built config, wires the controls, and turns a solution into a Manim-style
 * Timeline: each side of ax + b = cx + d drawn as a line, y = ax + b and y = cx + d; the solution
 * is the x where they cross (the two sides are equal), dropped to the x-axis. Parallel sides never
 * meet (a contradiction); the same line everywhere is an identity. The literal-equation panel
 * solves A = ½bh for h. The URL hash (#a=3&b=4&…) presets the inputs and is watched, so links and
 * PP.embed(...).set() update the page live.
 */
(function () {
  "use strict";
  const { ManimCanvas, Timeline, rate, view } = window.Manim;
  const { solve, literal, fmt, side } = window.EquationsMath;

  const config = JSON.parse(document.getElementById("pp-config").textContent);
  const C = Object.fromEntries(Object.entries(config.roles).map(([el, role]) => [el, config.theme.stage[role]]));
  const KEYS = ["a", "b", "c", "d"];
  const LITERAL = ["area", "base"];

  const $ = (id) => document.getElementById(id);
  const el = {
    play: $("play"), finish: $("finish"), scrub: $("scrub"), speed: $("speed"), narration: $("narration"),
    results: $("results"), steps: $("steps"), error: $("error"), run: $("run"), glossary: $("glossary"),
    verdict: $("verdict"), preview: $("preview"), literal: $("literal"), literalError: $("literal-error"),
  };
  const IDLE = "Press run to animate.";

  const state = { ...config.initial, show: {} };
  document.querySelectorAll("[data-show]").forEach((box) => { state.show[box.dataset.show] = box.checked; });

  const scene = new ManimCanvas($("scene"), { theme: config.theme, view: config.solution.window });
  let timeline = null;

  const paren = (n) => (n < 0 ? `(${fmt(n)})` : fmt(n));
  const point = (x, y) => `(${fmt(x)}, ${fmt(y)})`;
  const swatch = (color) => `<span class="swatch" style="background:${color}"></span>`;
  const signed = (n) => (n < 0 ? `+ ${fmt(-n)}` : `− ${fmt(n)}`);   // the operation that undoes + n

  const TERMS = {
    "Balance principle": "Any operation applied to both sides keeps an equation true: a = b ⇒ a + c = b + c and ac = bc. Never divide by 0.",
    "Undo in reverse order": "The last thing done to x is the first thing undone: undo the addition first, then the multiplication (reverse PEMDAS).",
    "Identity": "An equation true for every x, such as 2x = 2x: the x terms cancel and leave 0 = 0. Infinitely many solutions.",
    "Contradiction": "An equation true for no x, such as x = x + 5: the x terms cancel and leave 0 = 5. No solution.",
    "Literal equation": "A formula solved for one of its letters, treating the others as constants: A = ½bh solved for h gives h = 2A / b.",
    "Check": "Substitute the answer back into the original equation: both sides must come out equal.",
  };
  function renderGlossary() {
    el.glossary.innerHTML = Object.entries(TERMS).map(([k, v]) => `<dt>${k}</dt><dd>${v}</dd>`).join("");
  }

  function verdictText(sol) {
    if (sol.kind === "identity") return "An identity: 0 = 0 holds for every x, so every real number is a solution.";
    if (sol.kind === "contradiction") return `A contradiction: 0 = ${fmt(sol.constant)} is never true, so there is no solution.`;
    return `One solution: x = ${fmt(sol.x)}.`;
  }

  function renderResults(sol) {
    const rows = [
      ["setup", "Equation", sol.equation],
      ["setup", "Left side", `${swatch(C.left)}y = ${side(sol.a, sol.b)}`],
      ["setup", "Right side", `${swatch(C.right)}y = ${side(sol.c, sol.d)}`],
      ["isolate", "Coefficient a − c", fmt(sol.coefficient)],
      ["solve", "Solution", sol.kind === "one" ? `${swatch(C.solution)}x = ${fmt(sol.x)}` : sol.kind === "identity" ? "every real x" : "none"],
      ["check", "Check", sol.check ? `${fmt(sol.check[0])} = ${fmt(sol.check[1])}` : "—"],
    ];
    el.results.innerHTML = rows.map(([id, k, v]) => `<dt data-step="${id}">${k}</dt><dd data-step="${id}">${v}</dd>`).join("");
    el.preview.textContent = sol.equation;
    el.verdict.textContent = verdictText(sol);
    el.verdict.dataset.kind = sol.kind;
  }

  function renderSteps(sol) {
    const { a, b, c, d } = sol;
    const items = [
      ["setup", "The equation", `${sol.equation}: the left side ${side(a, b)}, the right side ${side(c, d)}`],
      ["collect", "Collect x on the left", c === 0
        ? `No x term on the right: nothing to move. ${sol.collected}`
        : `${signed(c)}x on both sides: ${sol.equation}  →  ${sol.collected}`],
      ["isolate", "Constants on the right", b === 0
        ? `No constant on the left: nothing to move. ${sol.isolated}`
        : `${signed(b)} on both sides: ${sol.collected}  →  ${sol.isolated}`],
      ["solve", sol.kind === "one" ? "Divide by the coefficient" : "The x terms cancel", sol.kind === "one"
        ? `÷ ${paren(sol.coefficient)} on both sides: x = (d − b) / (a − c) = ${fmt(sol.constant)} / ${paren(sol.coefficient)} = ${fmt(sol.x)}`
        : `a − c = 0, so the equation reads 0 = ${fmt(sol.constant)}: ${sol.kind === "identity" ? "always true" : "never true"}`],
      ["check", "Check by substitution", sol.kind === "one"
        ? `left: ${fmt(a)} · ${paren(sol.x)} + ${paren(b)} = ${fmt(sol.check[0])}; right: ${fmt(c)} · ${paren(sol.x)} + ${paren(d)} = ${fmt(sol.check[1])}: equal`
        : sol.kind === "identity" ? "any x makes both sides equal: the two sides are the same line" : "no x to check: the two sides are parallel lines that never meet"],
    ];
    el.steps.innerHTML = items.map(([id, title, math]) =>
      `<li class="steps__item" data-step="${id}"><p class="steps__title">${title}</p><p class="steps__math">${math}</p></li>`).join("");
  }

  function renderLiteral() {
    let lit;
    try {
      if (LITERAL.some((k) => !Number.isFinite(state[k]))) throw new Error("Enter a number for A and b.");
      lit = literal(state.area, state.base);
    } catch (error) {
      el.literalError.textContent = error.message;
      el.literalError.hidden = false;
      el.literal.innerHTML = "";
      return;
    }
    el.literalError.hidden = true;
    const rows = [
      ["× 2", `2A = bh`],
      ["÷ b", `h = 2A / b = 2 · ${paren(lit.area)} / ${paren(lit.base)} = ${fmt(lit.height)}`],
      ["Check", `½ · ${paren(lit.base)} · ${paren(lit.height)} = ${fmt(lit.check)} = A`],
    ];
    el.literal.innerHTML = rows.map(([k, v]) => `<dt>${k}</dt><dd>${v}</dd>`).join("");
  }

  function highlight(step) {
    el.narration.textContent = step ? step.caption : IDLE;
    document.querySelectorAll("[data-step]").forEach((node) => node.classList.toggle("is-active", !!step && node.dataset.step === step.id));
  }

  // ---- Drawing ----------------------------------------------------------------
  /** y = mx + k across the whole view. */
  function drawSide(m, k, p, color, opts = {}) {
    const v = scene.view;
    scene.line(v.x_min, m * v.x_min + k, v.x_max, m * v.x_max + k, p, color, { width: 4, ...opts });
  }

  function buildTimeline(sol) {
    const { a, b, c, d } = sol;
    const show = state.show;
    const tl = new Timeline(scene, {
      onFrame: (t, total) => { el.scrub.value = total ? Math.round((t / total) * 1000) : 1000; },
      onStep: highlight,
      onDone: () => setPlaying(false),
    });
    tl.speed = Number(el.speed.value);

    if (show.grid) tl.add({ id: "setup", caption: "Set up the axes", duration: 0.8, draw: (p) => scene.grid(p) });
    tl.add({ id: "setup", caption: "Set up the axes", duration: 1.0, parallel: show.grid, draw: (p) => scene.axes(p) });
    /** Label a side near the right of the view, slid along the line to stay inside it. */
    const labelAt = (m, k, text, color, dy) => (p) => {
      if (!show.labels) return;
      const v = scene.view, pad = (v.y_max - v.y_min) * 0.08;
      let x = v.x_min + (v.x_max - v.x_min) * 0.82;
      const y = Math.min(Math.max(m * x + k, v.y_min + pad), v.y_max - pad);
      if (m !== 0) x = (y - k) / m;
      scene.label(text, x, m * x + k, p, color, { dx: 0, dy, align: "center", size: 13 });
    };
    tl.add({ id: "setup", caption: `Left side: y = ${side(a, b)}`, duration: 1.1, draw: (p) => drawSide(a, b, p, C.left) });
    tl.add({ id: "setup", caption: `Left side: y = ${side(a, b)}`, duration: 0.4, draw: labelAt(a, b, `y = ${side(a, b)}`, C.left, -16) });
    const identity = sol.kind === "identity";
    tl.add({ id: "collect", caption: `Right side: y = ${side(c, d)}`, duration: 1.1, draw: (p) => drawSide(c, d, p, C.right, identity ? { dash: [10, 8] } : {}) });
    tl.add({ id: "collect", caption: `Right side: y = ${side(c, d)}`, duration: 0.4, draw: labelAt(c, d, `y = ${side(c, d)}`, C.right, 16) });

    if (sol.kind === "one") {
      const y = a * sol.x + b;
      tl.add({ id: "isolate", caption: `${sol.isolated}: the sides are equal where the lines cross`, duration: 0.8, draw: (p) => { scene.dot(sol.x, y, p, C.meet, 6); } });
      tl.add({ id: "solve", caption: `They cross at ${point(sol.x, y)}`, duration: 0.7, draw: (p) => scene.flash(sol.x, y, p, C.meet) });
      if (show.drop) tl.add({ id: "solve", caption: `Drop to the x-axis: x = ${fmt(sol.x)}`, duration: 0.9, draw: (p) => scene.line(sol.x, y, sol.x, 0, p, C.drop, { width: 2.5, dash: [7, 5] }) });
      tl.add({ id: "solve", caption: `x = ${fmt(sol.x)}`, duration: 0.6, draw: (p) => {
        scene.dot(sol.x, 0, p, C.solution, 7);
        if (show.labels) scene.label(`x = ${fmt(sol.x)}`, sol.x, 0, p, C.solution, { dx: 0, dy: y >= 0 ? 18 : -18, align: "center", size: 14 });
      } });
      tl.add({ id: "check", caption: `Check: both sides equal ${fmt(sol.check[0])} at x = ${fmt(sol.x)}`, duration: 0.9, rate: rate.linear, draw: () => {} });
    } else {
      tl.add({ id: "isolate", caption: `${sol.isolated}: the x terms cancel`, duration: 0.8, rate: rate.linear, draw: () => {} });
      tl.add({ id: "solve", caption: identity ? "The same line: equal at every x" : `Parallel lines: never equal (0 = ${fmt(sol.constant)})`, duration: 1.0, rate: rate.linear, draw: () => {} });
      tl.add({ id: "check", caption: verdictText(sol), duration: 0.8, rate: rate.linear, draw: () => {} });
    }
    return tl;
  }

  // ---- Controls ----------------------------------------------------------------
  function setPlaying(playing) { el.play.textContent = playing ? "❚❚ Pause" : "▶ Play"; }
  function syncInputs() {
    for (const key of KEYS) { $(`${key}-num`).value = state[key]; $(`${key}-range`).value = state[key]; }
    for (const key of LITERAL) $(key).value = state[key];
  }

  function frame(sol, { refit = false } = {}) {
    const points = [[0, sol.b], [0, sol.d], ...(sol.x !== null ? [[sol.x, sol.a * sol.x + sol.b]] : [])].filter((p) => p.every((c) => Math.abs(c) <= 50));
    const target = refit ? view.roomy(sol.window) : view.follow(scene.targetView, sol.window, points);
    if (!target) return;
    scene.moveTo(target, { onFrame: () => { if (timeline && !timeline.playing) timeline.render(); } });
  }

  function writeHash() { PPParams.write(Object.fromEntries([...KEYS, ...LITERAL].map((k) => [k, state[k]]))); }

  function update({ fromConfig = false, refit = false } = {}) {
    if (timeline) timeline.stop();
    setPlaying(false);
    let sol;
    try {
      if (KEYS.some((k) => !Number.isFinite(state[k]))) throw new Error("Enter a number for a, b, c and d.");
      sol = fromConfig ? config.solution : solve(...KEYS.map((k) => state[k]));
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
    frame(sol, { refit });
    writeHash();
  }

  function readHash() {
    const values = PPParams.read([...KEYS, ...LITERAL]);
    Object.assign(state, values);
    return Object.keys(values).length > 0;
  }

  function play() {
    if (!timeline) return;
    el.run.hidden = true;
    timeline.play();
    setPlaying(true);
  }

  for (const key of KEYS) {
    for (const suffix of ["range", "num"]) {
      $(`${key}-${suffix}`).addEventListener("input", (event) => {
        state[key] = event.target.value === "" ? NaN : Number(event.target.value);
        $(`${key}-${suffix === "range" ? "num" : "range"}`).value = event.target.value;
        update();
      });
    }
  }
  for (const key of LITERAL) {
    $(key).addEventListener("input", (event) => {
      state[key] = event.target.value === "" ? NaN : Number(event.target.value);
      renderLiteral();
      writeHash();
    });
  }
  document.querySelectorAll("[data-preset]").forEach((button) => {
    button.addEventListener("click", () => {
      button.dataset.preset.split(",").map(Number).forEach((v, i) => { state[KEYS[i]] = v; });
      syncInputs();
      update({ refit: true });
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
  window.addEventListener("hashchange", () => { if (readHash()) { syncInputs(); renderLiteral(); update(); } });

  renderGlossary();
  const fromHash = readHash();
  syncInputs();
  renderLiteral();
  update({ fromConfig: !fromHash });
})();
