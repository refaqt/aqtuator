// Other ways to fit a 0.2 or 0.25 mm seal strip, at today's pull of 270 N:
//   A  the strip seal page in its default layout (to compare with the page)
//   B  a 3 mm magnet track pocket, rollers 2/3 at today's height, moved inward only
//   C  rollers 2/3 outward and down along today's slope, carriage-bottom kept (sharp or rounded edge)
// Run from the repository root (about 3 minutes):
//   node modules/compact-stage/simulation/cases/strip-seal-fit/alternatives.mjs
// Writes results/strip-seal-fit/alternatives.json and prints the tables.
import { writeFileSync } from "node:fs";
import { MATERIALS, channel, shape, stressAndLife } from "../../../../../simulation/cases/strip-seal-designer/strip_model.js";
import { W, stage, outward, page } from "./layouts.mjs";

const OUT = new URL("../../results/strip-seal-fit/", import.meta.url);
const PULL = 270, MARGIN = 1.2, BEARINGS = 4;
const pulls = [];
for (let T = 20; T <= 800; T += 20) pulls.push(T);

// The strip at PULL with the carriage walls, and the free strip against the same walls
function point(p) {
  const s = shape(p, PULL / W), f = stressAndLife(p, s);
  const sar = Math.max(0, ...f.cycles.map((c) => (c.mean > 0 ? c.amp / (1 - c.mean / f.Rm) : c.amp)));
  const [top, , bottom] = s.carriageForces.map((c) => c.n * W);
  const sf = shape({ ...p, carriage: false }, PULL / W), ch = channel({ ...p, carriage: true });
  let gapTop = Infinity, gapBottom = Infinity, xTop = 0, xBottom = 0;
  for (let i = 0; i < sf.x.length; i++) {
    const c = ch.ceiling(sf.x[i]), fl = ch.floor(sf.x[i]);
    if (c && c.h - p.t - sf.y[i] < gapTop) { gapTop = c.h - p.t - sf.y[i]; xTop = sf.x[i]; }
    if (fl && sf.y[i] - fl.h < gapBottom) { gapBottom = sf.y[i] - fl.h; xBottom = sf.x[i]; }
  }
  const roller1 = Math.hypot(s.rollerForces[0].fx, s.rollerForces[0].fy) * W;
  return { pushTop: top, pushBottom: bottom, freeGapTop: gapTop, xTop, freeGapBottom: gapBottom, xBottom,
    margin: MATERIALS[p.material].sigmaW(p.t)[0] / sar - 1, roller1, perBearing: roller1 / BEARINGS };
}
// Pulls that meet the choice rule of fit.mjs
function window(p) {
  const sw = MATERIALS[p.material].sigmaW(p.t)[0], good = [];
  let start;
  for (const T of pulls) {
    let s;
    try { s = shape(p, T / W, { start }); } catch (e) { continue; }
    start = s.y;
    const f = stressAndLife(p, s);
    const sar = Math.max(0, ...f.cycles.map((c) => (c.mean > 0 ? c.amp / (1 - c.mean / f.Rm) : c.amp)));
    const [top, , bottom] = s.carriageForces.map((c) => c.n * W);
    if (top < 1e-3 && bottom < 1e-3 && f.life[0] === Infinity && sar / sw <= 1 / MARGIN) good.push(T);
  }
  return good.length ? [Math.min(...good), Math.max(...good)] : null;
}

const out = { pull: PULL, margin: MARGIN };
const f2 = (v) => v.toFixed(2), f0 = (v) => v.toFixed(0);

// A: the page
{
  const p = page(0.25), s = shape(p, PULL / p.width), ch = channel({ ...p, carriage: true });
  const lift = p.dz + p.D + p.t;
  let gap = Infinity;   // the same measure as fit.mjs: ceiling height - t - strip centre line
  for (let i = 0; i < s.x.length; i++) { const c = ch.ceiling(s.x[i]); if (c) gap = Math.min(gap, c.h - p.t - s.y[i]); }
  out.page = { archAboveRollers: s.archTop - lift, strip_top_over_ceiling: -gap };
  console.log(`A  page default layout, 0.25 mm, ${PULL} N: arch ${f2(out.page.archAboveRollers)} mm above rollers 2/3, ` +
    `${f2(out.page.strip_top_over_ceiling)} mm into the ${p.clear} mm ceiling`);
}

// B: inward only, rollers at today's height, flat top 0 or 3 mm lower
out.inward = [];
console.log("\nB  rollers 2/3 at today's height, moved inward, 0.25 mm");
console.log("   flat top lower  shift  free strip: room under ceiling  walls: push from carriage-top  pulls that work");
for (const flatDrop of [0, 3]) for (const shift of [0, 4, 8, 12, 16, 20]) {
  const p = stage(0.25, { shift, flatDrop }), r = { flatDrop, shift, ...point(p), window: window(p) };
  out.inward.push(r);
  console.log(`   ${flatDrop} mm            ${String(shift).padStart(2)} mm  ${f2(r.freeGapTop).padStart(6)} mm                     ` +
    `${f0(r.pushTop).padStart(3)} N                          ${r.window ? r.window.join("-") + " N" : "none"}`);
}

// C: outward and down along today's slope
out.outward = [];
console.log("\nC  rollers 2/3 outward and down along today's slope, carriage-bottom kept");
console.log("   t     edge R  slope cut  out  down   push top/bottom  margin   roller 1 (per bearing)  pulls that work");
const cases = [];
for (const t of [0.15, 0.25]) for (const o of [0, 2, 4, 6]) cases.push([t, o, 0, 0]);
for (const t of [0.2, 0.25]) for (const R of [40, 80]) for (const o of [2, 4, 6]) cases.push([t, o, R, 0]);
for (const t of [0.2, 0.25]) for (const o of [2, 4, 6]) cases.push([t, o, 80, 2]);
for (const [t, o, edgeR, reliefDepth] of cases) {
  const p = outward(t, { out: o, edgeR, reliefDepth });
  const r = { t, out: o, down: 1.5 - p.dz, edgeR, reliefDepth, ...point(p), window: window(p) };
  out.outward.push(r);
  console.log(`   ${t.toFixed(2)}  ${String(edgeR).padStart(3)} mm  ${reliefDepth} mm       ${o}    ${f2(r.down)}   ` +
    `${f0(r.pushTop).padStart(3)} / ${f0(r.pushBottom).padStart(3)} N    ${f0(r.margin * 100).padStart(4)} %   ` +
    `${f0(r.roller1).padStart(4)} N (${f0(r.perBearing)} N)          ${r.window ? r.window.join("-") + " N" : "none"}`);
}

writeFileSync(new URL("alternatives.json", OUT), JSON.stringify(out, null, 1) + "\n");
