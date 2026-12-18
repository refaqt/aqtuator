// SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
// SPDX-License-Identifier: GPL-3.0-or-later
//
// Checks of the simplified model of the strip seal page. Run: node check_model.mjs
// It loads the same plain scripts as the page, in the same order.
import { readFileSync } from "node:fs";
import vm from "node:vm";

const here = new URL(".", import.meta.url);
const ctx = vm.createContext({});
ctx.window = ctx;
for (const f of ["params.js", "presets.js", "surrogate_data.js", "bolt_data.js", "model.js"]) {
  vm.runInContext(readFileSync(new URL(f, here), "utf8"), ctx, { filename: f });
}
const M = ctx.StripModel, D = ctx.STRIP_SURROGATE;
let failed = 0;
function check(name, ok, detail) {
  console.log(`${ok ? "ok  " : "FAIL"} ${name}${detail ? ": " + detail : ""}`);
  if (!ok) failed++;
}

// 1. the default design gives a number for every strip result
const base = M.evaluate({});
const empty = Object.entries(base.strip).filter(([k, v]) => k !== "fatigue_life" && !Number.isFinite(v)).map(([k]) => k);
check("default design: every strip result is a number", empty.length === 0, empty.join(", "));
check("default design: at least six limits are judged", base.checks.length >= 6, String(base.checks.length));

// 2. on a grid point the simplified model returns the run of the full model itself
let worst = 0, n = 0;
const sizes = D.order.map((k) => D.axes[k].length);
for (let flat = 0; flat < D.z.length; flat += 7) {
  const pt = {};
  let rest = flat;
  for (let a = D.order.length - 1; a >= 0; a--) { pt[D.order[a]] = D.axes[D.order[a]][rest % sizes[a]]; rest = Math.floor(rest / sizes[a]); }
  const r = M.evaluate(pt).strip;
  for (const k of ["roller1_force", "roller2_force", "stress_peak", "gap_top"]) {
    worst = Math.max(worst, Math.abs(r[k] - D.scalars[k][flat]));
  }
  n++;
}
check(`grid points are returned unchanged (${n} points)`, worst < 1e-6, `largest difference ${worst.toExponential(1)}`);

// 3. the shape across the width has the signs of the paper test (edge rollers only)
const edge = M.evaluate({ r1_middle: false }).strip;
check("edge rollers only: middle above the roller line at rollers 1", edge.bump_roller1 > 0, edge.bump_roller1.toFixed(3));
check("edge rollers only: middle below the roller line at rollers 2", edge.bump_roller2 < 0, edge.bump_roller2.toFixed(3));
check("default design: the third roller in the middle is on", base.inputs.r1_middle === true);

// 3b. a middle roller at rollers 1 and 4 carries load and takes the bump away (full model: -0.02 mm)
const mid = M.evaluate({ r1_middle: true }).strip;
check("middle roller: it carries load", mid.roller1m_force > 0, mid.roller1m_force.toFixed(1) + " N");
check("middle roller: the bump at rollers 1 is under 0.1 mm", Math.abs(mid.bump_roller1) < 0.1, mid.bump_roller1.toFixed(3));

// 4. the optimiser stays inside its bounds and does not make the design worse
const opt = M.optimise({});
const inside = M.VARS.every((k) => opt.inputs[k] >= opt.bounds[k][0] - 1e-9 && opt.inputs[k] <= opt.bounds[k][1] + 1e-9);
check("optimiser stays inside its bounds", inside, JSON.stringify(opt.bounds));
check("optimiser does not make the design worse", opt.cost <= opt.start.cost + 1e-9, `${opt.start.cost.toFixed(3)} -> ${opt.cost.toFixed(3)}`);

// 5. the design file names the CAD parameter of the strip thickness
const des = M.cadDesign(opt.inputs, M.evaluate(opt.inputs));
const row = des.parameters.find((r) => r.input === "t");
check("design file: strip thickness row points at strip_t", row && row.cad_parameter === "strip_t" && row.change === (row.design !== row.cad_now));

// 5b. the bolt travel from 0 N to the set pull: positive, inside the bolt stroke, larger at a higher pull
const bt = base.bolt_travel, btHigh = M.evaluate({ pull: 350 }).bolt_travel, btLow = M.evaluate({ pull: 40 }).bolt_travel;
check("bolt travel: default design, positive and inside the bolt stroke", bt && bt.travel > 0 && bt.travel < bt.stroke,
  bt && `${bt.travel.toFixed(3)} mm of ${bt.stroke.toFixed(2)} mm`);
check("bolt travel: grows with the pull, also below the grid (40 N)", btLow.travel > 0 && btLow.travel < bt.travel && bt.travel < btHigh.travel,
  `${btLow.travel.toFixed(3)} / ${bt.travel.toFixed(3)} / ${btHigh.travel.toFixed(3)} mm at 40 / ${bt.pull} / 350 N`);

// 6. every published accuracy number exists
check("accuracy table present", D.accuracy && D.accuracy.n_tests >= 20, String(D.accuracy && D.accuracy.n_tests));

// 7. the preload bolt: the stored 3D run of the default design has a view, and the page marks
// it as stored; with other inputs it says they differ (the page cannot run the 3D model)
const s3 = base.screw3d, v3 = s3 && s3.view;
check("preload bolt: stored 3D run with a view", !!(v3 && v3.xyz.length > 100 && v3.quads.length > 100 && v3.vm.length === v3.xyz.length
  && v3.u_load.length === v3.xyz.length && v3.head && v3.support && v3.support.cbore.length > 10), v3 ? `${v3.xyz.length} nodes` : "none");
check("preload bolt: stored run marked as such, same inputs at the default", s3 && s3.stored && s3.same_inputs === true);
check("preload bolt: other inputs are said to differ", M.evaluate({ pull: 190 }).screw3d.same_inputs === false);
check("preload bolt: sheet model numbers at the default", Number.isFinite(base.screw.plastic_strain_peak) && Number.isFinite(base.screw.hertz_pressure),
  `${base.screw.plastic_strain_peak} ${base.screw.hertz_pressure}`);

// 8. one zero for every figure: the lowest point of the wiper line in "Shape across the width"
// (height above the base top) is the key number "lowest point below the base top"
const P = ctx.STRIP_PARAMS, slot = 88;      // half width of the open slot (case.toml: slot_y - y_mid)
const lowLine = Math.min(...base.field.across.wiper.filter((z, j) => base.field.across.y[j] <= slot)) - 40;
check("wiper line: the figure and the key number give the same lowest point", Math.abs(-lowLine - base.strip.wiper_line_low) < 0.05,
  `${(-lowLine).toFixed(3)} and ${base.strip.wiper_line_low.toFixed(3)} mm below the base top`);

// 9. presets: known inputs, inside their limits, and a result for each
const byKey = Object.fromEntries(P.params.map((q) => [q.key, q]));
for (const q of ctx.STRIP_PRESETS) {
  const bad = Object.entries(q.inputs).filter(([k, v]) => !byKey[k] || (typeof v === "number" && (v < byKey[k].min || v > byKey[k].max))
    || (byKey[k] && byKey[k].choices && !byKey[k].choices.includes(v))).map(([k]) => k);
  check(`preset "${q.name}": known inputs inside their limits`, bad.length === 0 && /^\d{4}-\d\d-\d\d$/.test(q.date), bad.join(", "));
  check(`preset "${q.name}": the model gives a result`, Number.isFinite(M.evaluate(q.inputs).strip.bearing_load));
}

if (failed) { console.error(`${failed} check(s) failed`); process.exit(1); }
console.log("all checks passed");
