// Where must rollers 2 and 3 go, and which pull, for the lowest bearing load with a 0.25 mm strip?
// Layout of 2026-12-10: the forcer and the magnet tracks are 3 mm lower (pocket in the base).
// Carriage-top does not change. Carriage-bottom keeps its top face at z 51.5; only its slope may
// change, and the edge between the slope and the top face may move at most 2 mm inward.
//
// Step 1: the room for the strip as two piecewise functions U(d) and L(d) (d from roller 1).
// Step 2: optimise roller 2 (roller 3 mirrors it) in x and z, and the pull, for the lowest load per
//         bearing. The strip keeps 0.2 mm to U and L, and its Goodman stress amplitude stays 20 %
//         below the fatigue limit (infinite life). No CAD limits here: they are checked afterwards
//         (carriage_check.py) and come back as bounds (--dxmin, --dxmax, --dzmin, --dzmax).
// Step 3: bring the slope of carriage-bottom back to 0.2 mm from the strip.
//
// Run from the repository root (3 to 5 minutes per run):
//   node modules/compact-stage/simulation/cases/strip-seal-fit/roller_position.mjs [--tag free]
//        [--band 20] [--theta 45] [--limits <carriage_limits.json> [--side-wall 1|0.5|open]] [--dxmin -8] [--dxmax 10] [--dzmin -4] [--dzmax 1]
// --band 20: every limit must also hold at the pull +/- 20 N (the pull is set to tens of newtons),
// and the load is taken at the pull + 20 N. Without it: the exact mathematical optimum.
// Writes results/strip-seal-fit/roller_position_<tag>.json and roller_position_<tag>_grid.csv.
import { writeFileSync } from "node:fs";
import { TAN } from "./layouts.mjs";
import { A0, E0, EMAX, END, GAP, MARGIN, POCKET, setGap, SPAN, T_STRIP, TOL, TOP, U, L, Z23, ZLOW, CEIL, ROOF0, XS, evaluate as model, loadLimits } from "./roller_model.mjs";

const OUT = new URL("../../../../results/strip-seal-fit/", import.meta.url);
const arg = (name, dflt) => {
  const i = process.argv.indexOf(`--${name}`);
  return i > 0 ? process.argv[i + 1] : dflt;
};
const TAG = arg("tag", "free");
setGap(+arg("gap", 0.2));            // mm the strip keeps to both carriage halves
const BAND = +arg("band", 0);         // N: the strip must also pass at pull +/- BAND (0: exact optimum)
const THETA = +arg("theta", 45);      // degrees: steepest slope of carriage-bottom allowed (CAD check sets it)
const SIDE_WALL = arg("side-wall", "1") === "open" ? null : +arg("side-wall", "1");   // mm over the outer flanges of carriage-bottom
const LIMITS = arg("limits", null) && loadLimits(arg("limits"), SIDE_WALL);   // CAD limits for the slope (carriage_check.py)
// The slope is one plane through the edge (flat at z 39.5 outward). Without CAD limits its angle may be
// up to THETA; with them, up to the steepest plane through the edge 2 mm inward that stays above z_min.
const THETA_EFF = LIMITS ? Math.atan(LIMITS.sMax(E0)) * 180 / Math.PI : THETA;   // reported: today's edge
const evaluate = (dx, dz, T, start, floor = {}) =>
  model(dx, dz, T, start, LIMITS && floor.s == null ? { ...floor, sMax: LIMITS.sMax } : floor, THETA);
const BOX = { dxmin: +arg("dxmin", -8), dxmax: +arg("dxmax", 10), dzmin: +arg("dzmin", -4), dzmax: +arg("dzmax", 1),
  tmin: 40, tmax: 800 };

// A design point (dx, dz, T) passes when the strip passes at T and, for the robust variant, also at
// T - BAND and T + BAND: the pull is only set to tens of newtons. Its load is taken at T + BAND.
function design(dx, dz, T, start) {
  if (T - BAND < BOX.tmin || T + BAND > BOX.tmax) return null;
  const mid = evaluate(dx, dz, T, start);
  if (!mid.ok) return { ...mid, ok: false };
  if (BAND === 0) return mid;
  const lo = evaluate(dx, dz, T - BAND, mid.s.y), hi = evaluate(dx, dz, T + BAND, mid.s.y);
  return { ...mid, ok: lo.ok && hi.ok, f: hi.f, F1: hi.F1, F2: hi.F2, worst: { lo, hi } };
}

