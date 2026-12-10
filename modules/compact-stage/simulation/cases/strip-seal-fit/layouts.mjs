// Strip layouts in the compact stage, as inputs for the seal strip designer solver.
// Shared by thickness_fig.mjs and alternatives.mjs. Heights from the assembly of 2026-12-09:
// rollers 1/4 axis z 45, rollers 2/3 axis z 46.5, carriage-bottom flat top z 51.5 (= roller 2/3
// tops), carriage-top ceiling z 53.5 and slopes 19.44 degrees, roller 1 to roller 2 36.833 mm.
import { DEFAULTS } from "../../../../../simulation/cases/strip-seal-designer/strip_model.js";

export const W = 185.6;                        // strip width, mm
export const SLOPE = 19.44;                    // degrees, both carriage halves
export const TAN = Math.tan(SLOPE * Math.PI / 180);
const A0 = 36.833;                             // roller 1 to roller 2 today, mm
const XS0 = A0 - 8.45;                         // end of the sloped ceiling of carriage-top, from roller 1

// Rollers 2/3 go down by `drop` (with the flat top of carriage-bottom) and inward by `shift`.
// Carriage-top stays as it is. The strip pocket is as deep as the strip: its top stays at z 40.
export function stage(t, { drop = 0, shift = 0, flatDrop = 0, carriage = true } = {}) {
  const floor = 40 - t, a = A0 + shift, clear = 53.5 - floor;
  const xs = Math.min(a - 8.45, (clear - t - 0.5) / TAN);
  return { ...DEFAULTS, t, width: W, a, b: 112 - 2 * shift, stick: 0.5, clear, liner: 0, linerWidth: 0,
    length: 427, dz: 46.5 - drop - 45, stick23: flatDrop, slope: SLOPE, ceilOut: a - xs, carriage };
}

// Rollers 2/3 move outward by `out` along today's slope and down by TAN * out. Carriage-bottom stays
// as it is (flat top z 51.5, edge at today's roller 2), with the edge rounded by `edgeR` and the
// slope cut `reliefDepth` lower up to 4 mm before the new roller 2.
export function outward(t, { out = 0, edgeR = 0, reliefDepth = 0, carriage = true } = {}) {
  const floor = 40 - t, a = A0 - out, clear = 53.5 - floor;
  return { ...DEFAULTS, t, width: W, a, b: 112 + 2 * out, stick: 0.5, clear, liner: 0, linerWidth: 0,
    length: 427, dz: 1.5 - TAN * out, stick23: 0, slope: SLOPE, ceilOut: a - XS0, carriage,
    edgeA: A0, flatH: 11.5 + t, edgeR, reliefTo: reliefDepth > 0 ? a - 4 : null, reliefDepth };
}

// The default layout of the strip seal page (refaqt.github.io/aqtuator/strip-seal/), free strip.
// No plastic liner on the ceiling, as in the run of 2026-12-09 ("carriage ceiling 13.50 mm, not modelled").
export const page = (t) => ({ ...DEFAULTS, t, carriage: false, liner: 0, linerWidth: 0 });
