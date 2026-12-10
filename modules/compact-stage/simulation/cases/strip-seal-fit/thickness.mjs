// Can the seal strip be 0.2 or 0.25 mm thick? Sinks the magnet tracks into a pocket in the base:
// the forcer, the middle of carriage-bottom and rollers 2 and 3 all go down by `drop`. Rollers 2
// and 3 can also move inward (towards each other) by `shift`. Carriage-top keeps its ceiling at
// z 53.5 and its 19.44 degree slopes. Uses the solver of the seal strip designer page and the
// same choice rule as fit.mjs: no carriage contact, infinite life, 20 % margin on the fatigue limit.
// Run from the repository root:
//   node modules/compact-stage/simulation/cases/strip-seal-fit/thickness.mjs
// Writes results/strip-seal-fit/thickness_sweep.csv and thickness.json, and prints a summary.
import { writeFileSync } from "node:fs";
import { DEFAULTS, MATERIALS, channel, shape, stressAndLife } from "../../../../../simulation/cases/strip-seal-designer/strip_model.js";

const OUT = new URL("../../results/strip-seal-fit/", import.meta.url);
const W = 185.6;              // strip width, mm (as fit.mjs)
const MARGIN = 1.2;           // wanted margin on the fatigue limit (as fit.mjs)
const PULL = 270;             // N, the pull of today's design (cad/params strip_pull)
const BEARINGS_PER_PLACE = 4; // two rollers per place (sides a and b), two F692ZZ in each roller
const C0R = 98;               // N, static load rating of the NSK F692ZZ (stoq nsk table, NSK web table)
const CR = 365;               // N, dynamic load rating of the NSK F692ZZ (same source)

const thicknesses = [0.15, 0.20, 0.25];
const drops = [0, 1, 2, 3, 4];        // mm, magnet track pocket depth = how far forcer and rollers 2/3 go down
const shifts = [0, 4, 8, 12];         // mm, how far rollers 2 and 3 each move inward
const pulls = [];
for (let T = 20; T <= 1400; T += 20) pulls.push(T);

// Today's CAD (assembly coordinates): rollers 1/4 axis z 45, rollers 2/3 axis z 46.5 (0.5 mm drop
// of 2026-10-29), carriage-bottom flat top z 51.5 = roller 2/3 tops, carriage-top ceiling z 53.5,
// carriage-top underside at roller 1 z 40.5. Roller 1 to roller 2: 36.83 mm.
function params(t, drop, shift) {
  const FLOOR = 40 - t;      // the strip pocket is as deep as the strip, so its top stays at z 40
  const slope = 19.44;
  const tan = Math.tan(slope * Math.PI / 180);
  const a = 36.833 + shift;
  const clear = 53.5 - FLOOR; // ceiling kept where it is
  const stick = 40.5 - 40;
  // The sloped ceiling ends where it meets the flat ceiling, or 8.45 mm outside roller 2 (today)
  const xs = Math.min(a - 8.45, (clear - t - stick) / tan);
  return { ...DEFAULTS, t, width: W, a, b: 112 - 2 * shift, stick, clear, liner: 0, linerWidth: 0,
    length: 427, dz: 46.5 - drop - 45, stick23: 0, slope, ceilOut: a - xs };
}

function evaluate(p, T, start) {
  const s = shape(p, T / W, { start });
  const f = stressAndLife(p, s);
  const sar = Math.max(0, ...f.cycles.map((c) => (c.mean > 0 ? c.amp / (1 - c.mean / f.Rm) : c.amp)));
  const [top, , bottom] = s.carriageForces.map((c) => c.n * W);
  const ch = channel(p);
  let gapTop = Infinity, gapBottom = Infinity;
  for (let i = 0; i < s.x.length; i++) {
    const c = ch.ceiling(s.x[i]), fl = ch.floor(s.x[i]);
    if (c) gapTop = Math.min(gapTop, c.h - p.t - s.y[i]);
    if (fl) gapBottom = Math.min(gapBottom, s.y[i] - fl.h);
  }
  const sigmaW = MATERIALS[p.material].sigmaW(p.t)[0];
  return { s, T, top, bottom, gapTop, gapBottom, peak: f.peak, rMin: s.rMin, sar, ratio: sar / sigmaW,
    infinite: f.life[0] === Infinity,
    roller1: Math.hypot(s.rollerForces[0].fx, s.rollerForces[0].fy) * W,
    roller2: Math.hypot(s.rollerForces[1].fx, s.rollerForces[1].fy) * W };
}
const free = (r) => r.top < 1e-3 && r.bottom < 1e-3 && r.infinite;