// Step 2.1: the roller forces rise with the pull, so the best pull is the lowest one that passes.
// Scan up in 10 N steps (warm start), then bisect to 1 N between the last failing and first passing pull.
function lowestPull(dx, dz) {
  let start, prev = null;
  for (let T = BOX.tmin + BAND; T <= BOX.tmax - BAND; T += 10) {
    let r;
    try { r = design(dx, dz, T, start); } catch (e) { prev = null; continue; }
    start = r.s.y;
    if (r.ok) {
      if (!prev) return r;
      let lo = prev, hi = r;
      while (hi.T - lo.T > 1) {
        let m;
        try { m = design(dx, dz, Math.round((lo.T + hi.T) / 2), lo.s.y); } catch (e) { break; }
        if (m.ok) hi = m; else lo = m;
      }
      return hi;
    }
    prev = r;
  }
  return null;
}

const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const inBox = (dx, dz, T) => dx >= BOX.dxmin - 1e-9 && dx <= BOX.dxmax + 1e-9 && dz >= BOX.dzmin - 1e-9 &&
  dz <= BOX.dzmax + 1e-9 && T >= BOX.tmin && T <= BOX.tmax;

// Step 2.2: global grid over (dx, dz), 0.5 mm x 0.25 mm, inside the bounds
const grid = [];
let best = null;
for (let dx = BOX.dxmin; dx <= BOX.dxmax + 1e-9; dx += 0.5) {
  for (let dz = BOX.dzmin; dz <= BOX.dzmax + 1e-9; dz += 0.25) {
    const b = lowestPull(dx, dz);
    grid.push({ dx, dz, T: b ? b.T : null, f: b ? b.f : null, F1: b?.F1, F2: b?.F2, g1: b?.g1, g2: b?.g2, g3: b?.g3 });
    if (b && (!best || b.f < best.f)) best = b;
  }
}
if (!best) {
  console.log("No feasible point inside the bounds.");
  writeFileSync(new URL(`roller_position_${TAG}.json`, OUT), JSON.stringify({ tag: TAG, feasible: false, band: BAND,
    theta: THETA_EFF, limits: arg("limits", null), sideWall: SIDE_WALL, bounds: BOX }, null, 1) + "\n");
  process.exit(0);
}
const gridBest = best;

// Step 2.3: compass search on (dx, dz, T) from the best grid point. Try +/- one step on each
// variable, keep a feasible improvement, halve the steps when none helps.
let step = { dx: 0.5, dz: 0.25, T: 10 };
const tryPoint = (dx, dz, T, start) => {
  if (!inBox(dx, dz, T)) return null;
  try { const r = design(dx, dz, T, start); return r.ok ? r : null; } catch (e) { return null; }
};
let evals = 0;
while (step.dx >= 0.05 || step.T >= 1) {
  let moved = false;
  for (const [k, sg] of [["T", -1], ["T", 1], ["dx", 1], ["dx", -1], ["dz", -1], ["dz", 1]]) {
    if (step[k] < (k === "T" ? 1 : 0.05)) continue;
    const v = { dx: best.dx, dz: best.dz, T: best.T };
    v[k] = k === "T" ? Math.round(v[k] + sg * step[k]) : +(v[k] + sg * step[k]).toFixed(3);
    const r = tryPoint(clamp(v.dx, BOX.dxmin, BOX.dxmax), clamp(v.dz, BOX.dzmin, BOX.dzmax), v.T, best.s.y);
    evals++;
    if (r && r.f < best.f - 1e-6) { best = r; moved = true; break; }
  }
  if (!moved) step = { dx: step.dx / 2, dz: step.dz / 2, T: step.T / 2 };
}
const opt = best;

// Step 2.4: how sensitive is the optimum? Pull window at the optimum position, and +/- 0.1 mm.
const window = [];
{
  let start;
  for (let T = BOX.tmin; T <= BOX.tmax; T += 10) {
    try { const r = evaluate(opt.dx, opt.dz, T, start); start = r.s.y; if (r.ok) window.push(T); } catch (e) { /* skip */ }
  }
}
const around = [];
for (const [ddx, ddz, dT] of [[0.1, 0, 0], [-0.1, 0, 0], [0, 0.1, 0], [0, -0.1, 0], [0, 0, 20], [0, 0, 40]]) {
  const dx = opt.dx + ddx, dz = opt.dz + ddz, T = opt.T + dT;
  try {
    const r = evaluate(dx, dz, T, opt.s.y);
    around.push({ dx, dz, T, ok: r.ok, f: r.f, g1: r.g1, g2: r.g2, g3: r.g3, angle: r.angle });
  } catch (e) { around.push({ dx, dz, T, ok: false, error: String(e) }); }
}

