// Drawing of the optimised layouts of roller_position.mjs: the room for the strip (U above, L below,
// with the fitted slope of carriage-bottom), the gap bands, the rollers and the strip at the pull
// and at +/- the pull band. Half the strip (roller 1 to the middle); heights 4 times larger.
// Run from the repository root, after roller_position.mjs:
//   node modules/compact-stage/simulation/cases/strip-seal-fit/roller_position_fig.mjs robust_t30 robust_t45
// Writes results/strip-seal-fit/roller_position.svg.
import { readFileSync, writeFileSync } from "node:fs";
import { A0, CEIL, E0, END, GAP, L, SPAN, T_STRIP, TOP, U, Z23, evaluate, setGap } from "./roller_model.mjs";
import { TAN } from "./layouts.mjs";

const OUT = new URL("../../results/strip-seal-fit/", import.meta.url);
const tags = process.argv.slice(2);
const VX = 9, VZ = 36, PW = 1000, PH = 650, X0 = 50, DMIN = -4, DMAX = SPAN / 2 + 2, ZMIN = 38.5;
const X = (d) => X0 + (d - DMIN) * VX;
let svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${PW}" height="${PH * tags.length + 60}" font-family="Arial" font-size="13">
<rect width="100%" height="100%" fill="white"/>
<text x="${X0}" y="24" font-size="15" font-weight="bold">0.25 mm seal strip, roller 2 moved for the lowest bearing load. Half the strip; heights drawn 4 times larger.</text>
<text x="${X0}" y="42" fill="#555">Red: strip at the pull, thin red: pull - and + the band. Grey: carriage-top (U). Green: carriage-bottom (L) with the new slope; light green: today's slope. Dashed: the gap the strip keeps (in each title).</text>`;
tags.forEach((tag, row) => {
  const r = JSON.parse(readFileSync(new URL(`roller_position_${tag}.json`, OUT)));
  const o = r.optimum, sl = r.slope ?? r.slopeAtEmax, band = r.band ?? 0;
  setGap(r.gap ?? 0.2);
  const x2 = A0 + o.dx, oy = 60 + row * PH;
  const Z = (z) => oy + PH - 25 - (z - ZMIN) * VZ;
  const poly = (pts, attrs) => `<polyline points="${pts.map(([d, z]) => `${X(d).toFixed(1)},${Z(z).toFixed(1)}`).join(" ")}" fill="none" ${attrs}/>`;
  svg += `<text x="${X0}" y="${oy + 14}" font-weight="bold">${tag}: roller 2 ${o.dx.toFixed(2)} mm inward, ${(-o.dz).toFixed(2)} mm down (axis z ${o.roller2.z.toFixed(2)}), ` +
    `pull ${o.T} N (window ${r.pullWindow.join("-")} N), ${o.perBearing.toFixed(0)} N per bearing, gap ${GAP} mm</text>`;
  svg += `<text x="${X0}" y="${oy + 31}" fill="#183">Slope of carriage-bottom: ${sl.angle.toFixed(1)} deg, edge ${(sl.e - E0).toFixed(2)} mm inward, flat at z 39.5 outward of d ${sl.dFlat.toFixed(1)} mm` +
    ` (steepest allowed here ${(sl.angleMax ?? r.theta).toFixed(1)} deg)${r.slope ? "" : " - NOT within the limit"}</text>`;
  // boundaries and bands
  const up = [], upB = [], lo = [], loB = [], today = [];
  for (let d = 0; d <= DMAX; d += 0.1) {
    up.push([d, U(d)]); upB.push([d, U(d) - GAP]);
  }
  const segs = [], segsB = [];
  let cur = [], curB = [];
  for (let d = END; d <= DMAX; d += 0.05) {
    const h = L(d, x2, sl.e, sl.s);
    if (h == null) { if (cur.length) { segs.push(cur); segsB.push(curB); cur = []; curB = []; } continue; }
    cur.push([d, h]); curB.push([d, h + GAP]);
  }
  if (cur.length) { segs.push(cur); segsB.push(curB); }
  for (let d = END; d <= E0; d += 0.1) today.push([d, Math.max(39.5, TOP - TAN * (E0 - d))]);
  svg += poly(today, `stroke="#9d9" stroke-width="1.2"`);
  svg += poly(up, `stroke="#555" stroke-width="1.8"`) + poly(upB, `stroke="#555" stroke-dasharray="4,3"`);
  for (let i = 0; i < segs.length; i++) svg += poly(segs[i], `stroke="#2a7" stroke-width="1.8"`) + poly(segsB[i], `stroke="#2a7" stroke-dasharray="4,3"`);
  svg += `<line x1="${X(DMIN)}" y1="${Z(40)}" x2="${X(DMAX)}" y2="${Z(40)}" stroke="#bbb"/><text x="${X(DMIN)}" y="${Z(40) + 15}" fill="#888">base top z 40</text>`;
  // rollers
  for (const [d, zc] of [[0, 45], [x2, Z23 + o.dz]]) {
    svg += `<ellipse cx="${X(d)}" cy="${Z(zc)}" rx="${5 * VX}" ry="${5 * VZ}" fill="none" stroke="#36c" stroke-width="1.5"/>`;
  }
  // strips (underside and top surface)
  const pulls = band ? [o.T - band, o.T + band, o.T] : [o.T];
  let start;
  for (const T of pulls) {
    const e = evaluate(o.dx, o.dz, T, start);
    start = e.s.y;
    const topS = [], botS = [];
    for (let i = 0; i < e.s.x.length; i += 2) {
      const d = e.s.x[i];
      if (d < DMIN || d > DMAX) continue;
      topS.push([d, 40 + e.s.y[i]]); botS.push([d, 40 - T_STRIP + e.s.y[i]]);
    }
    const main = T === o.T;
    svg += poly(topS, `stroke="#d22" stroke-width="${main ? 1.6 : 0.7}"`) + poly(botS, `stroke="#d22" stroke-width="${main ? 1.6 : 0.7}"`);
  }
  svg += `<text x="${X(CEIL > 0 ? 60 : 0)}" y="${Z(CEIL) - 6}" fill="#555">carriage-top ceiling z 53.5</text>`;
  svg += `<text x="${X(x2 + 9)}" y="${Z(TOP) + 16}" fill="#183">top face z 51.5</text>`;
  svg += `<text x="${X(x2) - 4}" y="${Z(Z23 + o.dz) + 5}" fill="#36c">2</text><text x="${X(0) - 4}" y="${Z(45) + 5}" fill="#36c">1</text>`;
});
svg += "</svg>\n";
writeFileSync(new URL("roller_position.svg", OUT), svg);
console.log("wrote", new URL("roller_position.svg", OUT).pathname);