const rows = [];
const layouts = [];
for (const t of thicknesses) for (const drop of drops) for (const shift of shifts) {
  const p = params(t, drop, shift);
  let start;
  const good = [];
  for (const T of pulls) {
    let r;
    try { r = evaluate(p, T, start); } catch (e) { continue; }
    start = r.s.y;
    rows.push({ t, drop, shift, ...r });
    if (free(r) && r.ratio <= 1 / MARGIN) good.push(T);
  }
  let atPull = null;
  try { atPull = evaluate(p, PULL); } catch (e) { /* no result */ }
  const ok = atPull && free(atPull) && atPull.ratio <= 1 / MARGIN;
  layouts.push({ t, drop, shift, window: good.length ? [Math.min(...good), Math.max(...good)] : null,
    atPull: atPull && { ok, margin: 1 / atPull.ratio - 1, peak: atPull.peak, rMin: atPull.rMin,
      gapTop: atPull.gapTop, gapBottom: atPull.gapBottom, roller1: atPull.roller1, roller2: atPull.roller2,
      bearing1: atPull.roller1 / BEARINGS_PER_PLACE, s0: C0R / (atPull.roller1 / BEARINGS_PER_PLACE) } });
}

writeFileSync(new URL("thickness_sweep.csv", OUT),
  "t_mm,drop_mm,shift_mm,pull_N,carriage_top_N,carriage_bottom_N,gap_top_mm,gap_bottom_mm,peak_MPa,r_min_mm,sar_MPa,sar_over_limit,infinite,roller1_N,roller2_N\n" +
  rows.map((r) => [r.t, r.drop, r.shift, r.T, r.top.toFixed(3), r.bottom.toFixed(3), r.gapTop.toFixed(3),
    r.gapBottom.toFixed(3), r.peak.toFixed(1), r.rMin.toFixed(2), r.sar.toFixed(1), r.ratio.toFixed(3),
    r.infinite, r.roller1.toFixed(1), r.roller2.toFixed(1)].join(",")).join("\n") + "\n");
writeFileSync(new URL("thickness.json", OUT), JSON.stringify({ margin: MARGIN, pull: PULL,
  bearing: { name: "NSK F692ZZ", C0r: C0R, Cr: CR, perPlace: BEARINGS_PER_PLACE }, layouts }, null, 1) + "\n");

const f1 = (v) => (v == null ? "-" : v.toFixed(1)), f2 = (v) => v.toFixed(2);
console.log(`Pull windows (no contact, ${Math.round((MARGIN - 1) * 100)} % fatigue margin), and the point at ${PULL} N`);
console.log("t     drop shift  window N      margin@270  gapTop gapBot  roller1 N  per bearing  C0r/P");
for (const l of layouts) {
  const a = l.atPull;
  console.log(`${l.t.toFixed(2)}  ${l.drop}    ${String(l.shift).padStart(2)}     ${(l.window ? l.window.join("-") : "none").padEnd(12)}  ` +
    (a ? `${a.ok ? "" : "x "}${(a.margin * 100).toFixed(0).padStart(4)} %     ${f2(a.gapTop)}   ${f2(a.gapBottom)}   ${f1(a.roller1).padStart(6)}     ${f1(a.bearing1).padStart(6)}     ${f2(a.s0)}` : "no solution"));
}
