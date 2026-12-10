// SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
// SPDX-License-Identifier: GPL-3.0-or-later
//
// The strip seal designer page. It always shows the simplified model at once (model.js).
// When the page is served by app.py on this computer, "Calculate" and "Optimization" run
// the full model there and replace the numbers.
"use strict";

(() => {
  const $ = (id) => document.getElementById(id);
  const el = (tag, attrs, text) => {
    const e = document.createElement(tag);
    for (const k in attrs || {}) e.setAttribute(k, attrs[k]);
    if (text != null) e.textContent = text;
    return e;
  };
  const state = { inputs: null, result: null, full: false, busy: false, opt: null };

  function status(text, kind, progress) {
    const s = $("status");
    s.className = "status" + (kind ? " " + kind : "");
    s.textContent = text;
    if (progress) { const p = el("progress"); s.appendChild(el("br")); s.appendChild(p); }
  }
  const fail = (e) => { state.busy = false; setBusy(false); status("Error: " + (e && e.message ? e.message : e), "err"); };
  const fmt = (v, n) => (v == null || Number.isNaN(v) ? "–" : Number(v).toFixed(n == null ? 2 : n));

  // ---- inputs ---------------------------------------------------------------------------
  function buildForm() {
    const P = window.STRIP_PARAMS, d = StripModel.defaults(), form = $("inputs");
    form.textContent = "";
    for (const g of Object.keys(P.groups)) {
      const box = el("details"); if (["strip", "rollers"].includes(g)) box.open = true;
      box.appendChild(el("summary", null, P.groups[g]));
      for (const q of P.params.filter((x) => x.group === g)) {
        const row = el("div", { class: "field", id: "row-" + q.key });
        row.appendChild(el("label", { for: "in-" + q.key }, q.label));
        let inp;
        if (q.choices) {
          inp = el("select", { id: "in-" + q.key });
          for (const c of q.choices) inp.appendChild(el("option", { value: c }, c));
          inp.value = d[q.key];
        } else if (typeof q.default === "boolean") {
          inp = el("input", { id: "in-" + q.key, type: "checkbox" }); inp.checked = d[q.key];
        } else {
          inp = el("input", { id: "in-" + q.key, type: "number", min: q.min, max: q.max, step: q.step, value: d[q.key] });
        }
        inp.addEventListener("change", onChange);
        row.appendChild(inp);
        if (!q.choices) row.appendChild(el("span", { class: "unit" }, q.unit || ""));
        box.appendChild(row);
      }
      form.appendChild(box);
    }
    const R = $("ranges"); R.textContent = "";
    for (const k of StripModel.VARS) {
      const q = P.params.find((x) => x.key === k), r = StripModel.DEFAULT_RANGE[k];
      const row = el("div", { class: "range" });
      row.appendChild(el("span", null, q.label));
      row.appendChild(el("input", { type: "number", id: "lo-" + k, value: r[0], max: 0, step: q.step, "aria-label": q.label + ": lowest change" }));
      row.appendChild(el("input", { type: "number", id: "hi-" + k, value: r[1], min: 0, step: q.step, "aria-label": q.label + ": highest change" }));
      row.appendChild(el("span", { class: "unit" }, q.unit));
      R.appendChild(row);
    }
  }

  function readInputs() {
    const out = {}, d = StripModel.defaults();
    for (const q of window.STRIP_PARAMS.params) {
      const e = $("in-" + q.key);
      let v = q.choices ? e.value : typeof q.default === "boolean" ? e.checked : parseFloat(e.value);
      if (typeof v === "number") {
        if (Number.isNaN(v)) v = d[q.key];
        v = Math.min(Math.max(v, q.min), q.max);
        e.value = v;
      }
      out[q.key] = v;
      $("row-" + q.key).classList.toggle("changed", v !== d[q.key]);
    }
    return out;
  }
  function writeInputs(p) {
    for (const q of window.STRIP_PARAMS.params) {
      const e = $("in-" + q.key);
      if (typeof q.default === "boolean") e.checked = !!p[q.key]; else e.value = p[q.key];
    }
  }
  const readRanges = () => Object.fromEntries(StripModel.VARS.map((k) =>
    [k, [Math.min(0, parseFloat($("lo-" + k).value) || 0), Math.max(0, parseFloat($("hi-" + k).value) || 0)]]));

  function onChange() {
    try {
      state.inputs = readInputs();
      show(StripModel.evaluate(state.inputs));
      status(state.full ? "Simplified model shown. Press Calculate for the full model." : "Simplified model shown.", "");
    } catch (e) { fail(e); }
  }

  // ---- drawing ----------------------------------------------------------------------------
  const COL = ["#0b5cad", "#b3261e", "#5b6770", "#1c7a45"];
  function chart(box, series, o) {
    const W = 520, H = 280, m = { l: 48, r: 12, t: 10, b: 36 };
    let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
    for (const s of series) for (const [x, y] of s.pts) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
    if (o.ymin != null) y0 = Math.min(y0, o.ymin); if (o.ymax != null) y1 = Math.max(y1, o.ymax);
    const pad = 0.06 * (y1 - y0 || 1); y0 -= pad; y1 += pad;
    const X = (x) => m.l + (x - x0) / (x1 - x0) * (W - m.l - m.r), Y = (y) => H - m.b - (y - y0) / (y1 - y0) * (H - m.t - m.b);
    const ns = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(ns, "svg");
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`); svg.setAttribute("class", "chart"); svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", o.label);
    const add = (tag, at, text) => { const e = document.createElementNS(ns, tag); for (const k in at) e.setAttribute(k, at[k]); if (text != null) e.textContent = text; svg.appendChild(e); return e; };
    for (const b of o.bands || []) add("rect", { x: X(b[0]), y: m.t, width: X(b[1]) - X(b[0]), height: H - m.t - m.b, fill: "#8894a0", opacity: 0.25 });
    const ticks = (a, b, n) => { const st = Math.pow(10, Math.floor(Math.log10((b - a) / n))); const s = [1, 2, 5, 10].map((k) => k * st).find((k) => (b - a) / k <= n) || st * 10; const out = []; for (let v = Math.ceil(a / s) * s; v <= b + 1e-9; v += s) out.push(+v.toFixed(6)); return out; };
    for (const v of ticks(y0, y1, 6)) { add("line", { class: "grid", x1: m.l, x2: W - m.r, y1: Y(v), y2: Y(v) }); add("text", { x: m.l - 6, y: Y(v) + 4, "text-anchor": "end" }, String(v)); }
    for (const v of ticks(x0, x1, 8)) { add("line", { class: "grid", x1: X(v), x2: X(v), y1: m.t, y2: H - m.b }); add("text", { x: X(v), y: H - m.b + 15, "text-anchor": "middle" }, String(v)); }
    add("rect", { class: "axis", x: m.l, y: m.t, width: W - m.l - m.r, height: H - m.t - m.b });
    add("text", { x: (W + m.l) / 2, y: H - 4, "text-anchor": "middle" }, o.xlabel);
    add("text", { x: 12, y: H / 2, "text-anchor": "middle", transform: `rotate(-90 12 ${H / 2})` }, o.ylabel);
    for (const s of series) add("polyline", { fill: "none", stroke: s.colour, "stroke-width": s.thin ? 1.2 : 2.4, "stroke-dasharray": s.dash || "", points: s.pts.map(([x, y]) => `${X(x).toFixed(1)},${Y(y).toFixed(1)}`).join(" ") });
    box.textContent = ""; box.appendChild(svg);
    const key = el("div", { class: "key" });
    for (const s of series.filter((q) => q.name)) { const k = el("span"); const i = el("i", { class: s.dash ? (s.dash.length > 4 ? "dash" : "dot") : "" }); i.style.borderTopColor = s.colour; k.appendChild(i); k.appendChild(document.createTextNode(s.name)); key.appendChild(k); }
    box.appendChild(key);
  }

  function drawAcross(res) {
    const a = res.field.across, p = res.inputs, yc = p.roller_y + p.roller_len / 2;
    const at = (arr) => { let j = 0; while (j < a.y.length - 2 && a.y[j + 1] < yc) j++; const s = (yc - a.y[j]) / (a.y[j + 1] - a.y[j]); return arr[j] * (1 - s) + arr[j + 1] * s; };
    const mk = (arr) => { const ref = at(arr), half = a.y.map((y, j) => [y, arr[j] - ref]); return half.slice(1).reverse().map(([y, v]) => [-y, v]).concat(half); };
    chart($("chart-across"), [
      { name: "on the line of rollers 1 and 4", colour: COL[0], pts: mk(a.roller1) },
      { name: "on the line of rollers 2 and 3", colour: COL[1], pts: mk(a.roller2), dash: "7 4" },
      { name: "under the wiper, in front of rollers 1", colour: COL[2], pts: mk(a.wiper), dash: "2 3" },
    ], { xlabel: "across the strip, from the middle (mm)", ylabel: "height compared with the strip at the rollers (mm)",
      label: "Strip height across the width on three lines", bands: [[-p.roller_y - p.roller_len, -p.roller_y], [p.roller_y, p.roller_y + p.roller_len]], ymin: -0.2, ymax: 0.2 });
  }

  function drawAlong(res) {
    const f = res.field, p = res.inputs, yc = p.roller_y + p.roller_len / 2;
    let jr = 0; f.y.forEach((y, j) => { if (Math.abs(y - yc) < Math.abs(f.y[jr] - yc)) jr = j; });
    const line = (j) => f.x.map((x, i) => [x, f.z[i][j] - 40]);
    const tan = Math.tan(p.slope_deg * Math.PI / 180), xt = p.r1_x + (p.ceiling_z - 40.5) / tan, xb = 16 + (p.bottom_flat_z - 39.852) / tan;
    chart($("chart-along"), [
      { name: "middle of the strip", colour: COL[0], pts: line(0) },
      { name: "at the rollers", colour: COL[1], pts: line(jr), dash: "7 4" },
      { name: "carriage-top face", colour: COL[2], thin: true, pts: [[6, 0.5], [p.r1_x, 0.5], [xt, p.ceiling_z - 40], [105, p.ceiling_z - 40]] },
      { name: "carriage-bottom face", colour: COL[3], thin: true, pts: [[15, -0.4], [16, -0.148], [xb, p.bottom_flat_z - 40], [105, p.bottom_flat_z - 40]] },
    ], { xlabel: "along the travel, from the carriage end face (mm)", ylabel: "strip top above the base top (mm)", label: "Strip height along the travel" });
  }

  function draw3d(res) {
    const info = View3D.draw($("viewer"), res.field, res.inputs, { scale: +$("v-scale").value, colour: $("v-colour").value, rollers: $("v-rollers").checked });
    if (!info) return;
    View3D.legend($("v-legend"));
    $("v-lo").textContent = info.byStress ? fmt(info.lo, 0) + " MPa" : fmt(info.lo - 40, 1) + " mm";
    $("v-hi").textContent = info.byStress ? fmt(info.hi, 0) + " MPa" : fmt(info.hi - 40, 1) + " mm";
  }

  function kv(box, rows) {
    const t = el("table"), b = el("tbody");
    for (const [k, v] of rows) { const r = el("tr"); r.appendChild(el("td", null, k)); r.appendChild(el("td", { class: "num" }, v)); b.appendChild(r); }
    t.appendChild(b); box.appendChild(t);
  }

  function show(res) {
    state.result = res;
    const full = res.model.level === "full", m = res.strip;
    // checks
    const tb = $("checks").tBodies[0]; tb.textContent = "";
    for (const c of res.checks) {
      const r = el("tr");
      r.appendChild(el("td", null, c.label));
      r.appendChild(el("td", { class: "num" }, fmt(c.value, c.unit === "mm" ? 3 : 2) + (c.unit ? " " + c.unit : "")));
      r.appendChild(el("td", { class: "num" }, (c.min != null ? "at least " + c.min : "at most " + c.max) + (c.unit ? " " + c.unit : "")));
      r.appendChild(el("td", { class: c.ok ? "pass" : "fail" }, c.ok ? "✔ pass" : "✘ fail"));
      tb.appendChild(r);
    }
    let note = full ? `Full 3D model (${res.model.grid[0]} × ${res.model.grid[1]} grid).`
      : "Simplified model: interpolated between runs of the full 3D model. Treat it as a first estimate.";
    if (full && m.gap_top_at && m.gap_bottom_at) {
      const where = (at) => `${fmt(at[0], 0)} mm from the carriage end face, ${fmt(Math.abs(at[1] - 105), 0)} mm from the middle of the stage`;
      note += ` Smallest room to carriage-top: ${where(m.gap_top_at)}. Smallest room to carriage-bottom: ${where(m.gap_bottom_at)}.`;
    }
    if (!full && res.model.clamped.length) note += " Outside the fitted range for: " + res.model.clamped.join(", ") + ". The nearest fitted value is used.";
    if (!full && res.model.ignored.length) note += " The simplified model ignores these changed inputs: " + res.model.ignored.join("; ") + ". Use the full model for them.";
    $("model-note").textContent = note;
    // tiles
    const T = $("tiles"); T.textContent = "";
    const tile = (v, label) => { const d = el("div", { class: "tile" }); d.appendChild(el("b", null, v)); d.appendChild(el("span", null, label)); T.appendChild(d); };
    tile(fmt(res.inputs.pull, 0) + " N", "pull in the strip");
    tile(fmt(m.roller1_force, 0) + " / " + fmt(m.roller2_force, 0) + " N", "force on one roller 1 / roller 2");
    tile(fmt(m.bearing_load, 0) + " N", "load per roller bearing");
    tile(fmt(m.bump_roller1, 2) + " mm", "middle above the rollers, on the line of rollers 1");
    tile(fmt(m.bump_roller2, 2) + " mm", "middle above the rollers, on the line of rollers 2");
    tile(fmt(m.wiper_line_low, 2) + " mm", "lowest point below the base top, under the wiper");
    tile(fmt(m.carriage_top_force, 0) + " / " + fmt(m.carriage_bottom_force, 0) + " N", "strip presses on carriage-top / carriage-bottom");
    tile(fmt(m.stress_peak, 0) + " MPa", "highest stress");
    tile(fmt(m.fatigue_amp, 0) + " / " + fmt(m.fatigue_limit, 0) + " MPa", "fatigue amplitude / limit");
    tile(fmt(m.end_draw_in, 2) + " mm", "strip end drawn in by the carriage path");
    draw3d(res); drawAcross(res); drawAlong(res);
    // screw
    const S = $("screw"); S.textContent = "";
    const s = res.screw;
    if (!s) S.appendChild(el("p", { class: "note" }, "Not calculated."));
    else {
      const verdict = s.permanent == null ? ["Not known for this case: run the full model.", "unk"]
        : s.collapse ? ["✘ The steel next to the hole yields through before the full pull is reached. The hole deforms permanently.", "fail"]
        : s.permanent ? ["✘ The hole edge deforms permanently.", "fail"] : ["✔ The hole edge does not deform permanently (below 0.2 % permanent strain).", "pass"];
      S.appendChild(el("p", { class: verdict[1] }, verdict[0]));
      kv(S, [["Pull through the screw", fmt(s.pull, 0) + " N"],
        ["Peak contact pressure, model", fmt(s.pressure_peak, 0) + " MPa"],
        ["Peak contact pressure, Hertz formula", fmt(s.hertz_pressure, 0) + " MPa"],
        ["Yield strength (Rp0.2)", fmt(s.yield_strength, 0) + " MPa"],
        ["Largest permanent strain", fmt(s.plastic_strain_peak == null ? null : 100 * s.plastic_strain_peak, 3) + " %"],
        ["Hole longer under load", fmt(s.hole_growth_loaded_um, 1) + " µm"],
        ["Hole longer for good, after unloading", fmt(s.permanent_um, 2) + " µm"],
        ["Width of the top corner pressed flat (estimate)", fmt(s.corner_flat_mm, 2) + " mm"]]);
      S.appendChild(el("p", { class: "note" }, "Sheet model: the load is spread over the strip thickness. The 45° cone first touches the top corner of the hole edge; that corner is pressed flat over the small width above. This is a local mark, not a longer hole."
        + (!full && s.same_hole === false ? " The model numbers are for the default hole, cone and steel; only the Hertz value follows your change. Run the full model." : "")));
    }
    // wiper
    const Wp = $("wiper"); Wp.textContent = "";
    const w = res.wiper;
    if (!w) Wp.appendChild(el("p", { class: "note" }, "No wiper chosen."));
    else if (w.push_max == null) Wp.appendChild(el("p", { class: "unk" }, w.note || w.error || "Not calculated."));
    else {
      Wp.appendChild(el("p", { class: w.push_max <= 0.1 ? "pass" : "fail" }, (w.push_max <= 0.1 ? "✔ " : "✘ ") + "The wiper pushes the strip down by " + fmt(w.push_max, 3) + " mm (limit 0.1 mm)."));
      kv(Wp, [["Wiper", (w.wiper || "Felt 4 × 4 mm, firm") + ""], ["Force per wiper", fmt(w.force_per_wiper, 1) + " N"],
        ["Friction per wiper", fmt(w.friction_per_wiper, 1) + " N"],
        ["Gap under the brass scraper, smallest to largest", fmt(w.gap_brass_min, 2) + " to " + fmt(w.gap_brass_max, 2) + " mm"]]);
      Wp.appendChild(el("p", { class: "note" }, "The strip hangs low in the middle under the wiper (see the key numbers), so the wiper only touches near the edges of the slot."));
    }
  }

  function showAccuracy() {
    const a = window.STRIP_SURROGATE.accuracy, box = $("accuracy"); box.textContent = "";
    const names = { gap_top: "Room to carriage-top", gap_bottom: "Room to carriage-bottom", roller1_force: "Force on roller 1", roller2_force: "Force on roller 2",
      bearing_load: "Load per bearing", stress_peak: "Highest stress", fatigue_use: "Fatigue use", bump_roller1: "Bump at rollers 1", bump_roller2: "Dip at rollers 2",
      wiper_line_low: "Low point under the wiper", carriage_top_force: "Force on carriage-top", carriage_bottom_force: "Force on carriage-bottom", "wiper:push_max": "Wiper push-down" };
    box.appendChild(el("p", { class: "note" }, `Checked on ${a.n_tests} designs between the fitted points, for every thickness. Error as a share of the value (or of a quarter of its range, when the value is near zero). Largest height error of the 3D shape: ${a.z_max_err_mm} mm.`));
    const t = el("table"), h = el("thead"), hr = el("tr");
    for (const [x, c] of [["Result", ""], ["Average error", "num"], ["Worst error", "num"], ["Within 10 %?", ""]]) hr.appendChild(el("th", c ? { class: c } : null, x));
    h.appendChild(hr); t.appendChild(h);
    const b = el("tbody");
    for (const k of Object.keys(names)) {
      if (!a[k]) continue;
      const r = el("tr"); r.appendChild(el("td", null, names[k]));
      r.appendChild(el("td", { class: "num" }, fmt(100 * a[k].mean, 1) + " %")); r.appendChild(el("td", { class: "num" }, fmt(100 * a[k].worst, 1) + " %"));
      r.appendChild(el("td", { class: a[k].worst <= 0.1 ? "pass" : "fail" }, a[k].worst <= 0.1 ? "✔ yes" : "✘ no: first estimate only"));
      b.appendChild(r);
    }
    t.appendChild(b); box.appendChild(t);
  }

  function showOpt(o, level) {
    state.opt = o;
    $("opt-section").hidden = false;
    const box = $("opt"); box.textContent = "";
    const met = Object.keys(o.limits_not_met).length === 0;
    box.appendChild(el("p", { class: met ? "pass" : "fail" }, met ? "✔ A design that meets every limit was found."
      : "✘ No design in this range meets every limit. Best found; not met: " + Object.keys(o.limits_not_met).map((k) => ({ gap_top: "room to carriage-top", gap_bottom: "room to carriage-bottom", fatigue: "fatigue", yield: "yield", bearing: "bearing load", model: "the model found no solution" })[k] || k).join(", ") + "."));
    const t = el("table"), h = el("thead"), hr = el("tr");
    for (const [x, c] of [["", ""], ["Start", "num"], ["Optimised", "num"]]) hr.appendChild(el("th", c ? { class: c } : null, x));
    h.appendChild(hr); t.appendChild(h);
    const b = el("tbody"), s0 = o.start.strip, s1 = o.strip, i0 = state.inputs, i1 = o.inputs;
    const row = (k, a, c) => { const r = el("tr"); r.appendChild(el("td", null, k)); r.appendChild(el("td", { class: "num" }, a)); r.appendChild(el("td", { class: "num" }, c)); b.appendChild(r); };
    row("Pull (N)", fmt(i0.pull, 0), fmt(i1.pull, 0));
    row("Rollers 2 and 3 towards the carriage middle (mm)", fmt(i0.r2_dx, 2), fmt(i1.r2_dx, 2));
    row("Rollers 2 and 3 up (mm)", fmt(i0.r2_dz, 2), fmt(i1.r2_dz, 2));
    row("Load per bearing (N)", fmt(s0.bearing_load, 1), fmt(s1.bearing_load, 1));
    row("Room to carriage-top (mm)", fmt(s0.gap_top, 3), fmt(s1.gap_top, 3));
    row("Room to carriage-bottom (mm)", fmt(s0.gap_bottom, 3), fmt(s1.gap_bottom, 3));
    row("Fatigue amplitude / limit", fmt(s0.fatigue_use, 2), fmt(s1.fatigue_use, 2));
    row("Strip presses on the carriage (N)", fmt(s0.carriage_top_force + s0.carriage_bottom_force, 0), fmt(s1.carriage_top_force + s1.carriage_bottom_force, 0));
    t.appendChild(b); box.appendChild(t);
    box.appendChild(el("p", { class: "note" }, `${o.evaluations} designs tried with the ${level} model. Bounds: pull ${o.bounds.pull.join(" to ")} N, along ${o.bounds.r2_dx.join(" to ")} mm, up ${o.bounds.r2_dz.join(" to ")} mm. The CAD geometry was not checked.`));
    const use = el("button", { type: "button", class: "primary" }, "Use the optimised design");
    use.addEventListener("click", () => { writeInputs(o.inputs); onChange(); if (state.full) runFull("evaluate"); });
    box.appendChild(use);
  }

  // ---- the full model on this computer (app.py) -------------------------------------------
  function setBusy(b) { for (const id of ["btn-calc", "btn-opt", "btn-reset"]) $(id).disabled = b; }

  async function runFull(kind) {
    if (state.busy) return;
    state.busy = true; setBusy(true);
    try {
      const r = await fetch("api/run", { method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ kind, inputs: state.inputs, ranges: readRanges() }) });
      if (!r.ok) throw new Error("the local server answered " + r.status);
      const { job } = await r.json();
      for (;;) {
        await new Promise((ok) => setTimeout(ok, 700));
        const j = await (await fetch("api/job?id=" + job)).json();
        const last = j.log.length ? j.log[j.log.length - 1] : "started";
        if (j.state === "running") { status(`Full model running (${Math.round(j.seconds)} s): ${last}`, "", true); continue; }
        if (j.state === "error") throw new Error(j.error);
        if (kind === "optimise") { showOpt(j.result, "full"); status(`Optimization done in ${Math.round(j.seconds)} s (full model).`, ""); }
        else { state.design = j.result.design; show(j.result); status(`Full model done in ${Math.round(j.seconds)} s.`, ""); }
        break;
      }
      state.busy = false; setBusy(false);
    } catch (e) { fail(e); }
  }

  function calculate() {
    state.inputs = readInputs();
    if (state.full) return runFull("evaluate");
    onChange();
  }

  function optimise() {
    state.inputs = readInputs();
    if (state.full) return runFull("optimise");
    status("Optimising with the simplified model…", "", true);
    setTimeout(() => {
      try { showOpt(StripModel.optimise(state.inputs, readRanges()), "simplified"); status("Optimization done (simplified model). Confirm the result with the full model.", "warn"); $("opt-section").scrollIntoView({ behavior: "smooth" }); }
      catch (e) { fail(e); }
    }, 30);
  }

  function save() {
    try {
      const res = state.result, full = res.model.level === "full";
      const data = full && state.design ? state.design : StripModel.cadDesign(res.inputs, res);
      const a = el("a", { download: "strip-seal-design.json" });
      a.href = URL.createObjectURL(new Blob([JSON.stringify(data, null, 1)], { type: "application/json" }));
      document.body.appendChild(a); a.click(); a.remove();
    } catch (e) { fail(e); }
  }

  async function findServer() {
    if (!location.protocol.startsWith("http")) return false;
    try {
      const c = new AbortController(); setTimeout(() => c.abort(), 1500);
      const r = await fetch("api/ping", { signal: c.signal });
      return r.ok && (await r.json()).tool === "strip-seal-design";
    } catch (e) { return false; }
  }

  async function start() {
    try {
      if (!window.STRIP_PARAMS || !window.STRIP_SURROGATE || !window.StripModel) throw new Error("a data file of the page did not load (params.js, surrogate_data.js or model.js)");
      buildForm(); showAccuracy();
      $("btn-calc").addEventListener("click", calculate);
      $("btn-opt").addEventListener("click", optimise);
      $("btn-save").addEventListener("click", save);
      $("btn-reset").addEventListener("click", () => { writeInputs(StripModel.defaults()); onChange(); });
      for (const id of ["v-scale", "v-colour", "v-rollers"]) $(id).addEventListener("change", () => state.result && draw3d(state.result));
      onChange();
      state.full = await findServer();
      const mode = $("mode");
      mode.className = "badge " + (state.full ? "full" : "simple");
      mode.textContent = state.full ? "Full model on this computer" : "Simplified model";
      status(state.full ? "Simplified model shown. Press Calculate for the full model." :
        "Simplified model shown. For the full model, start start-strip-seal-design.bat (see the README) on a computer.", "");
    } catch (e) { fail(e); }
  }
  window.addEventListener("error", (e) => fail(e.error || e.message));
  start();
})();
