// SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
// SPDX-License-Identifier: GPL-3.0-or-later
//
// The simplified model of the strip seal page: it interpolates between runs of the full
// 3D model (surrogate_data.js, made by surrogate.py). The preload bolt comes from
// bolt_data.js (surrogate.py bolt): the sheet model on a grid of thickness and pull, and one
// stored 3D run of the default design. It also holds the checks, the optimiser and the
// design file, the same rules as design.py and optimize.py.
// A plain script (no module), so the page works when opened straight from disk.
(function (root) {
  "use strict";
  const D = () => root.STRIP_SURROGATE;
  const P = () => root.STRIP_PARAMS;
  const B = () => root.STRIP_BOLT;
  const BOLT_KEYS = ["bolt_turn", "head_d", "head_e", "slot_gap"];
  const OLD_KEYS = ["hole_d", "cone_r", "bridge"];      // the countersunk screw, in older surrogate data

  // The defaults of the page: the list of inputs (params.js) decides; an input whose default
  // comes from the CAD takes the value stored with the grid of runs.
  function defaults() {
    const d = Object.assign({}, D().defaults);
    for (const k of OLD_KEYS) delete d[k];
    for (const q of P().params) if (q.default !== null && q.default !== undefined) d[q.key] = q.default;
    if (B()) for (const k of BOLT_KEYS) d[k] = B().inputs_3d[k];
    return d;
  }

  // position of v on an axis: [index of the lower grid point, share towards the next one, clamped?]
  function locate(axis, v) {
    const c = Math.min(Math.max(v, axis[0]), axis[axis.length - 1]);
    let i = 0;
    while (i < axis.length - 2 && c > axis[i + 1]) i++;
    return [i, (c - axis[i]) / (axis[i + 1] - axis[i]), c !== v];
  }

  // weights of the grid corners around a point (two per axis). A yes/no input such as
  // r1_middle is an axis with the values 0 and 1, so it takes one of the two exactly.
  function corners(pt) {
    const d = D(), order = d.order, loc = order.map((k) => locate(d.axes[k], +pt[k]));
    const sizes = order.map((k) => d.axes[k].length);
    const out = [];
    for (let m = 0; m < 1 << order.length; m++) {
      let w = 1, flat = 0;
      for (let a = 0; a < order.length; a++) {
        const up = (m >> a) & 1;
        w *= up ? loc[a][1] : 1 - loc[a][1];
        flat = flat * sizes[a] + loc[a][0] + up;
      }
      if (w > 0) out.push([flat, w]);
    }
    return { list: out, clamped: order.filter((k, a) => loc[a][2]) };
  }

  function scalar(name, cs) {
    const t = D().scalars[name];
    let s = 0;
    for (const [i, w] of cs.list) { if (t[i] == null) return null; s += w * t[i]; }
    return s;
  }

  function lattice(cs) {
    const d = D(), nx = d.x.length, ny = d.y.length, z = new Float64Array(nx * ny);
    for (const [i, w] of cs.list) { const zi = d.z[i]; for (let k = 0; k < z.length; k++) z[k] += w * zi[k]; }
    const rows = [];
    for (let i = 0; i < nx; i++) rows.push(Array.from(z.subarray(i * ny, (i + 1) * ny)));
    return { x: d.x, y: d.y, z: rows };
  }

  // heights across the width at the place x along the travel
  function acrossAt(f, x) {
    const xs = f.x;
    let i = 0;
    while (i < xs.length - 2 && x > xs[i + 1]) i++;
    const s = Math.min(Math.max((x - xs[i]) / (xs[i + 1] - xs[i]), 0), 1);
    return f.y.map((_, j) => f.z[i][j] * (1 - s) + f.z[i + 1][j] * s);
  }

  // Hertz line contact of the bolt head (a cylinder of radius r) on the flat slot side, the
  // load spread over the thickness (as screw_fe.hertz)
  function hertz(pull, t, r, E) {
    const Es = 1 / ((1 - 0.09) / E + (1 - 0.09) / 210000), q = pull / t;
    return [Math.sqrt(q * Es / (Math.PI * r)), Math.sqrt(4 * q * r / (Math.PI * Es))];
  }

  // The preload bolt: the sheet model from the grid; the 3D model is the one stored run of the
  // default design (the page cannot run it), marked stored, with same_inputs false when the
  // inputs differ from that run.
  function screw(p) {
    if (!B()) return null;
    const s = B(), lt = locate(s.axes.t, p.t), lp = locate(s.axes.pull, p.pull), out = {};
    for (const k of Object.keys(s.tables)) {
      const T = s.tables[k];
      const a = T[lt[0]][lp[0]], b = T[lt[0]][lp[0] + 1], c = T[lt[0] + 1][lp[0]], e = T[lt[0] + 1][lp[0] + 1];
      out[k] = [a, b, c, e].some((v) => v == null) ? null
        : (a * (1 - lp[1]) + b * lp[1]) * (1 - lt[1]) + (c * (1 - lp[1]) + e * lp[1]) * lt[1];
    }
    const d0 = s.inputs_3d;
    const E = p.material === "304" ? 179000 : 185000;
    const h = hertz(p.pull, p.t, p.head_d / 2, E);
    out.hertz_pressure = h[0]; out.hertz_half_width = h[1];
    out.bearing_stress = p.pull / (2 * h[1] * p.t);
    // the grid runs are for the default bolt, turn and steel; only t and pull vary
    out.same_hole = BOLT_KEYS.concat(["material"]).every((k) => p[k] === d0[k]);
    out.plastic_strain_limit = 0.002;
    out.yield_strength = p.material === "304" ? 760 : 1975;
    // collapse: the steel next to the hole yields through before the full pull (table value 1)
    out.collapse = out.collapse != null && out.collapse >= 0.5;
    out.permanent = out.collapse ? true : out.plastic_strain_peak == null ? null : out.plastic_strain_peak > 0.002;
    out.pull = p.pull;
    return out;
  }

  // Bolt travel from 0 N to the set pull, at one strip end: the draw-in along the pull axis of
  // the grid. The grid starts at 70 N; below that the draw-in goes on in a straight line through
  // the first two grid pulls. The full model is nearly straight there (default design,
  // 2026-12-17: 2.073 mm at 0 N, 2.070 mm at 10 N, 2.046 mm at 100 N).
  function boltTravel(p) {
    const ax = D().axes.pull, at = (pull) => scalar("end_draw_in", corners(Object.assign({}, p, { pull })));
    const a = at(ax[0]), b = at(ax[1]);
    if (a == null || b == null) return null;
    const draw = (pull) => pull < ax[0] ? a + (a - b) * (ax[0] - pull) / (ax[1] - ax[0]) : at(pull);
    const here = draw(+p.pull);
    if (here == null) return null;
    const travel = draw(0) - here, stroke = 2 * p.head_e;
    return { from_n: 0, pull: +p.pull, travel, travel_both: 2 * travel, stroke, share: travel / stroke, method: "simplified" };
  }

  function checks(p, res) {
    const m = res.strip, lim = D().limits, out = [
      { key: "gap_top", label: "Room to carriage-top", value: m.gap_top, min: p.gap_min, unit: "mm" },
      { key: "gap_bottom", label: "Room to carriage-bottom", value: m.gap_bottom, min: p.gap_min, unit: "mm" },
      { key: "yield", label: "Highest stress / yield strength", value: m.yield_use, max: 1, unit: "" },
      { key: "fatigue", label: "Fatigue: Goodman amplitude / limit, with a margin of 1.1", value: m.fatigue_use * lim.fatigue_margin, max: 1, unit: "" },
      { key: "bearing", label: "Load per roller bearing / static rating (NSK F692ZZ, 98 N)", value: m.bearing_load / lim.bearing_c0r, max: 1, unit: "" },
    ];
    if (res.screw && res.screw.plastic_strain_peak != null) {
      out.push({ key: "screw", label: "Preload bolt slot, sheet model (2D): largest permanent strain / 0.2 % (the measure of the proof strength)",
        value: res.screw.plastic_strain_peak / 0.002, max: 1, unit: "" });
    }
    if (res.wiper && res.wiper.push_max != null) {
      out.push({ key: "wiper", label: "Wiper pushes the strip down", value: res.wiper.push_max, max: 0.1, unit: "mm" });
    }
    for (const c of out) c.ok = (c.min == null || c.value >= c.min - 1e-9) && (c.max == null || c.value <= c.max + 1e-9);
    return out;
  }

  // All results for one set of inputs, in the form the full model (design.py) returns.
  function evaluate(inputs) {
    const d = D(), p = Object.assign(defaults(), inputs || {}), cs = corners(p);
    const strip = {};
    for (const k of Object.keys(d.scalars)) if (!k.startsWith("wiper:")) strip[k] = scalar(k, cs);
    strip.fatigue_life = strip.fatigue_use > 1 ? 0 : null;
    const field = lattice(cs);
    field.across = { y: field.y, roller1: acrossAt(field, p.r1_x), roller2: acrossAt(field, 49.0 + p.r2_dx), wiper: acrossAt(field, 2.6) };
    // inputs the grid of runs does not cover: changed by the user, or not as the grid was built
    const ignored = P().params.filter((q) => !d.order.includes(q.key) && !["gap_min", "mesh", "wiper_run", "wiper_press"].concat(BOLT_KEYS).includes(q.key)
      && p[q.key] !== (q.key in d.defaults ? d.defaults[q.key] : q.default !== null && q.default !== undefined ? q.default : false)).map((q) => q.label);
    const res = { inputs: p, strip, field, bolt_travel: boltTravel(p), screw: screw(p),
      model: { name: "simplified", level: "simplified", clamped: cs.clamped, ignored } };
    if (B()) {
      const d0 = B().inputs_3d;
      res.screw3d = Object.assign({}, B().screw3d, { stored: true, stored_inputs: d0,
        same_inputs: Object.keys(d0).every((k) => p[k] === d0[k]) });
    }
    if (p.wiper_run === d.defaults.wiper_run && p.wiper_press === d.defaults.wiper_press) {
      res.wiper = {};
      for (const k of Object.keys(d.scalars)) if (k.startsWith("wiper:")) res.wiper[k.slice(6)] = scalar(k, cs);
    } else if (p.wiper_run !== "none") {
      res.wiper = { push_max: null, note: "Another wiper or press-in than the default needs the full model." };
    }
    res.checks = checks(p, res);
    return res;
  }

  // ---- optimiser: the same pattern search as optimize.py --------------------------------
  // r1_bottom: 0 to 1 mm (2026-12-16). The grid of runs has no axis for it, so the simplified
  // model keeps it fixed; the full model on the PC searches it.
  const VARS = ["pull", "r2_dx", "r2_dz", "r1_bottom"];
  const STEP0 = { pull: 40, r2_dx: 2, r2_dz: 0.5, r1_bottom: 0.25 }, STEP_MIN = { pull: 2.5, r2_dx: 0.125, r2_dz: 0.03, r1_bottom: 0.02 };
  const ROUND = { pull: 0, r2_dx: 2, r2_dz: 2, r1_bottom: 2 };
  const DEFAULT_RANGE = { pull: [-190, 200], r2_dx: [-4, 6], r2_dz: [-2, 1], r1_bottom: [0, 1] };
  const SCAN = 3, N_STARTS = 4;   // as optimize.py

  function cost(p, m) {
    const lim = D().limits, viol = {
      gap_top: Math.max(0, p.gap_min - m.gap_top), gap_bottom: Math.max(0, p.gap_min - m.gap_bottom),
      fatigue: Math.max(0, m.fatigue_use * lim.fatigue_margin - 1), yield: Math.max(0, m.yield_use - 1),
      bearing: Math.max(0, m.bearing_load / lim.bearing_c0r - 1),
    };
    let sum = 0;
    for (const k of Object.keys(viol)) sum += viol[k];
    const rub = (m.carriage_top_force + m.carriage_bottom_force) / 100;
    return [m.bearing_load / lim.bearing_c0r + 20 * sum + rub, viol];
  }

  function optimise(inputs, ranges) {
    const d = D(), p0 = Object.assign(defaults(), inputs || {}), rg = Object.assign({}, DEFAULT_RANGE, ranges || {});
    const meta = {};
    for (const q of P().params) meta[q.key] = q;
    const bounds = {};
    for (const k of VARS) {
      // the simplified model only knows its grid: stay inside it, and keep an input without an axis
      if (!(k in d.axes)) { bounds[k] = [p0[k], p0[k]]; continue; }
      const ax = d.axes[k];
      bounds[k] = [Math.max(d.defaults[k] + rg[k][0], meta[k].min, ax[0]), Math.min(d.defaults[k] + rg[k][1], meta[k].max, ax[ax.length - 1])];
    }
    const seen = new Map();
    const f = (x) => {
      const key = VARS.map((k) => x[k].toFixed(4)).join("|");
      if (!seen.has(key)) {
        const q = Object.assign({}, p0, x), m = evaluate(q).strip, c = cost(q, m);
        seen.set(key, [c[0], m, c[1]]);
      }
      return seen.get(key);
    };
    const search = (x0) => {
      let x = Object.assign({}, x0), best = f(x);
      const step = Object.assign({}, STEP0), n0 = seen.size;
      while (seen.size - n0 < 2000 && VARS.some((k) => step[k] > STEP_MIN[k])) {
        let improved = false;
        for (const k of VARS) {
          for (const sgn of [1, -1]) {
            const y = Object.assign({}, x);
            y[k] = +Math.min(Math.max(x[k] + sgn * step[k], bounds[k][0]), bounds[k][1]).toFixed(4);
            if (y[k] === x[k]) continue;
            const r = f(y);
            if (r[0] < best[0] - 1e-6) { x = y; best = r; improved = true; break; }
          }
        }
        if (!improved) {
          for (const k of VARS) step[k] = Math.max(step[k] / 2, STEP_MIN[k] * 0.999);
          if (VARS.every((k) => step[k] <= STEP_MIN[k])) break;
        }
      }
      const xr = {};
      for (const k of VARS) xr[k] = +x[k].toFixed(ROUND[k]);
      const r = f(xr);
      return r[0] > best[0] + 1e-3 ? [x, best] : [xr, r];   // the rounded design is worse: keep it as found
    };
    // as optimize.py since 2026-12-16: a scan of the range, then a search from the current design
    // and from the best scan designs, so the search does not stop at a design that is only the
    // best nearby (a local optimum)
    const x0 = {};
    for (const k of VARS) x0[k] = Math.min(Math.max(p0[k], bounds[k][0]), bounds[k][1]);
    const start = f(x0), pts = scanPoints(bounds), scanned = pts.map((x) => [x, f(x)]);
    const starts = [x0];
    for (const [x] of scanned.sort((a, b) => a[1][0] - b[1][0])) {
      if (starts.length >= N_STARTS) break;
      if (!starts.some((y) => near(x, y))) starts.push(x);
    }
    let x = x0, best = start;
    for (const s of starts) {
      const [xe, be] = search(s);
      if (be[0] < best[0] - 1e-6) { x = xe; best = be; }
    }
    const notMet = {};
    for (const k of Object.keys(best[2])) if (best[2][k] > 1e-9) notMet[k] = best[2][k];
    return { inputs: Object.assign({}, p0, x), strip: best[1], cost: best[0], limits_not_met: notMet,
      evaluations: seen.size, scan: pts.length, starts: starts.length, bounds, start: { strip: start[1], cost: start[0] } };
  }

  // the designs of the scan: SCAN values of each input, at the middle of SCAN equal parts of its range
  function scanPoints(bounds) {
    let pts = [{}];
    for (const k of VARS) {
      const [lo, hi] = bounds[k], vals = hi - lo < 1e-9 ? [lo] : Array.from({ length: SCAN }, (_, i) => +(lo + (i + 0.5) * (hi - lo) / SCAN).toFixed(4));
      pts = pts.flatMap((p) => vals.map((v) => Object.assign({}, p, { [k]: v })));
    }
    return pts;
  }
  // two designs too close to search both: every input within half a start step
  const near = (a, b) => VARS.every((k) => Math.abs(a[k] - b[k]) <= STEP0[k] / 2);

  // ---- the design file for the CAD (as design.cad_design) -----------------------------------
  function cadDesign(p, res) {
    const d0 = defaults(), now = D().cad_now || {}, rows = [];
    for (const q of P().params) {
      if (q.group === "model" || q.group === "magnet" || q.key === "gap_min") continue;
      const cur = q.key in now ? now[q.key] : d0[q.key];
      rows.push({ input: q.key, label: q.label, unit: q.unit, cad_parameter: q.cad || null, feature: q.feature || null,
        cad_now: cur, design: p[q.key], change: p[q.key] !== cur });
    }
    const out = { schema: "strip-seal-design-v1", tool_version: D().tool_version,
      how_to_use: "For each row with change true: set cad_parameter in modules/compact-stage/cad/params/default.csv to 'design'. " +
        "A row without cad_parameter names the CAD feature to move instead. Then run the normal parameter sync in FreeCAD " +
        "(never edit a .FCStd file directly) and ./doqs.sh pre-pr. The optimiser does not check the CAD geometry: check the pockets and walls after the change.",
      parameters: rows };
    if (res) {
      out.results = { strip: res.strip, checks: res.checks, model: res.model };
      if (res.screw) out.results.screw = res.screw;
      if (res.screw3d) out.results.screw3d = Object.fromEntries(Object.entries(res.screw3d).filter(([, v]) => v === null || typeof v !== "object"));
      if (res.wiper) out.results.wiper = Object.fromEntries(Object.entries(res.wiper).filter(([, v]) => !Array.isArray(v)));
    }
    return out;
  }

  root.StripModel = { defaults, evaluate, optimise, checks, cadDesign, hertz, VARS, DEFAULT_RANGE };
})(typeof window !== "undefined" ? window : globalThis);