// Step 3: the slope of carriage-bottom through (e, 51.5) with tan s. A gap of at least 0.2 mm needs
// TOP - s (e - d) <= underside(d) - 0.2 for every d < e on the carriage, so
//   s* = max over d of (TOP - underside(d) + 0.2) / (e - d).
// That plane touches the 0.2 mm offset of the strip at one point. Take today's edge if the top face
// keeps 0.2 mm there, else the smallest edge move that does.
function slopeFit(r, e) {
  const x2 = A0 + r.dx;
  const strips = [r, r.worst?.lo, r.worst?.hi].filter(Boolean);
  let sStar = 0, dTouch = null;
  for (const q of strips) {
    for (let i = 0; i < q.s.x.length; i++) {
      const x = q.s.x[i];
      if (x < 0 || x > SPAN) continue;
      const d = Math.min(x, SPAN - x);
      if (d < END || d >= e || (d > x2 + POCKET[0] && d < x2 + POCKET[1])) continue;
      const sNeed = (TOP - (40 - T_STRIP + q.s.y[i]) + GAP) / (e - d);
      if (sNeed > sStar) { sStar = sNeed; dTouch = d; }
    }
  }
  const checks = strips.map((q) => evaluate(r.dx, r.dz, q.T, q.s.y, { e, s: sStar }));
  const worst = checks.reduce((a, b) => (b.g2 < a.g2 ? b : a));
  return { e, s: sStar, angle: Math.atan(sStar) * 180 / Math.PI, dTouch, zTouch: TOP - sStar * (e - dTouch),
    zEnd: Math.max(ZLOW, TOP - sStar * (e - END)), dFlat: e - (TOP - ZLOW) / sStar, zPocket: TOP - sStar * (e - Math.min(e, x2 + POCKET[0])),
    gapBottom: worst.g2 + GAP, gapAt: worst.d2, ok: worst.g2 >= -TOL,
    sMax: LIMITS ? LIMITS.sMax(e) : Math.tan(THETA * Math.PI / 180),
    angleMax: Math.atan(LIMITS ? LIMITS.sMax(e) : Math.tan(THETA * Math.PI / 180)) * 180 / Math.PI };
}
let slope = null;
const slopeAtEmax = slopeFit(opt, EMAX);
for (let e = E0; e <= EMAX + 1e-9; e += 0.05) {
  const sf = slopeFit(opt, +e.toFixed(3));
  if (sf.ok && (LIMITS ? sf.s <= sf.sMax + 1e-9 : sf.angle <= THETA + 1e-6)) { slope = sf; break; }
}

// For comparison: today's slope (19.44 deg, edge on roller 2 axis) against the optimum strip
const today = evaluate(opt.dx, opt.dz, opt.T, opt.s.y, { e: E0, s: TAN });
const at270 = (() => { try { return evaluate(opt.dx, opt.dz, 270, opt.s.y); } catch (e) { return null; } })();

const pick = (r) => r && { dx: r.dx, dz: r.dz, T: r.T, perBearing: r.f, F1: r.F1, F2: r.F2,
  slopeNeeded: r.angle, edgeBest: r.eBest, gapTop: r.g1 + GAP, gapTopAt: r.d1, gapBottom: r.g2 + GAP, gapBottomAt: r.d2, sar: r.sar,
  sarLimit: r.sw / MARGIN, margin: r.sw / r.sar - 1, peak: r.peak, rMin: r.rMin, ok: r.ok,
  roller2: { x: A0 + r.dx, z: Z23 + r.dz, topZ: Z23 + r.dz + 5 } };
const result = { tag: TAG, feasible: true, band: BAND, theta: THETA_EFF, limits: arg("limits", null), sideWall: SIDE_WALL, bounds: BOX, t: T_STRIP, gap: GAP, margin: MARGIN,
  boundaries: {
    U: `U(d) = ${ROOF0} + tan(19.44 deg) d for 0 <= d < ${XS.toFixed(3)}; ${CEIL} for d >= ${XS.toFixed(3)}`,
    L: `L(d) = ${TOP} for d >= e (${E0} <= e <= ${EMAX}), none for x2 ${POCKET[0]} < d < x2 + ${POCKET[1]}; ` +
      `max(${ZLOW}, TOP - s (e - d)) for ${END.toFixed(3)} <= d < e, slope angle <= THETA, fitted in step 3`,
  },
  gridBest: pick(gridBest), optimum: pick(opt), compassEvaluations: evals, pullWindow: window.length ? [window[0], window[window.length - 1]] : null,
  around, slope, slopeAtEmax, todaySlope: { gapBottom: today.g2 + GAP, at: today.d2 }, at270: pick(at270) };
