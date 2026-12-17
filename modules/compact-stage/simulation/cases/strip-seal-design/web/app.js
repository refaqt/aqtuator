// SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
// SPDX-License-Identifier: GPL-3.0-or-later
//
// The strip seal designer page. It always shows the simplified model at once (model.js).
// When the page is served by app.py on this computer, "Calculate" and "Optimization" run
// the full model there and replace the numbers.
"use strict";

(() => {
  const $ = (id) => document.getElementById(id);
  // carriage faces as in case.toml [settings.geometry] (CAD of 2026-12-14): carriage-bottom slope
  // height at x 16, and the end of the carriage-top slope with rollers 2/3 at their CAD place
  const BOTTOM_Z16 = 36.852, TOP_SLOPE_END = 40.5;
  const BASE_Z = 40;       // top of the base (case.toml base_top_z): the zero of every height on the page
  const el = (tag, attrs, text) => {
    const e = document.createElement(tag);
    for (const k in attrs || {}) e.setAttribute(k, attrs[k]);
    if (text != null) e.textContent = text;
    return e;
  };
  const state = { inputs: null, result: null, full: false, busy: false, opt: null, serverCheck: Promise.resolve(false), oldServer: null };

  // progress: true (a bar without a number) or {percent, stage, text, seconds_left}
  function status(text, kind, progress) {
    const s = $("status");
    s.className = "status" + (kind ? " " + kind : "");
    s.textContent = text;
    if (!progress) return;
    const box = el("div", { class: "prog" });
    if (progress === true) { box.appendChild(el("progress")); s.appendChild(box); return; }
    if (progress.opt) {
      // an optimization: no percent (nobody knows how many runs it needs), but how it converges
      const o = progress.opt, pct = Math.max(0, Math.min(100, progress.percent || 0));
      box.appendChild(el("progress", { max: 100, value: pct.toFixed(1), "aria-label": "Share of this model run done" }));
      box.appendChild(el("span", { class: "pct" }, "run " + o.run));
      box.appendChild(el("span", { class: "what" }, optLine(o) + ` This run: ${pct.toFixed(0)} % (${fmtTime(o.run_seconds)}).`));
      s.appendChild(box);
      s.appendChild(optPanel(o));
      return;
    }
    const pct = Math.max(0, Math.min(100, progress.percent || 0));
    box.appendChild(el("progress", { max: 100, value: pct.toFixed(1), "aria-label": "Share of the calculation done" }));
    box.appendChild(el("span", { class: "pct" }, pct.toFixed(0) + " %"));
    const left = progress.seconds_left == null ? "" : `, about ${fmtTime(progress.seconds_left)} left (estimate)`;
    box.appendChild(el("span", { class: "what" }, (progress.stage || "") + (progress.text ? ": " + progress.text : "") + left));
    s.appendChild(box);
  }
  const fmtTime = (s) => (s >= 90 ? Math.round(s / 60) + " min" : Math.round(s) + " s");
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
    const head = el("div", { class: "range head" });
    for (const t of ["", "down by", "up by", ""]) head.appendChild(el("span", null, t));
    R.appendChild(head);
    for (const k of StripModel.VARS) {
      const q = P.params.find((x) => x.key === k), r = StripModel.DEFAULT_RANGE[k];
      const row = el("div", { class: "range" });
      row.appendChild(el("span", null, q.label));
      row.appendChild(el("input", { type: "number", id: "lo-" + k, value: r[0], max: 0, step: q.step, "aria-label": q.label + ": down by, from the default" }));
      row.appendChild(el("input", { type: "number", id: "hi-" + k, value: r[1], min: 0, step: q.step, "aria-label": q.label + ": up by, from the default" }));
      row.appendChild(el("span", { class: "unit" }, q.unit));
      R.appendChild(row);
      R.appendChild(el("div", { class: "range-abs", id: "abs-" + k }));
    }
    R.addEventListener("input", showRanges);
    showRanges();
  }

  // Under each range row: the values the search uses (default + change, inside the limits of the
  // input, as optimize.search_bounds). A low change above 0 or a high change below 0 is read as 0.
  function showRanges() {
    const d = StripModel.defaults(), fmt = (v, q) => +v.toFixed(Math.max(0, -Math.floor(Math.log10(q.step || 1))));
    for (const k of StripModel.VARS) {
      const q = window.STRIP_PARAMS.params.find((x) => x.key === k), box = $("abs-" + k);
      const lo = parseFloat($("lo-" + k).value) || 0, hi = parseFloat($("hi-" + k).value) || 0;
      const a = Math.max(d[k] + Math.min(0, lo), q.min), b = Math.min(d[k] + Math.max(0, hi), q.max);
      let t = `Search range: ${fmt(a, q)} to ${fmt(b, q)} ${q.unit} (default ${fmt(d[k], q)} ${q.unit}).`;
      const bad = [];
      if (lo > 0) bad.push(`"down by" ${lo} is read as 0`);
      if (hi < 0) bad.push(`"up by" ${hi} is read as 0`);
      if (bad.length) t += " " + bad.join(", ") + ": type a change from the default, not a value.";
      box.textContent = t;
      box.classList.toggle("err", bad.length > 0);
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

  // Height above the base top, the zero of the wiper figure. The line of rollers 2 and 3 lies
  // about 11 mm higher: it is drawn lower, by the strip height at its rollers (said in its name).
  function drawAcross(res) {
    const a = res.field.across, p = res.inputs, yc = p.roller_y + p.roller_len / 2;
    const at = (arr) => { let j = 0; while (j < a.y.length - 2 && a.y[j + 1] < yc) j++; const s = (yc - a.y[j]) / (a.y[j + 1] - a.y[j]); return arr[j] * (1 - s) + arr[j + 1] * s; };
    const mk = (arr, ref) => { const half = a.y.map((y, j) => [y, arr[j] - ref]); return half.slice(1).reverse().map(([y, v]) => [-y, v]).concat(half); };
    const low2 = at(a.roller2) - BASE_Z, xw = res.strip.wiper_line_x == null ? 2.6 : res.strip.wiper_line_x;
    const half = a.y[a.y.length - 1];
    chart($("chart-across"), [
      { name: "on the line of rollers 1 and 4", colour: COL[0], pts: mk(a.roller1, BASE_Z) },
      { name: `on the line of rollers 2 and 3, drawn ${fmt(low2, 2)} mm lower`, colour: COL[1], pts: mk(a.roller2, BASE_Z + low2), dash: "7 4" },
      { name: `under the wiper, ${fmt(xw, 1)} mm from the carriage end face`, colour: COL[2], pts: mk(a.wiper, BASE_Z), dash: "2 3" },
      { name: "base top", colour: COL[3], thin: true, pts: [[-half, 0], [half, 0]] },
    ], { xlabel: "across the strip, from the middle (mm)", ylabel: "strip top above the base top (mm)",
      label: "Strip height above the base top, across the width, on three lines", bands: [[-p.roller_y - p.roller_len, -p.roller_y], [p.roller_y, p.roller_y + p.roller_len]]
        .concat(p.r1_middle || p.r2_middle ? [[-p.roller_len / 2, p.roller_len / 2]] : []), ymin: -0.2, ymax: 0.2 });
  }

  function drawAlong(res) {
    const f = res.field, p = res.inputs, yc = p.roller_y + p.roller_len / 2;
    let jr = 0; f.y.forEach((y, j) => { if (Math.abs(y - yc) < Math.abs(f.y[jr] - yc)) jr = j; });
    const line = (j) => f.x.map((x, i) => [x, f.z[i][j] - 40]);
    const tan = Math.tan(p.slope_deg * Math.PI / 180), xb = 16 + (p.bottom_flat_z - BOTTOM_Z16) / tan;
    // carriage-top: the slope ends at TOP_SLOPE_END (moves with rollers 2/3) with a step up to the ceiling
    const xe = Math.min(TOP_SLOPE_END + p.r2_dx, p.r1_x + (p.ceiling_z - 40.5) / tan), ze = 0.5 + tan * (xe - p.r1_x);
    chart($("chart-along"), [
      { name: "middle of the strip", colour: COL[0], pts: line(0) },
      { name: "at the rollers", colour: COL[1], pts: line(jr), dash: "7 4" },
      { name: "carriage-top face", colour: COL[2], thin: true, pts: [[6, 0.5], [p.r1_x, 0.5], [xe, ze], [xe, p.ceiling_z - 40], [105, p.ceiling_z - 40]] },
      { name: "carriage-bottom face", colour: COL[3], thin: true, pts: [[15, BOTTOM_Z16 - tan - 40], [16, BOTTOM_Z16 - 40], [xb, p.bottom_flat_z - 40], [105, p.bottom_flat_z - 40]] },
    ], { xlabel: "along the travel, from the carriage end face (mm)", ylabel: "strip top above the base top (mm)", label: "Strip height along the travel" });
  }

  // the pull the magnets must give along the strip edge (full model with the edge hold)
  function drawHold(res) {
    const hd = res.field.hold, m = res.strip, ok = !!(hd && hd.held && hd.x);
    $("hold-box").hidden = !ok;
    if (!ok) return;
    const pts = hd.x.map((x, i) => [x, hd.n_per_mm[i]]);
    const x0 = hd.x[0], x1 = hd.x[hd.x.length - 1];
    chart($("chart-hold"), [
      { name: "pull needed to hold the edge, one edge", colour: COL[0], pts },
      { name: `what the magnet strip gives, ${fmt(hd.estimate_n_per_mm, 3)} N per mm (${fmt(res.inputs.magnet_pull, 1)} N/cm² on 3 mm)`, colour: COL[1], pts: [[x0, hd.estimate_n_per_mm], [x1, hd.estimate_n_per_mm]], dash: "7 4" },
    ], { xlabel: "along the travel, from the carriage end face (mm; negative: in front of the carriage)", ylabel: "pull per mm of strip (N/mm)",
      label: "Pull the magnets must give to hold the strip edge, along the strip", ymin: 0 });
    $("hold-note").textContent = `From the end clamp to the carriage end face: under the carriage the strip edge is not held, and it must not touch the base. Highest value: ${fmt(m.edge_hold_line, 3)} N per mm, ` +
      (Math.abs(m.edge_hold_at) < 0.5 ? "at the carriage end face" : `${fmt(-m.edge_hold_at, 0)} mm in front of the carriage end face`) + `. In total ${fmt(m.edge_hold_force, 0)} N for one edge at one carriage end. ` +
      (hd.estimate_n_per_mm > 0 ? `That is ${fmt(m.edge_hold_line / hd.estimate_n_per_mm, 1)} times what the magnet strip gives (limit: 1). ` : "") +
      "The magnet pull is the value of 2026-12-15 (1.5 N/cm²); no data sheet of the magnet strip is in the repository.";
  }

  const kOf = () => Math.max(1, Math.round(Math.pow(200, +$("v-k").value / 100)));
  function draw3d(res) {
    const k = kOf();
    $("v-kout").textContent = k + " times larger";
    let colour = $("v-colour").value;
    const wv = res.wiper && res.wiper.view;
    const notes = [];
    if (colour === "stress" && !res.field.stress) { colour = "rel"; notes.push("The simplified model has no stress field: the colour shows the height compared with the reference line."); }
    if (colour === "wiper" && !wv) { colour = "rel"; notes.push("The push-down by the wiper needs the full model: the colour shows the height compared with the reference line."); }
    const info = View3D.draw($("viewer"), res.field, res.inputs, { k, colour, rollers: $("v-rollers").checked, wiper: wv }, res.strip);
    // the size of the relative height, so the reader knows what is enlarged
    const ref = View3D.reference(res.field, res.inputs);
    let rmin = Infinity, rmax = -Infinity;
    res.field.z.forEach((row, i) => row.forEach((z) => { rmin = Math.min(rmin, z - ref[i]); rmax = Math.max(rmax, z - ref[i]); }));
    notes.unshift(`Height compared with the reference line: from ${fmt(rmin, 2)} to ${fmt(rmax, 2)} mm.`);
    const hd = res.field.hold;
    if (hd && hd.held) notes.push(`Magenta: the magnet strips where the model holds the strip edge, from the end clamp (${fmt(-hd.x_from, 0)} mm in front of the carriage; the view starts at 40 mm) to the carriage end face. The held edge lies on them.`);
    else if (hd) notes.push("The strip edge is not held on the magnet strips in this run (switched off under Model).");
    else notes.push("This view is from the simplified model, which has no edge hold: the strip edge may lift off the magnet strips here. Press Calculate on the PC for the full model.");
    $("v-note").textContent = notes.join(" ");
    if (!info) return;
    View3D.legend($("v-legend"));
    const unit = { stress: [0, " MPa"], wiper: [3, " mm"], rel: [2, " mm"], height: [1, " mm"] }[info.colour];
    const off = info.colour === "height" ? 40 : 0;
    $("v-lo").textContent = fmt(info.lo - off, unit[0]) + unit[1];
    $("v-hi").textContent = fmt(info.hi - off, unit[0]) + unit[1];
  }

  // ---- side view with the force arrows (as the old strip seal designer) ------------------
  function lineAt(f, y) {            // strip top on the lattice line nearest to y (quarter), x 0..105
    const ref = View3D.refLine(f, y);
    return f.x.map((x, i) => [x, ref[i] - 40]);
  }
  function rollerForce(res, k) {     // force of the strip on one sleeve of roller k (1 or 2): [fx, fz], and if estimated
    const m = res.strip, v = m["roller" + k + "_vec"];
    if (v) return { f: v, est: false };
    const p = res.inputs, r = p.roller_d / 2, xc = k === 1 ? p.r1_x : 49.0 + p.r2_dx;
    const line = lineAt(res.field, p.roller_y + p.roller_len / 2);
    const zAt = (x) => { let i = 0; while (i < line.length - 2 && line[i + 1][0] < x) i++; const s = (x - line[i][0]) / (line[i + 1][0] - line[i][0]); return line[i][1] * (1 - s) + line[i + 1][1] * s; };
    const tan = (x) => { const d = 0.5; const a = [2 * d, zAt(x + d) - zAt(x - d)], n = Math.hypot(...a); return [a[0] / n, a[1] / n]; };
    const tin = tan(xc - r - 2.5), tout = tan(xc + r + 2.5);
    const d = [tout[0] - tin[0], tout[1] - tin[1]], n = Math.hypot(...d) || 1, F = m["roller" + k + "_force"];
    return { f: [F * d[0] / n, F * d[1] / n], est: true };
  }
  function drawSide(res) {
    const p = res.inputs, ve = +$("s-scale").value, R = p.roller_d / 2, xm = 105;
    const xL = -25, xR = 2 * xm + 25, zT = Math.max(p.ceiling_z - 40 + 3, 15), zB = -3;
    const W = 1000, sx = W / (xR - xL), H = (zT - zB) * sx * ve + 150;    // room below for the arrows of rollers 2 and 3
    const X = (x) => (x - xL) * sx, Z = (z) => 20 + (zT - z) * sx * ve;
    const ns = "http://www.w3.org/2000/svg", svg = document.createElementNS(ns, "svg");
    svg.setAttribute("viewBox", `0 0 ${W} ${H.toFixed(0)}`); svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", "Side view of the strip between the carriage halves, with the rollers and the forces on them");
    const add = (tag, at, text) => { const e = document.createElementNS(ns, tag); for (const k in at) e.setAttribute(k, at[k]); if (text != null) e.textContent = text; svg.appendChild(e); return e; };
    const defs = add("defs", {}), mk = document.createElementNS(ns, "marker");
    for (const [k, v] of Object.entries({ id: "arrF", viewBox: "0 0 10 10", refX: 9, refY: 5, markerWidth: 7, markerHeight: 7, orient: "auto-start-reverse" })) mk.setAttribute(k, v);
    const tip = document.createElementNS(ns, "path"); tip.setAttribute("d", "M0,0 L10,5 L0,10 z"); tip.setAttribute("fill", "#c4541a"); mk.appendChild(tip); defs.appendChild(mk);
    const mirror = (pts) => pts.concat(pts.slice().reverse().map(([x, z]) => [2 * xm - x, z]));
    const path = (pts) => pts.map(([x, z], i) => `${i ? "L" : "M"}${X(x).toFixed(1)},${Z(z).toFixed(1)}`).join("");
    // base top
    add("rect", { x: 0, y: Z(0), width: W, height: Z(zB) - Z(0), fill: "#8894a0", opacity: 0.25 });
    add("text", { x: 6, y: Z(0) + 14 }, "base");
    // carriage-top (filled above its underside) and carriage-bottom (filled below its top face)
    const tan = Math.tan(p.slope_deg * Math.PI / 180), xb = 16 + (p.bottom_flat_z - BOTTOM_Z16) / tan;
    // carriage-top: the slope ends at TOP_SLOPE_END (moves with rollers 2/3) with a step up to the ceiling
    const xe = Math.min(TOP_SLOPE_END + p.r2_dx, p.r1_x + (p.ceiling_z - 40.5) / tan), ze = 0.5 + tan * (xe - p.r1_x);
    const top = mirror([[6, 0.5], [p.r1_x, 0.5], [xe, ze], [xe, p.ceiling_z - 40], [xm, p.ceiling_z - 40]]);
    add("path", { d: path(top) + `L${X(204)},${Z(zT)}L${X(6)},${Z(zT)}Z`, fill: "#5b6770", opacity: 0.28, stroke: "#5b6770", "stroke-width": 1.2 });
    add("text", { x: X(xm), y: Z(zT) + 14, "text-anchor": "middle" }, "carriage-top");
    const bot = mirror([[15, BOTTOM_Z16 - tan - 40], [16, BOTTOM_Z16 - 40], [xb, p.bottom_flat_z - 40], [xm, p.bottom_flat_z - 40]]);
    add("path", { d: path(bot) + "Z", fill: "#1c7a45", opacity: 0.22, stroke: "#1c7a45", "stroke-width": 1.2 });
    add("text", { x: X(xm), y: Z(p.bottom_flat_z - 40) + 16, "text-anchor": "middle" }, "carriage-bottom");
    // the strip: at the roller line and in the middle of the stage
    const yc = p.roller_y + p.roller_len / 2;
    const atRoll = mirror(lineAt(res.field, yc)), atMid = mirror(lineAt(res.field, 0));
    add("path", { d: path(atRoll), fill: "none", stroke: "#0b5cad", "stroke-width": 2.4 });
    add("path", { d: path(atMid), fill: "none", stroke: "#b3261e", "stroke-width": 1.6, "stroke-dasharray": "6 4" });
    // rollers
    const x2 = 49.0 + p.r2_dx, z1 = p.r1_bottom + R, z2 = 51.5 - 40 + p.r2_dz - R;
    const rollers = [[p.r1_x, z1, 1, 1], [x2, z2, 2, 2], [2 * xm - x2, z2, 3, 2], [2 * xm - p.r1_x, z1, 4, 1]];
    for (const [x, z, n] of rollers) {
      add("ellipse", { cx: X(x), cy: Z(z), rx: R * sx, ry: R * sx * ve, fill: n % 3 === 1 ? "#3b4a5a" : "#8a5a2b", opacity: 0.75, stroke: "#222", "stroke-width": 1 });
      add("text", { x: X(x), y: Z(z) + 4, "text-anchor": "middle", fill: "#fff", "font-weight": 600 }, String(n));
    }
    // force of the strip on each roller (per sleeve), drawn in the stretched picture
    const fs = [rollerForce(res, 1), rollerForce(res, 2)];
    const fmax = Math.max(...fs.map((q) => Math.hypot(...q.f)), 1e-9);
    for (const [x, z, n, k] of rollers) {
      const q = fs[k - 1], fx = n > 2 ? -q.f[0] : q.f[0], fz = q.f[1], F = Math.hypot(fx, fz);
      if (F < 0.05) continue;
      let dx = fx, dy = -fz * ve; const nn = Math.hypot(dx, dy); dx /= nn; dy /= nn;
      // the arrow starts on the roller surface (an ellipse, because the heights are stretched)
      const rx = R * sx, ry = R * sx * ve, r0 = 1 / Math.hypot(dx / rx, dy / ry);
      const len = 30 + 40 * Math.sqrt(F / fmax), x0 = X(x) + dx * r0, y0 = Z(z) + dy * r0;
      add("line", { x1: x0, y1: y0, x2: x0 + dx * len, y2: y0 + dy * len, stroke: "#c4541a", "stroke-width": 2.5, "marker-end": "url(#arrF)" });
      // the label: size, then the angle to the vertical (the true one, not the stretched one)
      const ang = Math.atan2(Math.abs(fx), Math.abs(fz)) * 180 / Math.PI;
      const side = fx === 0 ? "" : ((fx > 0) === (n <= 2) ? ", to the middle" : ", to the end");
      // labels of rollers 1 and 4 run towards the middle, of rollers 2 and 3 towards the ends
      const left = n === 1 || n === 3, tx = x0 + dx * (len + 4) + (left ? 6 : -6), ty = y0 + dy * (len + 4) + (dy > 0 ? 12 : -18);
      const t = add("text", { x: tx, y: ty, "text-anchor": left ? "start" : "end", fill: "#c4541a", "font-weight": 600 });
      const l1 = document.createElementNS(ns, "tspan"); l1.setAttribute("x", tx); l1.textContent = `F${n} ${fmt(F, 0)} N${q.est ? " (estimate)" : ""}`;
      const l2 = document.createElementNS(ns, "tspan"); l2.setAttribute("x", tx); l2.setAttribute("dy", "15"); l2.setAttribute("font-weight", "400");
      l2.textContent = `${fz >= 0 ? "up" : "down"}, ${fmt(ang, 0)}° from the vertical${side}`;
      t.appendChild(l1); t.appendChild(l2);
    }
    // key
    const ky = H - 10;
    add("line", { x1: 10, x2: 40, y1: ky - 4, y2: ky - 4, stroke: "#0b5cad", "stroke-width": 2.4 }); add("text", { x: 46, y: ky }, "strip on the roller line");
    add("line", { x1: 230, x2: 260, y1: ky - 4, y2: ky - 4, stroke: "#b3261e", "stroke-width": 1.6, "stroke-dasharray": "6 4" }); add("text", { x: 266, y: ky }, "strip in the middle of the stage");
    add("line", { x1: 520, x2: 550, y1: ky - 4, y2: ky - 4, stroke: "#c4541a", "stroke-width": 2.5, "marker-end": "url(#arrF)" }); add("text", { x: 556, y: ky }, "force of the strip on one roller sleeve");
    $("side").textContent = ""; $("side").appendChild(svg);
    const m = res.strip;
    $("side-note").textContent = `One carriage, seen from the side, heights drawn ${ve} times larger (the arrows follow the stretched picture; the angle in the label is the true one). ` +
      `Each roller line has two sleeves, one at each strip edge: the force is for one sleeve, and each sleeve turns on two bearings. ` +
      (p.r1_middle ? `Rollers 1 and 4 also have a middle sleeve, behind roller 1 in this view: the strip presses on it with ${fmt(m.roller1m_force, 0)} N` +
        (m.roller1m_vec ? `, ${fmt(Math.atan2(Math.abs(m.roller1m_vec[0]), Math.abs(m.roller1m_vec[1])) * 180 / Math.PI, 0)}° from the vertical. ` : ". ") : "") +
      (p.r2_middle ? `Rollers 2 and 3 also have a middle sleeve, behind roller 2 in this view: the strip presses on it with ${fmt(m.roller2m_force, 0)} N` +
        (m.roller2m_vec ? `, ${fmt(Math.atan2(Math.abs(m.roller2m_vec[0]), Math.abs(m.roller2m_vec[1])) * 180 / Math.PI, 0)}° from the vertical. ` : ". ") : "") +
      (fs[0].est ? "Simplified model: the force size comes from the grid of runs; its direction is half-way between the strip directions on both sides of the roller (an estimate). " : "") +
      `The strip presses on carriage-top with ${fmt(m.carriage_top_force, 0)} N and on carriage-bottom with ${fmt(m.carriage_bottom_force, 0)} N (whole carriage).`;
  }

  // ---- preload bolt slot in 3D -----------------------------------------------------------------
  function drawHole(res) {
    const v = res.screw3d && res.screw3d.view;
    $("hole-box").hidden = !v;
    if (!v) return;
    const st = $("h-load").getAttribute("aria-pressed") === "true" ? "load" : "unload";
    const k = +$("h-k").value;
    $("h-kout").textContent = k === 1 ? "at true scale" : k + " times larger";
    const info = HoleView.draw($("hole-viewer"), v, { state: st, colour: $("h-colour").value, k });
    if (!info) return;
    Viewer.legend($("h-legend"));
    const pe = $("h-colour").value === "peeq";
    $("h-lo").textContent = fmt(info.lo, pe ? 2 : 0) + (pe ? " %" : " MPa");
    $("h-hi").textContent = fmt(info.hi, pe ? 2 : 0) + (pe ? " %" : " MPa");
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
    if (!full && res.model.ignored.length) note += " The simplified model does not know these inputs as they are set: " + res.model.ignored.join("; ") + ". Use the full model for them.";
    if (full && m.edge_hold) {
      note += ` The strip edge is held on the magnet strips from the end clamp to the carriage end face. For this the magnets must pull with up to ${fmt(m.edge_hold_line, 3)} N per mm of strip length` +
        ` (${fmt(m.edge_hold_force, 0)} N for one edge at one carriage end). The magnet strip gives ${fmt(m.magnet_line_estimate, 3)} N per mm (${fmt(res.inputs.magnet_pull, 1)} N/cm² on 3 mm, no data sheet)` +
        (m.magnet_line_estimate > 0 ? `, so the hold needs ${fmt(m.edge_hold_line / m.magnet_line_estimate, 1)} times what it gives.` : ".") +
        " Switch the hold off under Model to see how far the edge lifts without it.";
    } else if (full && m.edge_lift != null) note += ` The strip edge is not held: it lifts up to ${fmt(m.edge_lift, 3)} mm off the base in front of the carriage.`;
    if (full && m.edge_gap_inside != null) note += ` Under the carriage the strip edge is ${fmt(m.edge_gap_inside, 3)} mm above the base at the lowest place, ${fmt(m.edge_gap_inside_at, 1)} mm from the carriage end face (0 or less: it touches the magnet strips).`;
    else if (!full && res.inputs.edge_hold) note += " The simplified model has no edge hold: it does not hold the strip edge on the magnet strips and does not give the pull the magnets must give. The full model does (Calculate on the PC).";
    if (!full && res.bolt_travel) note += " The bolt travel is rough here: the stored runs are of an older design without the edge hold, and give less than the full model (default design on 2026-12-17: 0.041 mm here, 0.071 mm in the full model).";
    if (res.optimised) note = "Optimised design (the inputs on the left are still the start design; press \"Use the optimised design\" to load them). " + note;
    $("model-note").textContent = note;
    // tiles
    const T = $("tiles"); T.textContent = "";
    const tile = (v, label) => { const d = el("div", { class: "tile" }); d.appendChild(el("b", null, v)); d.appendChild(el("span", null, label)); T.appendChild(d); };
    tile(fmt(res.inputs.pull, 0) + " N", "pull in the strip");
    tile(fmt(m.roller1_force, 0) + " / " + fmt(m.roller2_force, 0) + " N", "force on one roller 1 / roller 2");
    if (res.inputs.r1_middle) tile(fmt(m.roller1m_force, 0) + " N", "force on the middle roller of rollers 1 and 4");
    if (res.inputs.r2_middle && m.roller2m_force != null) tile(fmt(m.roller2m_force, 0) + " N", "force on the middle roller of rollers 2 and 3");
    tile(fmt(m.bearing_load, 0) + " N", "load per roller bearing");
    tile(fmt(m.bump_roller1, 2) + " mm", "middle above the rollers, on the line of rollers 1");
    if (res.inputs.r1_middle && m.bump_roller1_max != null) tile(fmt(m.bump_roller1_max, 2) + " mm", "highest point between the middle and an edge roller, on the line of rollers 1");
    tile(fmt(m.bump_roller2, 2) + " mm", "middle above the rollers, on the line of rollers 2");
    tile(fmt(m.wiper_line_low, 2) + " mm", "lowest point below the base top, under the wiper");
    tile(fmt(m.carriage_top_force, 0) + " / " + fmt(m.carriage_bottom_force, 0) + " N", "strip presses on carriage-top / carriage-bottom");
    tile(fmt(m.stress_peak, 0) + " MPa", "highest stress" + (m.stress_peak_at ? `, ${fmt(m.stress_peak_at[0], 1)} mm from the carriage end face, ${fmt(m.stress_peak_at[1] - 105 - res.inputs.roller_y, 1)} mm from the inner sleeve end` : ""));
    if (m.stress_sleeve_end != null) tile(fmt(m.stress_sleeve_end, 0) + " / " + fmt(m.stress_elsewhere, 0) + " MPa", "highest stress within 1 mm of a sleeve end / elsewhere");
    tile(fmt(m.fatigue_amp, 0) + " / " + fmt(m.fatigue_limit, 0) + " MPa", "fatigue amplitude / limit");
    tile(fmt(m.end_draw_in, 2) + " mm", "each strip end drawn in by the carriage path, from the flat strip (mostly when it is laid in)");
    const bt = res.bolt_travel;
    if (bt && !bt.error) {
      tile(fmt(bt.travel, 3) + " mm" + (bt.method === "simplified" ? " (rough)" : ""),
        `bolt travel at each strip end, 0 to ${fmt(bt.pull, 0)} N (both ends ${fmt(bt.travel_both, 3)} mm; one bolt gives ${fmt(bt.stroke, 2)} mm)`);
    } else if (bt && bt.error) tile("not calculated", "bolt travel from 0 N to the set pull: " + bt.error);
    else if (res.optimised) tile("after Calculate", "bolt travel from 0 N to the set pull (the optimization runs the strip only)");
    if (m.edge_hold) {
      tile(fmt(m.edge_hold_line, 3) + " N per mm", `pull the magnets must give to hold the strip edge, at the worst place in front of the carriage (the magnet strip gives ${fmt(m.magnet_line_estimate, 3)} N per mm)`);
      tile(fmt(m.edge_hold_force, 0) + " N", "pull the magnets must give in total, one strip edge at one carriage end");
    } else if (m.edge_lift != null) tile(fmt(m.edge_lift, 3) + " mm", "strip edge lifts off the base, in front of the carriage (edge not held)");
    if (m.edge_gap_inside != null) tile(fmt(m.edge_gap_inside, 3) + " mm", "strip edge above the base under the carriage, lowest place (0 or less: it touches)");
    else if (res.inputs.edge_hold) tile("full model only", "pull the magnets must give to hold the strip edge");
    draw3d(res); drawHold(res); drawAcross(res); drawAlong(res); drawSide(res);
    // preload bolt
    const S = $("screw"); S.textContent = "";
    const s = res.screw && !res.screw.error ? res.screw : null, s3 = res.screw3d && !res.screw3d.error ? res.screw3d : null;
    if (s3) {
      const verdict = s3.collapse ? ["✘ 3D model: the steel at the slot yields through before the full pull is reached. The slot deforms permanently.", "fail"]
        : s3.permanent ? ["✘ 3D model: the strip at the slot deforms permanently (more than 0.2 % permanent strain).", "fail"]
        : ["✔ 3D model: the strip at the slot does not deform permanently (below 0.2 % permanent strain).", "pass"];
      S.appendChild(el("p", { class: verdict[1] }, verdict[0]));
      if (s3.stored) {
        const i = s3.stored_inputs;
        S.appendChild(el("p", { class: s3.same_inputs ? "note" : "unk" }, "Stored 3D run of the default design (" +
          `${fmt(i.t, 2)} mm strip, ${fmt(i.pull, 0)} N, bolt turned ${fmt(i.bolt_turn, 0)}° from mid-stroke). ` +
          (s3.same_inputs ? "The page cannot run the 3D model; your inputs are the same as this run."
            : "Your inputs differ from this run: these 3D numbers and the view are NOT for your inputs. Run the full model on a PC (start-strip-seal-design.bat).")));
      }
      S.appendChild(el("h3", null, "3D model"));
      kv(S, [["Pull through the bolt head", fmt(s3.pull, 0) + " N"],
        ["Bolt turned from mid-stroke", fmt(s3.bolt_turn, 0) + "°"],
        ["Highest stress under load (von Mises)", fmt(s3.von_mises_peak, 0) + " MPa"],
        ["Yield strength (Rp0.2)", fmt(s3.yield_strength, 0) + " MPa"],
        ["Largest permanent strain", fmt(s3.plastic_strain_peak == null ? null : 100 * s3.plastic_strain_peak, 2) + " %"],
        ["Slot longer under load", fmt(s3.hole_growth_loaded_um, 0) + " µm"],
        ["Slot longer for good, after unloading", fmt(s3.permanent_um, 0) + " µm"],
        ["Slot edge at the head lifted, under load", fmt(s3.edge_up_loaded_um, 0) + " µm"],
        ["… and for good, after unloading", fmt(s3.edge_up_permanent_um, 0) + " µm"],
        ["The head touches the slot side over", fmt(s3.contact_length_mm, 2) + " mm"]]);
      S.appendChild(el("p", { class: "note" }, "The strip slopes about 20° where it meets the head, so the upright head pushes on its lower corner and lifts the slot edge. Inside the counterbore round the bolt the strip has no support from below (brown lines in the view)."
        + (s3.cbore_r ? ` The counterbore edge is ${fmt(s3.cbore_r, 2)} mm from the screw axis.` : "")));
    } else if (res.screw3d && res.screw3d.error) S.appendChild(el("p", { class: "unk" }, "The 3D model of the bolt slot was not calculated: " + res.screw3d.error));
    else if (full && res.optimised) S.appendChild(el("p", { class: "note" }, "The optimization runs the strip only. Press \"Use the optimised design\" to calculate the preload bolt and the wiper of this design."));
    else if (full) S.appendChild(el("p", { class: "unk" }, "The 3D model of the bolt slot was not calculated (Gmsh or CalculiX missing?)."));
    else S.appendChild(el("p", { class: "note" }, "The 3D model of the bolt slot needs the full model on a PC (start-strip-seal-design.bat)."));
    if (s) {
      S.appendChild(el("h3", null, "Sheet model (2D, the load spread over the thickness)"));
      kv(S, [["Peak contact pressure, model", fmt(s.pressure_peak, 0) + " MPa"],
        ["Peak contact pressure, Hertz formula", fmt(s.hertz_pressure, 0) + " MPa"],
        ["Largest permanent strain", fmt(s.plastic_strain_peak == null ? null : 100 * s.plastic_strain_peak, 3) + " %"],
        ["Slot longer for good, after unloading", fmt(s.permanent_um, 2) + " µm"]]);
      S.appendChild(el("p", { class: "note" }, "The sheet model has no slope and no free span over the counterbore. It checks the contact pressure against the Hertz formula for a cylinder on a flat edge."
        + (!full && s.same_hole === false ? " The model numbers are for the default bolt, turn and steel; only the Hertz value follows your change. Run the full model." : "")));
    } else if (res.screw && res.screw.error) S.appendChild(el("p", { class: "unk" }, "The sheet model of the bolt slot was not calculated: " + res.screw.error));
    drawHole(res);
    drawWiper(res);
  }

  // ---- wiper: what the old wiper page showed ------------------------------------------
  let wiperAll = false;
  function drawWiper(res) {
    const Wp = $("wiper"); Wp.textContent = "";
    const w = res.wiper;
    if (!w) { Wp.appendChild(el("p", { class: "note" }, "No wiper chosen.")); return; }
    if (w.push_max == null) { Wp.appendChild(el("p", { class: "unk" }, w.note || w.error || "Not calculated.")); return; }
    const lim = w.limit || 0.1, worst = (w.jobs || []).filter((j) => j.push_max != null).sort((a, b) => b.push_max - a.push_max)[0];
    const extra = worst && worst.beyond_reach;
    Wp.appendChild(el("p", { class: w.push_max > lim ? "fail" : extra ? "unk" : "pass" }, (w.push_max > lim ? "✘ " : extra ? "⚠ " : "✔ ") +
      `The wiper pushes the strip down by ${fmt(w.push_max, 3)} mm (limit ${lim} mm)` + (extra ? ", but the wiper model had to be extended: not confirmed." : ".")));
    const cards = el("div", { class: "tiles" });
    const card = (v, label) => { const d = el("div", { class: "tile" }); d.appendChild(el("b", null, v)); d.appendChild(el("span", null, label)); cards.appendChild(d); };
    card(fmt(w.push_max, 3) + " mm", "largest push-down");
    if (w.push_max_y != null) card(fmt(Math.abs(w.push_max_y - 105), 0) + " mm", "where: from the middle of the stage");
    card(fmt(w.force_per_wiper, 1) + " N", "force per wiper");
    card(fmt(w.friction_per_wiper, 1) + " N", "friction per wiper");
    card(w.touch_y ? fmt(Math.abs(w.touch_y[0] - 105), 0) + " mm" : "no", "touches from this far from the middle to the edge");
    card(fmt(w.gap_brass_min, 2) + " to " + fmt(w.gap_brass_max, 2) + " mm", "gap under the brass scraper");
    Wp.appendChild(cards);
    Wp.appendChild(el("p", { class: "note" }, `${w.wiper || "Wiper"}${w.material ? ", " + w.material : ""}; press-in ${fmt(w.press, 2)} mm` + (w.mu != null ? `, friction ${w.mu}` : "") + "."));
    const F = w.figures;
    if (!F) { Wp.appendChild(el("p", { class: "note" }, "The figures of the wiper need the full model on a PC.")); return; }
    const bar = el("div", { class: "viewbar" });
    const seg = el("span", { class: "seg", role: "group", "aria-label": "Lines in the figure" });
    const b1 = el("button", { type: "button", "aria-pressed": String(!wiperAll) }, "Worst direction");
    const b2 = el("button", { type: "button", "aria-pressed": String(wiperAll) }, "Every direction");
    b1.addEventListener("click", () => { wiperAll = false; drawWiper(res); });
    b2.addEventListener("click", () => { wiperAll = true; drawWiper(res); });
    seg.appendChild(b1); seg.appendChild(b2); bar.appendChild(seg);
    const save = el("button", { type: "button" }, "Save figure (SVG)");
    save.addEventListener("click", () => download("strip-cross-section.svg", wiperAll ? F.cross_all : F.cross, "image/svg+xml"));
    bar.appendChild(save);
    Wp.appendChild(bar);
    const box = el("div", { class: "svgbox" }); box.innerHTML = wiperAll ? F.cross_all : F.cross; Wp.appendChild(box);
    // each direction of travel
    const t = el("table"), h = el("thead"), hr = el("tr");
    const r1 = (w.jobs || []).some((j) => j.roller1_n != null);       // only some wiper runs give it
    for (const [x, c] of [["Strip moves", ""], ["Push-down (mm)", "num"], ["Force per wiper (N)", "num"], ["Friction (N)", "num"]].concat(r1 ? [["Roller 1, half (N)", "num"]] : [], [["Note", ""]])) hr.appendChild(el("th", c ? { class: c } : null, x));
    h.appendChild(hr); t.appendChild(h);
    const tb = el("tbody");
    for (const j of w.jobs || []) {
      const r = el("tr"); r.appendChild(el("td", null, j.label));
      if (j.push_max == null) { const td = el("td", { colspan: r1 ? 5 : 4 }, j.error || "no result"); r.appendChild(td); }
      else {
        for (const [v, n] of [[j.push_max, 4], [j.force_per_wiper, 2], [j.friction_per_wiper, 2]].concat(r1 ? [[j.roller1_n, 1]] : [])) r.appendChild(el("td", { class: "num" }, fmt(v, n)));
        const note = [];
        if (j.beyond_reach) note.push(`needs more press-in than the wiper model reached (${fmt(j.reach, 2)} mm): extrapolated`);
        if (j.wiper_error) note.push(`wiper model stopped at ${fmt(j.reach, 2)} mm (the lip jams or folds)`);
        r.appendChild(el("td", null, note.join("; ")));
      }
      tb.appendChild(r);
    }
    t.appendChild(tb); Wp.appendChild(t);
    const det = el("details");
    det.appendChild(el("summary", null, "The wiper section and the push-down seen from above"));
    const b3 = el("div", { class: "svgbox" }); b3.innerHTML = F.section; det.appendChild(b3);
    const b4 = el("div", { class: "svgbox" }); b4.innerHTML = F.top; det.appendChild(b4);
    Wp.appendChild(det);
  }

  function download(name, text, type) {
    const a = el("a", { download: name });
    a.href = URL.createObjectURL(new Blob([text], { type }));
    document.body.appendChild(a); a.click(); a.remove();
  }

  function showAccuracy() {
    const a = window.STRIP_SURROGATE.accuracy, box = $("accuracy"); box.textContent = "";
    const names = { gap_top: "Room to carriage-top", gap_bottom: "Room to carriage-bottom", roller1_force: "Force on roller 1", roller2_force: "Force on roller 2", roller1m_force: "Force on the middle roller", bump_roller1_max: "Highest bump at rollers 1",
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
      : "✘ No design in this range meets every limit. Best found; not met: " + Object.keys(o.limits_not_met).map((k) => ({ gap_top: "room to carriage-top", gap_bottom: "room to carriage-bottom", fatigue: "fatigue", yield: "yield", bearing: "bearing load", magnet: "magnet pull in front of the carriage", edge_inside: "strip edge clear of the base under the carriage", model: "the model found no solution" })[k] || k).join(", ") + "."));
    const t = el("table"), h = el("thead"), hr = el("tr");
    for (const [x, c] of [["", ""], ["Start", "num"], ["Optimised", "num"]]) hr.appendChild(el("th", c ? { class: c } : null, x));
    h.appendChild(hr); t.appendChild(h);
    const b = el("tbody"), s0 = o.start.strip, s1 = o.strip, i0 = state.inputs, i1 = o.inputs;
    const row = (k, a, c) => { const r = el("tr"); r.appendChild(el("td", null, k)); r.appendChild(el("td", { class: "num" }, a)); r.appendChild(el("td", { class: "num" }, c)); b.appendChild(r); };
    row("Pull (N)", fmt(i0.pull, 0), fmt(i1.pull, 0));
    row("Rollers 2 and 3 towards the carriage middle (mm)", fmt(i0.r2_dx, 2), fmt(i1.r2_dx, 2));
    row("Rollers 2 and 3 up (mm)", fmt(i0.r2_dz, 2), fmt(i1.r2_dz, 2));
    row("Rollers 1 and 4: lowest point above the base top (mm)", fmt(i0.r1_bottom, 2), fmt(i1.r1_bottom, 2));
    row("Load per bearing (N)", fmt(s0.bearing_load, 1), fmt(s1.bearing_load, 1));
    row("Room to carriage-top (mm)", fmt(s0.gap_top, 3), fmt(s1.gap_top, 3));
    row("Room to carriage-bottom (mm)", fmt(s0.gap_bottom, 3), fmt(s1.gap_bottom, 3));
    row("Fatigue amplitude / limit", fmt(s0.fatigue_use, 2), fmt(s1.fatigue_use, 2));
    row("Strip presses on the carriage (N)", fmt(s0.carriage_top_force + s0.carriage_bottom_force, 0), fmt(s1.carriage_top_force + s1.carriage_bottom_force, 0));
    if (s1.edge_hold) {
      row("Pull the magnets must give, worst place in front of the carriage (N per mm)", fmt(s0.edge_hold_line, 3), fmt(s1.edge_hold_line, 3));
      row("The same / what the magnet strip gives (at most 1)", fmt(s0.magnet_use, 2), fmt(s1.magnet_use, 2));
      row("Pull the magnets must give, one edge at one carriage end (N)", fmt(s0.edge_hold_force, 0), fmt(s1.edge_hold_force, 0));
    } else if (s1.edge_lift != null) row("Strip edge lifts off the base, in front of the carriage (mm)", fmt(s0.edge_lift, 3), fmt(s1.edge_lift, 3));
    if (s1.edge_gap_inside != null) row("Strip edge above the base under the carriage, lowest place (mm, at least 0)", fmt(s0.edge_gap_inside, 3), fmt(s1.edge_gap_inside, 3));
    t.appendChild(b); box.appendChild(t);
    if (s1.edge_hold) box.appendChild(el("p", { class: "note" }, `The magnet strip gives ${fmt(s1.magnet_line_estimate, 3)} N per mm (${fmt(o.inputs.magnet_pull, 1)} N/cm² on 3 mm; no data sheet in the repository). The search keeps the pull the magnets must give in front of the carriage below it, and keeps the strip edge off the base under the carriage.`));
    box.appendChild(el("p", { class: "note" }, (o.evaluations_full != null && o.evaluations_full < o.evaluations
      ? `${o.evaluations} designs tried: ${o.evaluations - o.evaluations_full} in the rough search (coarse grid), ${o.evaluations_full} with the full model. Every number in the table is from the full model.`
      : `${o.evaluations} designs tried with the ${level} model.`) +
      (o.scan ? ` The search scanned ${o.scan} designs spread over the range, and searched from ${o.starts} starts (the current design and the best scan designs), so that it does not stop at a design that is only the best nearby.` : "") + ` Bounds: pull ${o.bounds.pull.join(" to ")} N, along ${o.bounds.r2_dx.join(" to ")} mm, up ${o.bounds.r2_dz.join(" to ")} mm` + (o.bounds.r1_bottom ? `, rollers 1 and 4 ${o.bounds.r1_bottom.join(" to ")} mm above the base top` : "") + ". The CAD geometry was not checked."));
    if (o.history && o.history.length > 1) {
      box.appendChild(el("h3", null, "How the search went"));
      box.appendChild(optChart(o.history));
      box.appendChild(el("p", { class: "note" }, SCORE_NOTE));
    }
    const use = el("button", { type: "button", class: "primary" }, "Use the optimised design");
    use.addEventListener("click", () => { writeInputs(o.inputs); onChange(); if (state.full) runFull("evaluate"); });
    box.appendChild(use);
    // the results, the 3D view and the magnet pull of the optimised design (full model): before,
    // they stayed as they were before the search
    if (o.result) {
      o.result.optimised = true;
      state.design = o.result.design;
      show(o.result);
      box.appendChild(el("p", { class: "note" }, "The results, the 3D view and the charts on this page now show the optimised design (full model, strip only)."));
    }
  }

  // ---- how the optimization is going ----------------------------------------------------------
  const SCORE_NOTE = "Score of a design: load per bearing as a share of its rating, plus 20 times the sum of the missed limits. Lower is better; below 1 every limit is met or nearly met. " +
    "Grey: rough search on the coarse grid. Blue: full model. Lines: the best score so far in each stage. The scores of the two stages come from different grids, so compare them inside a stage only.";
  const STAGE = { rough: "Rough search (coarse grid)", full: "Refine (full model)" };
  function optLine(o) {
    const st = o.step || {}, sm = o.step_min || {};
    const f = (d) => `${fmt(d.pull, 1)} N / ${fmt(d.r2_dx, 3)} mm / ${fmt(d.r2_dz, 3)} mm` + (d.r1_bottom != null ? ` / ${fmt(d.r1_bottom, 3)} mm` : "");
    const done = (o.history || []).filter((h) => h.stage === o.stage && h.seconds != null);
    const mean = done.length ? done.reduce((a, h) => a + h.seconds, 0) / done.length : null;
    return `${STAGE[o.stage] || o.stage}, run ${o.run}` + (mean == null ? "" : `, about ${fmtTime(mean)} per run`) +
      (o.note ? `: ${o.note}.` : `. Steps now ${f(st)}; the search stops at ${f(sm)} (pull / rollers 2 and 3 along / up / rollers 1 and 4 height).`);
  }
  // cost of every run (dots) and the best so far in each stage (lines), on a log scale
  function optChart(hist) {
    const W = 520, H = 220, m = { l: 48, r: 12, t: 12, b: 34 }, ns = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(ns, "svg");
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`); svg.setAttribute("class", "chart"); svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", "Score of every run of the search, and the best score so far");
    const add = (tag, at, text) => { const e = document.createElementNS(ns, tag); for (const k in at) e.setAttribute(k, at[k]); if (text != null) e.textContent = text; svg.appendChild(e); return e; };
    const ok = hist.filter((h) => h.cost < 1e8), cs = ok.map((h) => h.cost);
    const lo = Math.log10(Math.max(0.05, Math.min(...cs, 1) * 0.8)), hi = Math.log10(Math.max(...cs, 1) * 1.25);
    const n1 = Math.max(hist.length, 8);
    const X = (n) => m.l + (n - 0.5) / n1 * (W - m.l - m.r), Y = (c) => H - m.b - (Math.log10(Math.max(c, 0.05)) - lo) / (hi - lo || 1) * (H - m.t - m.b);
    for (const v of [0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50, 100, 200, 500]) {
      if (Math.log10(v) < lo || Math.log10(v) > hi) continue;
      add("line", { class: "grid", x1: m.l, x2: W - m.r, y1: Y(v), y2: Y(v) }); add("text", { x: m.l - 6, y: Y(v) + 4, "text-anchor": "end" }, String(v));
    }
    const stepN = n1 <= 12 ? 1 : n1 <= 30 ? 5 : n1 <= 80 ? 10 : n1 <= 200 ? 25 : 50;
    for (let n = stepN; n <= n1; n += stepN) add("text", { x: X(n), y: H - m.b + 15, "text-anchor": "middle" }, String(n));
    add("rect", { class: "axis", x: m.l, y: m.t, width: W - m.l - m.r, height: H - m.t - m.b });
    add("text", { x: (W + m.l) / 2, y: H - 4, "text-anchor": "middle" }, "run");
    add("text", { x: 12, y: H / 2, "text-anchor": "middle", transform: `rotate(-90 12 ${H / 2})` }, "score (lower is better)");
    const firstFull = hist.find((h) => h.stage === "full"), anyRough = hist.some((h) => h.stage === "rough");
    if (firstFull && anyRough) {
      const x = X(firstFull.n - 0.5);
      add("line", { x1: x, x2: x, y1: m.t, y2: H - m.b, stroke: "var(--accent)", "stroke-dasharray": "5 4", "stroke-width": 1.2 });
      add("text", { x: x + 4, y: m.t + 12 }, "full model from here");
    }
    for (const stage of ["rough", "full"]) {
      let best = Infinity; const pts = [];
      for (const h of ok.filter((q) => q.stage === stage)) { if (h.cost < best) { best = h.cost; } pts.push([h.n, best]); }
      if (pts.length) add("polyline", { fill: "none", stroke: stage === "full" ? "var(--accent)" : "#8894a0", "stroke-width": 2,
        points: pts.map(([n, c], i) => (i ? `${X(n).toFixed(1)},${Y(pts[i - 1][1]).toFixed(1)} ` : "") + `${X(n).toFixed(1)},${Y(c).toFixed(1)}`).join(" ") });
    }
    for (const h of ok) add("circle", { cx: X(h.n), cy: Y(h.cost), r: h.best ? 4 : 2.5, class: "dot-" + h.stage });
    for (const h of hist.filter((q) => q.cost >= 1e8)) add("text", { x: X(h.n), y: m.t + 12, "text-anchor": "middle", fill: "var(--bad)" }, "✘");
    return svg;
  }
  // the best design so far and the last run: inputs, limits (the conditions of the search), forces
  function optPanel(o) {
    const box = el("div", { class: "optlive" }), best = (o.best || {})[o.stage] || (o.best || {}).rough, last = o.last;
    const of = (rec) => (rec ? ` (run ${rec.n}, ${rec.stage === "full" ? "full model" : "coarse grid"})` : "");
    if (o.history && o.history.length) box.appendChild(optChart(o.history));
    if (!best && !last) return box;
    const t = el("table"), h = el("thead"), hr = el("tr");
    for (const [x, c] of [["", ""], ["Best so far" + of(best), "num"], ["Last run" + of(last), "num"], ["Allowed", "num"]]) hr.appendChild(el("th", c ? { class: c } : null, x));
    h.appendChild(hr); t.appendChild(h);
    const b = el("tbody");
    const row = (label, f, allowed, okf) => {
      const r = el("tr"); r.appendChild(el("td", null, label));
      for (const rec of [best, last]) {
        const v = rec && !rec.error ? f(rec) : null, td = el("td", { class: "num" }, v == null ? (rec && rec.error ? "no solution" : "–") : v[0]);
        if (v && okf) td.classList.add(okf(v[1]) ? "pass" : "fail");
        r.appendChild(td);
      }
      r.appendChild(el("td", { class: "num" }, allowed || "")); b.appendChild(r);
    };
    const L = o.limits || {};
    row("Score", (r) => [fmt(r.cost, 3), r.cost]);
    row("Pull (N)", (r) => [fmt(r.x.pull, 0), 0]);
    row("Rollers 2 and 3 towards the carriage middle (mm)", (r) => [fmt(r.x.r2_dx, 2), 0]);
    row("Rollers 2 and 3 up (mm)", (r) => [fmt(r.x.r2_dz, 2), 0]);
    if ((best || last).x.r1_bottom != null) row("Rollers 1 and 4 above the base top (mm)", (r) => [fmt(r.x.r1_bottom, 2), 0]);
    const names = { gap_top: "Room to carriage-top (mm)", gap_bottom: "Room to carriage-bottom (mm)", fatigue: "Fatigue, with a margin of 1.1", yield: "Stress / yield strength", bearing: "Load per bearing / rating",
      magnet: "Magnet pull needed in front of the carriage / what it gives", edge_inside: "Strip edge above the base under the carriage (mm)" };
    for (const k of Object.keys(names)) {
      const rec = best || last;
      if (rec.limits && !(k in rec.limits)) continue;      // a search of an older version of the tool
      const lim = L[k] || ["max", 1];
      row(names[k], (r) => [fmt(r.limits[k], k.startsWith("gap") || k === "edge_inside" ? 3 : 2), r.limits[k]], (lim[0] === "min" ? "at least " : "at most ") + lim[1],
        (v) => (lim[0] === "min" ? v >= lim[1] - 1e-9 : v <= lim[1] + 1e-9));
    }
    row("Force on one roller 1 / middle roller 1 / roller 2 / middle roller 2 (N)", (r) => [`${fmt(r.forces.roller1, 0)} / ${fmt(r.forces.roller1m, 0)} / ${fmt(r.forces.roller2, 0)} / ${fmt(r.forces.roller2m || 0, 0)}`, 0]);
    row("Load per roller bearing (N)", (r) => [fmt(r.forces.bearing_load, 1), 0]);
    row("Strip presses on carriage-top / carriage-bottom (N)", (r) => [`${fmt(r.forces.carriage_top, 0)} / ${fmt(r.forces.carriage_bottom, 0)}`, 0]);
    if ((best || last).forces && (best || last).forces.edge_hold_line != null) row("Pull to hold the strip edge on the magnets (N per mm)", (r) => [fmt(r.forces.edge_hold_line, 3), 0]);
    t.appendChild(b); box.appendChild(t);
    box.appendChild(el("p", { class: "note" }, SCORE_NOTE));
    return box;
  }

  // ---- presets: stored designs (presets.json in the repository, presets.js for the page) ---------
  function fillPresets(keep) {
    const sel = $("presets"), list = window.STRIP_PRESETS || [];
    sel.textContent = "";
    sel.appendChild(el("option", { value: "" }, "Default design"));
    list.forEach((q, i) => sel.appendChild(el("option", { value: String(i), title: q.note || "" }, `${q.name} (${q.date})`)));
    const i = list.findIndex((q) => q.name === keep);
    sel.value = i < 0 ? "" : String(i);
  }
  function setRanges(r) {
    for (const k of StripModel.VARS) { const v = (r && r[k]) || StripModel.DEFAULT_RANGE[k]; $("lo-" + k).value = v[0]; $("hi-" + k).value = v[1]; }
    showRanges();
  }
  function usePreset() {
    const v = $("presets").value, d = StripModel.defaults();
    if (v === "") { writeInputs(d); setRanges(null); onChange(); return; }
    const q = window.STRIP_PRESETS[+v], known = Object.keys(d);
    const unknown = Object.keys(q.inputs).filter((k) => !known.includes(k)), missing = known.filter((k) => !(k in q.inputs));
    const p = Object.assign({}, d); for (const k of known) if (k in q.inputs) p[k] = q.inputs[k];
    writeInputs(p); setRanges(q.ranges); onChange();
    status(`Preset "${q.name}" of ${q.date} loaded` + (q.note ? `: ${q.note}` : ".") +
      (missing.length ? ` Inputs the preset does not have take their default: ${missing.join(", ")}.` : "") +
      (unknown.length ? ` Inputs of the preset that this tool no longer has: ${unknown.join(", ")}.` : "") +
      (state.full ? " Simplified model shown. Press Calculate for the full model." : " Simplified model shown."), unknown.length ? "warn" : "");
  }
  async function savePreset() {
    try {
      if (!(await state.serverCheck)) { status("A preset is stored in the repository, so it can only be saved from the page on the PC (start-strip-seal-design.bat). On this page you can load presets.", "warn"); return; }
      const name = window.prompt("Name of the preset (the inputs on the page and the optimization range are stored):");
      if (!name) return;
      const note = window.prompt("A short note, for example why this design works (may stay empty):", "") || "";
      const body = { name, note, inputs: readInputs(), ranges: readRanges() };
      let r = await fetch("api/presets", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
      let j = await r.json();
      if (r.status === 409 && j.exists) {
        if (!window.confirm(`A preset "${name.trim()}" exists. Replace it?`)) return;
        r = await fetch("api/presets", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(Object.assign(body, { overwrite: true })) });
        j = await r.json();
      }
      if (!r.ok) throw new Error(j.error || "the local server answered " + r.status);
      window.STRIP_PRESETS = j.presets;
      fillPresets(name.trim().replace(/\s+/g, " "));
      status(`Preset "${name.trim()}" saved in presets.json and web/presets.js. Commit both files to keep it in the repository.`, "");
    } catch (e) { fail(e); }
  }

  // ---- the full model on this computer (app.py) -------------------------------------------
  function setBusy(b) {
    for (const id of ["btn-calc", "btn-opt", "btn-reset", "btn-preset", "presets"]) $(id).disabled = b;
    const st = $("btn-stop"); st.hidden = !b; st.disabled = false;
    $("inputs").inert = b;
  }

  // what the page showed before a run: Stop brings it back
  function snapshot() {
    return { inputs: Object.assign({}, state.inputs), result: state.result, design: state.design, opt: state.opt, optShown: !$("opt-section").hidden, preset: $("presets").value };
  }
  function restore(b) {
    writeInputs(b.inputs); state.inputs = readInputs();
    $("presets").value = b.preset;
    state.design = b.design;
    if (b.result) show(b.result);
    if (b.opt && b.optShown) showOpt(b.opt, "full"); else $("opt-section").hidden = !b.optShown;
  }

  async function stop() {
    if (!state.job) return;
    $("btn-stop").disabled = true;
    status("Stopping…", "warn", true);
    try { await fetch("api/stop?id=" + state.job, { method: "POST" }); } catch (e) { fail(e); }
  }

  async function runFull(kind) {
    if (state.busy) return;
    const before = snapshot();
    state.busy = true; setBusy(true);
    try {
      const r = await fetch("api/run", { method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ kind, inputs: state.inputs, ranges: readRanges() }) });
      if (!r.ok) throw new Error("the local server answered " + r.status);
      const { job } = await r.json();
      state.job = job;
      for (;;) {
        await new Promise((ok) => setTimeout(ok, 700));
        const j = await (await fetch("api/job?id=" + job)).json();
        const last = j.log.length ? j.log[j.log.length - 1] : "started";
        if (j.state === "running") {
          if (!$("btn-stop").disabled) status(`${kind === "optimise" ? "Optimization" : "Full model"} running (${Math.round(j.seconds)} s). Last step: ${last}`, "", j.progress || true);
          continue;
        }
        state.job = null;
        if (j.state === "stopped") {
          restore(before);
          status(`Stopped after ${Math.round(j.seconds)} s. The values before the run are shown again.`, "warn");
          break;
        }
        if (j.state === "error") throw new Error(j.error);
        if (kind === "optimise") { showOpt(j.result, "full"); status(`Optimization done in ${Math.round(j.seconds)} s (full model).`, ""); }
        else { state.design = j.result.design; show(j.result); status(`Full model done in ${Math.round(j.seconds)} s.`, ""); }
        break;
      }
      state.busy = false; setBusy(false);
    } catch (e) { fail(e); }
  }

  // Calculate or Optimization pressed before the page had found the local server: wait for
  // that check, or the page would quietly use the simplified model (no 3D bolt view of your inputs)
  async function calculate() {
    state.inputs = readInputs();
    state.full = await state.serverCheck;
    if (state.full) return runFull("evaluate");
    onChange();
    if (state.oldServer) status(OLD_SERVER(state.oldServer), "err");
  }

  async function optimise() {
    state.inputs = readInputs();
    state.full = await state.serverCheck;
    if (state.full) return runFull("optimise");
    status("Optimising with the simplified model…", "", true);
    setTimeout(() => {
      try {
        showOpt(StripModel.optimise(state.inputs, readRanges()), "simplified");
        if (state.oldServer) status(OLD_SERVER(state.oldServer), "err");
        else status("Optimization done (simplified model). Confirm the result with the full model.", "warn");
        $("opt-section").scrollIntoView({ behavior: "smooth" });
      }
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

  // The local server, when it runs the code on disk. A server that was started before the files
  // changed keeps its old code, while this page comes fresh from disk: its results would be
  // wrong, so the page does not use it and says why (state.oldServer).
  async function findServer() {
    if (!location.protocol.startsWith("http")) return false;
    try {
      const c = new AbortController(); setTimeout(() => c.abort(), 1500);
      const r = await fetch("api/ping", { signal: c.signal });
      const j = r.ok ? await r.json() : {};
      if (j.tool !== "strip-seal-design") return false;
      // a server from before 2026-12-15 sends no "code": it is older than this page
      if (!j.code || j.stale) { state.oldServer = j.version || "?"; return false; }
      return true;
    } catch (e) { return false; }
  }
  const OLD_SERVER = (v) => `The strip seal designer on this computer runs older code (version ${v}) than the files of this page. ` +
    "Its results would be wrong, so the page shows the simplified model. Close every window of the strip seal designer " +
    "(or end 'python app.py' in the Task Manager), then start start-strip-seal-design.bat again.";

  async function start() {
    try {
      if (!window.STRIP_PARAMS || !window.STRIP_SURROGATE || !window.StripModel) throw new Error("a data file of the page did not load (params.js, surrogate_data.js or model.js)");
      buildForm(); showAccuracy();
      $("btn-calc").addEventListener("click", calculate);
      $("btn-opt").addEventListener("click", optimise);
      $("btn-save").addEventListener("click", save);
      $("btn-stop").addEventListener("click", stop);
      $("v-k").addEventListener("input", () => state.result && draw3d(state.result));
      $("s-scale").addEventListener("change", () => state.result && drawSide(state.result));
      for (const id of ["h-load", "h-unload"]) $(id).addEventListener("click", () => {
        $("h-load").setAttribute("aria-pressed", String(id === "h-load")); $("h-unload").setAttribute("aria-pressed", String(id === "h-unload"));
        if (state.result) drawHole(state.result);
      });
      for (const id of ["h-colour", "h-k"]) $(id).addEventListener("input", () => state.result && drawHole(state.result));
      $("btn-reset").addEventListener("click", () => { $("presets").value = ""; usePreset(); });
      fillPresets(null);
      $("presets").addEventListener("change", usePreset);
      $("btn-preset").addEventListener("click", savePreset);
      for (const id of ["v-colour", "v-rollers"]) $(id).addEventListener("change", () => state.result && draw3d(state.result));
      state.serverCheck = findServer();
      onChange();
      state.full = await state.serverCheck;
      const mode = $("mode");
      mode.className = "badge " + (state.full ? "full" : "simple");
      mode.textContent = state.full ? "Full model on this computer" : state.oldServer ? "Simplified model: old local server" : "Simplified model";
      if (state.oldServer) { status(OLD_SERVER(state.oldServer), "err"); return; }
      if (state.full) {      // the list in the repository now, not the one the page file was made with
        try { window.STRIP_PRESETS = (await (await fetch("api/presets")).json()).presets; fillPresets(null); } catch (e) { /* keep presets.js */ }
      }
      status(state.full ? "Simplified model shown. Press Calculate for the full model." :
        "Simplified model shown. For the full model, start start-strip-seal-design.bat (see the README) on a computer.", "");
    } catch (e) { fail(e); }
  }
  window.addEventListener("error", (e) => fail(e.error || e.message));
  start();
})();
