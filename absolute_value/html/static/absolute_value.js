/*
 * absolute_value.js — page controller for absolute-value equations & inequalities.
 *
 * Reads the Python-built config, wires the controls, and turns a solution into a Manim-style
 * Timeline: the V y = |x − a| centred at a, the level y = r, the points x = a ± r where they meet,
 * then the solution set shaded on the x-axis (where the V is on, below or above the level) and
 * the test point x₀ with its distance |x₀ − a|. The URL hash (#a=3&r=2&x0=4&relation=le) presets
 * the inputs and is watched, so links and PP.embed(...).set() update the page live.
 */
(function () {
  "use strict";
  const { ManimCanvas, Timeline, rate, view } = window.Manim;
  const { solve, fmt, inside, RELATIONS } = window.AbsoluteValueMath;

  const config = JSON.parse(document.getElementById("pp-config").textContent);
  const C = Object.fromEntries(Object.entries(config.roles).map(([el, role]) => [el, config.theme.stage[role]]));
  const KEYS = ["a", "r", "x0"];

  const $ = (id) => document.getElementById(id);
  const el = {
    play: $("play"), finish: $("finish"), scrub: $("scrub"), speed: $("speed"), narration: $("narration"),
    results: $("results"), steps: $("steps"), error: $("error"), run: $("run"), glossary: $("glossary"),
    verdict: $("verdict"), preview: $("preview"), relation: $("relation"),
  };
  const IDLE = "Press run to animate.";

  const state = { ...config.initial, show: {} };
  document.querySelectorAll("[data-show]").forEach((box) => { state.show[box.dataset.show] = box.checked; });

  const scene = new ManimCanvas($("scene"), { theme: config.theme, view: config.solution.window });
  let timeline = null;

  const paren = (n) => (n < 0 ? `(${fmt(n)})` : fmt(n));
  const swatch = (color) => `<span class="swatch" style="background:${color}"></span>`;

  const TERMS = {
    "|x|": "The absolute value: the distance from x to 0, so it is never negative. |x| = x when x ≥ 0 and −x when x < 0.",
    "Center a": "|x − a| is the distance from x to a, so a is the middle of the solution set.",
    "Radius r": "The distance allowed (a tolerance): x = a ± r are the two points exactly r from a.",
    "Less than → and": "|x − a| < r: within r of a, one connected interval a − r < x < a + r (a sandwich).",
    "Greater than → or": "|x − a| > r: farther than r from a, two rays x < a − r or x > a + r (two ways out).",
    "r < 0": "A distance is never negative: = r and < r have no solution; > r holds for every x.",
    "Triangle inequality": "|a + b| ≤ |a| + |b|: the size of a sum never exceeds the sum of the sizes.",
  };
  function renderGlossary() {
    el.glossary.innerHTML = Object.entries(TERMS).map(([k, v]) => `<dt>${k}</dt><dd>${v}</dd>`).join("");
  }

  const isLess = (rel) => rel === "lt" || rel === "le";
  const sign = (rel) => RELATIONS[rel];

  function signStep(sol) {
    if (sol.r < 0) return isLess(sol.relation) || sol.relation === "eq"
      ? `r = ${fmt(sol.r)} < 0, and a distance is never negative: no x works`
      : `r = ${fmt(sol.r)} < 0, and a distance is never negative: every x works`;
    if (sol.r === 0) return `r = 0: |x − a| is 0 only at x = a = ${fmt(sol.a)}`;
    return `r = ${fmt(sol.r)} > 0: split into two linear cases`;
  }

  function splitStep(sol) {
    const { a, r, relation } = sol;
    const [lo, hi] = sol.endpoints;
    if (r < 0) return "no split needed";
    if (r === 0) return { eq: `x − ${paren(a)} = 0, so x = ${fmt(a)}`, le: `|x − a| ≤ 0 means |x − a| = 0: x = ${fmt(a)}`,
      lt: "|x − a| < 0 is never true", gt: `every x except x = ${fmt(a)}`, ge: "|x − a| ≥ 0 is always true" }[relation];
    if (relation === "eq") return `x − ${paren(a)} = ${fmt(r)} or x − ${paren(a)} = −${fmt(r)}  →  x = ${fmt(a)} ± ${fmt(r)} = ${fmt(lo)} or ${fmt(hi)}`;
    const s = sign(relation);
    if (isLess(relation)) return `−${fmt(r)} ${s} x − ${paren(a)} ${s} ${fmt(r)} (and)  →  add ${paren(a)}: ${fmt(lo)} ${s} x ${s} ${fmt(hi)}`;
    const flip = relation === "gt" ? "<" : "≤";
    return `x − ${paren(a)} ${flip} −${fmt(r)} or x − ${paren(a)} ${s} ${fmt(r)} (or)  →  x ${flip} ${fmt(lo)} or x ${s} ${fmt(hi)}`;
  }

  function testText(sol) {
    return `|x<sub>0</sub> − a| = |${fmt(sol.x0)} − ${paren(sol.a)}| = ${fmt(sol.distance)}; ${fmt(sol.distance)} ${sign(sol.relation)} ${fmt(sol.r)} is ${sol.satisfied ? "true" : "false"}`;
  }

  function renderResults(sol) {
    const rows = [
      ["isolate", "Statement", sol.statement],
      ["isolate", "Center, radius", `${swatch(C.center)}a = ${fmt(sol.a)}, r = ${fmt(sol.r)}`],
      ["split", "a ± r", sol.r >= 0 ? `${swatch(C.meet)}${fmt(sol.endpoints[0])}, ${fmt(sol.endpoints[1])}` : "none: r < 0"],
      ["set", "Solution", `${swatch(C.solution)}${sol.set_text}`],
      ["set", "Interval notation", sol.interval_text],
      ["test", "x₀ in the set?", `${swatch(C.probe)}${sol.satisfied ? "yes" : "no"}: |x<sub>0</sub> − a| = ${fmt(sol.distance)}`],
      ["triangle", "Triangle inequality", `${fmt(sol.triangle[0])} ≤ ${fmt(sol.triangle[1])}`],
    ];
    el.results.innerHTML = rows.map(([id, k, v]) => `<dt data-step="${id}">${k}</dt><dd data-step="${id}">${v}</dd>`).join("");
    el.preview.textContent = sol.statement;
    el.verdict.textContent = sol.case === "empty" ? `No solution: ${sol.statement} is never true.`
      : sol.case === "all" ? `Every real x satisfies ${sol.statement}.` : `${sol.statement}  ⇔  ${sol.set_text}.`;
    el.verdict.dataset.case = sol.case;
  }

  function renderSteps(sol) {
    const items = [
      ["isolate", "Isolate the absolute value", `${sol.statement}: the distance from x to a = ${fmt(sol.a)} compared with r = ${fmt(sol.r)}`],
      ["sign", "Check the sign of r", signStep(sol)],
      ["split", sol.relation === "eq" ? "Two points" : isLess(sol.relation) ? "Less than: a sandwich (and)" : "Greater than: two rays (or)", splitStep(sol)],
      ["set", "Solution set", `${sol.set_text}, in interval notation ${sol.interval_text}`],
      ["test", "Test x<sub>0</sub>", testText(sol)],
      ["triangle", "Triangle inequality", `|x<sub>0</sub> + (−a)| = ${fmt(sol.triangle[0])} ≤ |x<sub>0</sub>| + |−a| = ${fmt(Math.abs(sol.x0))} + ${fmt(Math.abs(sol.a))} = ${fmt(sol.triangle[1])}`],
    ];
    el.steps.innerHTML = items.map(([id, title, math]) =>
      `<li class="steps__item" data-step="${id}"><p class="steps__title">${title}</p><p class="steps__math">${math}</p></li>`).join("");
  }

  function highlight(step) {
    // The serif narration font has no subscript zero: typeset x₀ with <sub>.
    el.narration.innerHTML = step ? step.caption.replace(/x₀/g, "x<sub>0</sub>") : IDLE;
    document.querySelectorAll("[data-step]").forEach((node) => node.classList.toggle("is-active", !!step && node.dataset.step === step.id));
  }

  // ---- Drawing ----------------------------------------------------------------
  /** A closed (filled) or open (hollow) endpoint, as on a number line. */
  function endpoint(x, y, closed, p, color) {
    const { ctx } = scene;
    ctx.save();
    ctx.globalAlpha = p;
    ctx.lineWidth = 2.5;
    ctx.strokeStyle = color;
    ctx.fillStyle = closed ? color : config.theme.stage.background;
    ctx.beginPath();
    ctx.arc(scene.px(x), scene.py(y), 6, 0, 2 * Math.PI);
    ctx.fill(); ctx.stroke();
    ctx.restore();
  }

  /** The solution set shaded along the x-axis, with open or closed ends. */
  function band(intervals, p, color) {
    const v = scene.view;
    const y0 = Math.min(Math.max(0, v.y_min), v.y_max);
    for (const [lo, hi, loClosed, hiClosed] of intervals) {
      const a = lo === null ? v.x_min : Math.max(lo, v.x_min), b = hi === null ? v.x_max : Math.min(hi, v.x_max);
      if (a > b) continue;
      if (b > a) scene.line(a, y0, b, y0, p, color, { width: 9 });
      if (lo !== null && lo >= v.x_min) endpoint(lo, y0, loClosed, p, color);
      if (hi !== null && hi <= v.x_max && hi !== lo) endpoint(hi, y0, hiClosed, p, color);
    }
  }

  function buildTimeline(sol) {
    const { a, r, x0 } = sol;
    const show = state.show;
    const tl = new Timeline(scene, {
      onFrame: (t, total) => { el.scrub.value = total ? Math.round((t / total) * 1000) : 1000; },
      onStep: highlight,
      onDone: () => setPlaying(false),
    });
    tl.speed = Number(el.speed.value);

    if (show.grid) tl.add({ id: "isolate", caption: "Set up the axes", duration: 0.8, draw: (p) => scene.grid(p) });
    tl.add({ id: "isolate", caption: "Set up the axes", duration: 1.0, parallel: show.grid, draw: (p) => scene.axes(p) });
    tl.add({ id: "isolate", caption: `The center a = ${fmt(a)}`, duration: 0.6, draw: (p) => {
      scene.dot(a, 0, p, C.center, 6);
      if (show.labels) scene.label(`a = ${fmt(a)}`, a, 0, p, C.center, { dx: 0, dy: 18, align: "center", size: 13 });
    } });
    tl.add({ id: "isolate", caption: `y = ${inside(a)}: the distance from x to ${fmt(a)}`, duration: 1.3, draw: (p) => {
      const v = scene.view;
      scene.curve((x) => Math.abs(x - a), p, C.graph);
      if (show.labels && p >= 1) scene.label(`y = ${inside(a)}`, v.x_min + (v.x_max - v.x_min) * 0.12, Math.abs(v.x_min + (v.x_max - v.x_min) * 0.12 - a), 1, C.graph, { dx: 12, dy: 0, size: 13 });
    } });
    tl.add({ id: "sign", caption: r < 0 ? `y = ${fmt(r)} sits below the V: they never meet` : `The level y = ${fmt(r)}`, duration: 1.0, draw: (p) => {
      const v = scene.view;
      scene.line(v.x_min, r, v.x_max, r, p, C.level, { width: 2.5, dash: [9, 6] });
      if (show.labels && p >= 1) scene.label(`y = ${fmt(r)}`, v.x_max, r, 1, C.level, { dx: -8, dy: -14, align: "right", size: 13 });
    } });

    if (r >= 0) {
      const ends = r === 0 ? [a] : sol.endpoints;
      tl.add({ id: "split", caption: r === 0 ? `They touch only at x = ${fmt(a)}` : `They meet at x = a ± r = ${fmt(sol.endpoints[0])} and ${fmt(sol.endpoints[1])}`, duration: 0.9, draw: (p) => {
        for (const x of ends) {
          scene.dot(x, r, p, C.meet, 6);
          if (r > 0) scene.line(x, r, x, 0, p, C.meet, { width: 2, dash: [5, 5] });
        }
      } });
    }
    const where = { eq: "on", lt: "below", le: "on or below", gt: "above", ge: "on or above" }[sol.relation];
    tl.add({ id: "set", caption: sol.case === "empty" ? "Nothing to shade: no solution" : `Where the V is ${where} the level: ${sol.set_text}`, duration: 1.2, draw: (p) => band(sol.intervals, p, C.solution) });

    if (show.probe) {
      tl.add({ id: "test", caption: `x₀ = ${fmt(x0)}: its distance |x₀ − a| = ${fmt(sol.distance)}`, duration: 1.0, draw: (p) => {
        scene.dot(x0, 0, p, C.probe, 6);
        scene.line(x0, 0, x0, sol.distance, p, C.probe, { width: 3 });
        if (p >= 1) scene.dot(x0, sol.distance, 1, C.probe, 5);
        if (show.labels && p >= 1) scene.label(`|x₀ − a| = ${fmt(sol.distance)}`, x0, sol.distance, 1, C.probe, { dx: 10, dy: -14, size: 13 });
      } });
      tl.add({ id: "test", caption: sol.satisfied ? `x₀ = ${fmt(x0)} is in the solution set` : `x₀ = ${fmt(x0)} is not in the solution set`, duration: 0.7, draw: (p) => scene.flash(x0, 0, p, C.probe) });
    }
    return tl;
  }

  // ---- Controls ----------------------------------------------------------------
  function setPlaying(playing) { el.play.textContent = playing ? "❚❚ Pause" : "▶ Play"; }
  function syncInputs() {
    for (const key of KEYS) { $(`${key}-num`).value = state[key]; $(`${key}-range`).value = state[key]; }
    el.relation.value = state.relation;
  }

  function frame(sol, { refit = false } = {}) {
    const points = [[sol.a, 0], [sol.x0, sol.distance], ...(sol.r >= 0 ? sol.endpoints.map((x) => [x, sol.r]) : [[sol.a, sol.r]])];
    const target = refit ? view.roomy(sol.window) : view.follow(scene.targetView, sol.window, points);
    if (!target) return;
    scene.moveTo(target, { onFrame: () => { if (timeline && !timeline.playing) timeline.render(); } });
  }

  function update({ fromConfig = false, refit = false } = {}) {
    if (timeline) timeline.stop();
    setPlaying(false);
    let sol;
    try {
      if (KEYS.some((k) => !Number.isFinite(state[k]))) throw new Error("Enter a number for a, r and x₀.");
      sol = fromConfig ? config.solution : solve(...KEYS.map((k) => state[k]), state.relation);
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
    PPParams.write({ ...Object.fromEntries(KEYS.map((k) => [k, state[k]])), relation: state.relation });
  }

  function readHash() {
    const values = PPParams.read(KEYS);
    const relation = new URLSearchParams(location.hash.slice(1)).get("relation");
    Object.assign(state, values);
    const known = relation in RELATIONS;
    if (known) state.relation = relation;
    return Object.keys(values).length > 0 || known;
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
  el.relation.addEventListener("change", () => { state.relation = el.relation.value; update(); });
  document.querySelectorAll("[data-preset]").forEach((button) => {
    button.addEventListener("click", () => {
      const parts = button.dataset.preset.split(",");
      KEYS.forEach((key, i) => { state[key] = Number(parts[i]); });
      state.relation = parts[3];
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
  window.addEventListener("hashchange", () => { if (readHash()) { syncInputs(); update(); } });

  renderGlossary();
  const fromHash = readHash();
  syncInputs();
  update({ fromConfig: !fromHash });
})();
