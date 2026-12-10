// The model of roller_position.mjs: the room for the 0.25 mm seal strip between the carriage halves
// (U and L), and the free strip at one roller 2/3 position and pull, with its gaps and stresses.
// Layout of 2026-12-10: forcer and magnet tracks 3 mm lower, carriage-top unchanged, top face of
// carriage-bottom at z 51.5, its slope free with the edge at most 2 mm inward.
import { readFileSync } from "node:fs";
import { DEFAULTS, MATERIALS, shape, stressAndLife } from "../../../../../simulation/cases/strip-seal-designer/strip_model.js";
import { W, TAN } from "./layouts.mjs";

// Fixed geometry, assembly coordinates (mm), from the assembly of 2026-12-09 (layouts.mjs)
export const T_STRIP = 0.25;
export const A0 = 36.833;            // roller 1 to roller 2 today
export const B0 = 112;               // roller 2 to roller 3 today
export const SPAN = 2 * A0 + B0;     // roller 1 to roller 4: rollers 1 and 4 do not move
export const Z23 = 46.5;             // axis of rollers 2/3 today (rollers 1/4: z 45)
export const ROOF0 = 40.5;           // carriage-top underside at roller 1
export const XS = A0 - 8.45;         // end of the sloped ceiling of carriage-top: d 28.383
export const CEIL = 53.5;            // flat ceiling of carriage-top
export const TOP = 51.5;             // top face of carriage-bottom
export const E0 = A0;                // edge slope / top face today (on the roller 2 axis)
export const EMAX = A0 + 2;          // the edge may move at most 2 mm inward
export const END = A0 - 34;          // carriage end, d 2.833 (slope 34 mm long in carriage-bottom)
export const ZLOW = 39.5;            // the slope ends flat at today's low end, z 39.5: no deeper cut than today
export const TOL = 0.005;            // mm: a re-solved strip differs by a few micrometres
export const POCKET = [-5.5, 8];     // roller pocket opening in the top face, from the roller axis (Sketch013)
export let GAP = 0.2;                // room the strip keeps to both carriage halves (setGap changes it)
export function setGap(g) { GAP = g; }
export const MARGIN = 1.1;           // 10 % below the fatigue limit (asked on 2026-12-10; fit.mjs uses 20 %)
export const BEARINGS = 4;           // per roller place: rollers on sides a and b, two bearings each

// Step 1: the boundaries. The strip is symmetric, so d = distance from the nearest outer roller.
export const U = (d) => (d < XS ? ROOF0 + TAN * d : CEIL);
// Lower boundary with the edge at e and the slope `s` (tan of its angle) below it. s = Infinity:
// the slope is still free (step 2). Returns null where there is no floor.
// zmin: optional lowest slope height from the CAD (carriage_limits.json); with s = Infinity it is the
// floor itself (the slope follows the CAD limits, a step function).
export function L(d, x2, e = EMAX, s = Infinity, zmin = null) {
  if (d > x2 + POCKET[0] && d < x2 + POCKET[1]) return null;   // roller pocket opening
  if (d >= e) return TOP;
  if (d < END) return null;
  if (s === Infinity) return zmin ? zmin(d) : null;
  return Math.max(ZLOW, TOP - s * (e - d));
}

export const params = (dx, dz) => ({ ...DEFAULTS, t: T_STRIP, width: W, a: A0 + dx, b: B0 - 2 * dx,
  dz: Z23 + dz - 45, carriage: false, liner: 0, linerWidth: 0, length: 427, stick: 0.5, slope: 19.44 });

// Strip centre line at d (left half; the strip is symmetric), linear between grid points
function interp(s, d) {
  const i = Math.floor((d - s.x[0]) / (s.x[1] - s.x[0]));
  const f = (d - s.x[i]) / (s.x[i + 1] - s.x[i]);
  return s.y[i] + f * (s.y[i + 1] - s.y[i]);
}