writeFileSync(new URL(`roller_position_${TAG}.json`, OUT), JSON.stringify(result, null, 1) + "\n");
writeFileSync(new URL(`roller_position_${TAG}_grid.csv`, OUT),
  "dx_mm,dz_mm,lowest_pull_N,per_bearing_N,roller1_N,roller2_N,g_top_mm,g_bottom_mm,g_fatigue_MPa\n" +
  grid.map((g) => [g.dx, g.dz, g.T ?? "", g.f?.toFixed(1) ?? "", g.F1?.toFixed(1) ?? "", g.F2?.toFixed(1) ?? "",
    g.g1?.toFixed(3) ?? "", g.g2?.toFixed(3) ?? "", g.g3?.toFixed(1) ?? ""].join(",")).join("\n") + "\n");

const o = result.optimum, f1 = (v) => v.toFixed(1), f2 = (v) => v.toFixed(2);
console.log(LIMITS ? `CAD limits from ${arg("limits")}, side wall ${SIDE_WALL ?? "open"}: steepest slope ${THETA_EFF.toFixed(2)} deg at today's edge` :
  `Steepest slope allowed: ${THETA} deg`);
console.log(`Pull band: +/- ${BAND} N (load taken at the pull + ${BAND} N)`);
console.log(`Bounds: dx ${BOX.dxmin}..${BOX.dxmax} mm, dz ${BOX.dzmin}..${BOX.dzmax} mm, pull ${BOX.tmin}..${BOX.tmax} N`);
console.log(result.boundaries.U);
console.log(result.boundaries.L);
console.log(`Grid best: dx ${gridBest.dx}, dz ${gridBest.dz}, ${gridBest.T} N, ${f1(gridBest.f)} N per bearing`);
console.log(`Optimum:   dx ${o.dx} mm (roller 2 at d ${f2(o.roller2.x)}), dz ${o.dz} mm (axis z ${f2(o.roller2.z)}), pull ${o.T} N`);
console.log(`  per bearing ${f1(o.perBearing)} N (roller 1 place ${f1(o.F1)} N, roller 2 place ${f1(o.F2)} N)`);
console.log(`  gap top ${f2(o.gapTop)} mm at d ${f1(o.gapTopAt)}, gap bottom ${f2(o.gapBottom)} mm at d ${f1(o.gapBottomAt)}`);
console.log(`  Goodman ${f1(o.sar)} MPa (limit ${f1(o.sarLimit)}), fatigue margin ${(o.margin * 100).toFixed(0)} %, peak ${f1(o.peak)} MPa`);
console.log(`  pulls that pass at this position: ${result.pullWindow ? result.pullWindow.join(" to ") + " N" : "none"}`);
if (result.at270) console.log(`  at 270 N: ${f1(result.at270.perBearing)} N per bearing, ok ${result.at270.ok}`);
for (const a of around) console.log(`  dx ${f2(a.dx)} dz ${f2(a.dz)} T ${a.T}: ${a.ok ? "ok" : "FAILS"}${a.f ? ", " + f1(a.f) + " N per bearing" : ""}` +
  (a.g1 != null ? ` (g top ${f2(a.g1)}, g bottom ${f2(a.g2)}, g fatigue ${f1(a.g3)}, slope ${f1(a.angle)} deg)` : ""));
console.log(`Today's slope (19.44 deg, edge d ${E0}): smallest gap to the strip ${f2(result.todaySlope.gapBottom)} mm at d ${f1(result.todaySlope.at)}`);
if (slope) console.log(`Fitted slope: edge d ${f2(slope.e)} (${f2(slope.e - E0)} mm inward), ${f2(slope.angle)} deg, ` +
  `touches the ${GAP} mm band at d ${f1(slope.dTouch)} (z ${f2(slope.zTouch)}), flat at z ${ZLOW} outward of d ${f1(slope.dFlat)}, ` +
  `z ${f2(slope.zPocket)} where it meets the roller pocket`);
else console.log(`No slope with the edge within 2 mm meets the 0.2 mm gap (edge 2 mm inward: ` +
  `${f2(slopeAtEmax.angle)} deg needed, ${f2(slopeAtEmax.angleMax)} deg allowed, gap ${f2(slopeAtEmax.gapBottom)} mm at d ${f1(slopeAtEmax.gapAt)}).`);