// The free strip, with its gaps and stresses. Heights: strip top z = 40 + y, underside z = 40 - t + y
// (the profile is the pocket floor at 40 - t; y is the centre line, 0 when the strip lies flat).
export function evaluate(dx, dz, T, start, floor = {}, theta = 90) {
  const p = params(dx, dz), x2 = p.a;
  const s = shape(p, T / W, { start });
  const f = stressAndLife(p, s);
  const sar = Math.max(0, ...f.cycles.map((c) => (c.mean > 0 ? c.amp / (1 - c.mean / f.Rm) : c.amp)));
  const sw = MATERIALS[p.material].sigmaW(p.t)[0];
  let g1 = Infinity, g2 = Infinity, d1 = 0, d2 = 0;
  for (let i = 0; i < s.x.length; i++) {
    const x = s.x[i];
    if (x < 0 || x > SPAN) continue;
    const d = Math.min(x, SPAN - x);
    const up = U(d) - (40 + s.y[i]);
    if (up < g1) { g1 = up; d1 = d; }
    const h = L(d, x2, floor.e, floor.s, floor.zmin);
    if (h != null) { const lo = 40 - p.t + s.y[i] - h; if (lo < g2) { g2 = lo; d2 = d; } }
  }
  // Corners of the top face, checked exactly (the 0.1 mm grid can step over them): the slope edge
  // (unless the roller pocket cuts it away), and both edges of the roller pocket opening.
  const e = floor.e ?? EMAX, open = (d) => d > x2 + POCKET[0] && d < x2 + POCKET[1];
  const corners = [x2 + POCKET[1]];
  if (!open(e)) corners.push(e, x2 + POCKET[0]);
  for (const dc of corners) {
    const h = L(dc, x2, floor.e, floor.s, floor.zmin) ?? TOP;
    if (dc < END || dc > SPAN / 2) continue;
    const lo = 40 - p.t + interp(s, dc) - h;
    if (lo < g2) { g2 = lo; d2 = dc; }
  }
  // The slope this strip needs, for each edge position e (today's edge to 2 mm inward): the steepest
  // plane through (e, 51.5) that stays 0.2 mm under the strip where the slope is visible (carriage end
  // to the roller pocket). It must not be steeper than the allowed plane for that e: sMax(e) from the
  // CAD limits, or tan(theta). Where the roller pocket does not cut the edge away, the top face in front
  // of the pocket must also clear the strip by 0.2 mm. The best e counts.
  let sNeed = 0, g4 = floor.s == null ? -Infinity : 0, eBest = floor.e ?? null;
  if (floor.s == null) {
    const ys = [];
    for (let i = 0; i < s.x.length; i++) {
      if (s.x[i] < 0 || s.x[i] > SPAN) continue;
      const d = Math.min(s.x[i], SPAN - s.x[i]);     // both halves: the solved strip is not exactly symmetric
      if (d >= END && d < EMAX) ys.push([d, 40 - p.t + s.y[i]]);
    }
    for (let e = E0; e <= EMAX + 1e-9; e += 0.25) {
      const dTo = Math.min(e, x2 + POCKET[0]);
      let need = 0, faceOk = true;
      for (const [d, under] of ys) {
        if (d < dTo) need = Math.max(need, (TOP - under + GAP) / (e - d));
        else if (!open(d) && d >= e && under - TOP < GAP - TOL) faceOk = false;   // top face in front of the pocket
      }
      if (!open(e) && 40 - p.t + interp(s, e) - TOP < GAP - TOL) faceOk = false;  // the edge itself
      const allowed = floor.sMax ? floor.sMax(e) : Math.tan(theta * Math.PI / 180);
      const margin = faceOk ? (Math.atan(allowed) - Math.atan(need)) * 180 / Math.PI : -90;
      if (margin > g4) { g4 = margin; sNeed = need; eBest = e; }
    }
  }
  const angle = Math.atan(sNeed) * 180 / Math.PI;   // at the best edge position
  const F = s.rollerForces.map((r) => Math.hypot(r.fx, r.fy) * W);
  const r = { dx, dz, T, s, angle, g4, eBest, g1: g1 - GAP, d1, g2: g2 - GAP, d2, sar, g3: sw / MARGIN - sar, sw,
    infinite: f.life[0] === Infinity, peak: f.peak, rMin: s.rMin, F1: F[0], F2: F[1] };
  r.f = Math.max(r.F1, r.F2) / BEARINGS;
  r.ok = r.g1 >= 0 && r.g2 >= 0 && r.g3 >= 0 && r.g4 >= 0 && r.infinite;
  return r;
}


// The lowest slope height from carriage_check.py (LIMITS mode) as a step function of d: at each d
// the higher of the two table rows around it (a safe side for a 0.5 mm table).
// sideWall: material kept over the outer flanges of carriage-bottom (outside the rails); null: no limit there.
export function loadLimits(path, sideWall = 1.0) {
  const t = JSON.parse(readFileSync(path)).table.map((r) => ({ ...r,
    z_min: sideWall == null || r.side_air_top == null ? r.z_min : Math.max(r.z_min, r.side_air_top + sideWall) }));
  const zmin = (d) => {
    if (d <= t[0].d) return t[0].z_min;
    for (let i = 1; i < t.length; i++) if (d <= t[i].d) return Math.max(t[i - 1].z_min, t[i].z_min);
    return t[t.length - 1].z_min;
  };
  // Steepest plane through (e, TOP) that stays on or above zmin: tan = min over d of (TOP - zmin) / (e - d)
  const sMax = (e) => {
    let m = Infinity;
    // rows at or below ZLOW are covered by the flat part of the slope
    for (const r of t) if (r.d >= END && r.d < e && r.z_min > ZLOW + 1e-9) m = Math.min(m, (TOP - r.z_min) / (e - r.d));
    return m;
  };
  return { zmin, sMax, table: t };
}
