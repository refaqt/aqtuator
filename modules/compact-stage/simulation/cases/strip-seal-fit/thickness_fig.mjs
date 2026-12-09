// Drawing of the 0.25 mm seal strip at 270 N in six layouts. The strip is solved free (no carriage
// walls), so where it would touch a carriage half the drawing shows it crossing that face.
// Run from the repository root (a few seconds):
//   node modules/compact-stage/simulation/cases/strip-seal-fit/thickness_fig.mjs
// Writes results/strip-seal-fit/thickness_strip.svg. Heights are drawn 4 times larger than lengths.
import { writeFileSync } from "node:fs";
import { channel, layout, shape } from "../../../../../simulation/cases/strip-seal-designer/strip_model.js";
import { W, stage, outward, page } from "./layouts.mjs";

const OUT = new URL("../../results/strip-seal-fit/", import.meta.url);
const t = 0.25, PULL = 270;
const panels = [
  ["A  The strip seal page, default layout (rollers 2/3 at full height)", page(t), true],
  ["B  Today's CAD: rollers 2/3 0.5 mm down", stage(t)],
  ["C  Magnet tracks in a 3 mm pocket: rollers 2/3 and the flat top 3 mm lower, not moved inward", stage(t, { drop: 3 })],
  ["D  2 mm pocket: rollers 2/3 and the flat top 2 mm lower, and 4 mm inward", stage(t, { drop: 2, shift: 4 })],
  ["E  3 mm pocket, but rollers 2/3 at today's height and 8 mm inward (flat top 3 mm lower)", stage(t, { shift: 8, flatDrop: 3 })],
  ["F  Rollers 2/3 4 mm outward and 1.4 mm down the slope, edge rounded R 80, lower slope cut 2 mm", outward(t, { out: 4, edgeR: 80, reliefDepth: 2 })],
];
const notes = {
  A: "", B: "", C: "", D: "",
  E: "",
  F: "but the fatigue margin is -2 % (20 % wanted)",
};

const VX = 3.6, VZ = 14.4, PW = 900, PH = 330, X0 = 40;
let svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${PW}" height="${PH * panels.length + 60}" font-family="Arial" font-size="13">
<rect width="100%" height="100%" fill="white"/>
<text x="${X0}" y="24" font-size="15" font-weight="bold">0.25 mm seal strip at ${PULL} N, solved without carriage walls. Heights drawn 4 times larger than lengths.</text>
<text x="${X0}" y="42" fill="#555">Red: strip. Blue: rollers. Dark grey: carriage-top underside. Green: top of carriage-bottom. Dashed: carriage-top ceiling z 53.5.</text>`;
panels.forEach(([title, p, isPage], row) => {
  const s = shape({ ...p, carriage: false }, PULL / (p.width ?? W)), L = layout(p);
  const oy = 60 + row * PH, x4 = L.rollers[3];
  const zOf = (y) => y + 40 - p.t / 2;     // assembly z of a height above the profile (strip centre)
  const X = (x) => X0 + (x + 15) * VX, Z = (z) => oy + PH - 30 - (z - 38) * VZ;
  svg += `<text x="${X0}" y="${oy + 14}" font-weight="bold">${title}</text>`;
  svg += `<line x1="${X(-15)}" y1="${Z(40)}" x2="${X(x4 + 15)}" y2="${Z(40)}" stroke="#999" stroke-width="2"/>`;
  svg += `<text x="${X(-14)}" y="${Z(40) + 15}" fill="#777">top of the base z 40</text>`;
  const ceil = zOf(p.clear - p.t / 2);
  svg += `<line x1="${X(0)}" y1="${Z(ceil)}" x2="${X(x4)}" y2="${Z(ceil)}" stroke="#666" stroke-dasharray="6,4"/>`;
  if (!isPage) {
    const ch = channel({ ...p, carriage: true });
    let top = "", bot = "";
    const segs = [];
    for (let x = 0; x <= x4; x += 0.25) {
      const c = ch.ceiling(x), f = ch.floor(x);
      if (c) top += `${X(x).toFixed(1)},${Z(zOf(c.h - p.t / 2)).toFixed(1)} `;
      if (f) bot += `${X(x).toFixed(1)},${Z(zOf(f.h + p.t / 2)).toFixed(1)} `;
      else if (bot) { segs.push(bot); bot = ""; }
    }
    if (bot) segs.push(bot);
    svg += `<polyline points="${top}" fill="none" stroke="#555" stroke-width="1.6"/>`;
    for (const sg of segs) svg += `<polyline points="${sg}" fill="none" stroke="#2a7" stroke-width="1.6"/>`;
  }
  L.centres.forEach(([xc, yc], i) => {
    svg += `<ellipse cx="${X(xc)}" cy="${Z(zOf(yc))}" rx="${5 * VX}" ry="${5 * VZ}" fill="none" stroke="#36c" stroke-width="1.5"/>`;
    svg += `<text x="${X(xc) - 4}" y="${Z(zOf(yc)) + 5}" fill="#36c">${i + 1}</text>`;
  });
  let pts = "", maxz = -1e9;
  for (let i = 0; i < s.x.length; i += 2) {
    const x = s.x[i];
    if (x < -15 || x > x4 + 15) continue;
    const z = zOf(s.y[i]);
    pts += `${X(x).toFixed(1)},${Z(z).toFixed(1)} `;
    maxz = Math.max(maxz, z);
  }
  svg += `<polyline points="${pts}" fill="none" stroke="#d22" stroke-width="2.2"/>`;
  // Smallest room to each carriage half, along the strip
  let gapTop = Infinity, gapBot = Infinity;
  const ch = channel({ ...p, carriage: true });
  for (let i = 0; i < s.x.length; i++) {
    const c = ch.ceiling(s.x[i]), f = ch.floor(s.x[i]);
    if (c) gapTop = Math.min(gapTop, c.h - p.t - s.y[i]);
    if (!isPage && f) gapBot = Math.min(gapBot, s.y[i] - f.h);
  }
  const say = (g, what) => (g >= 0 ? `${g.toFixed(2)} mm free to ${what}` : `${(-g).toFixed(2)} mm INTO ${what}`);
  const line = isPage ? say(gapTop, "the ceiling") : `${say(gapTop, "carriage-top")}, ${say(gapBot, "carriage-bottom")}`;
  const note = notes[title[0]];
  svg += `<text x="${X0}" y="${oy + 31}" fill="${gapTop < 0 || gapBot < 0 ? "#d22" : "#183"}" font-weight="bold">${line}</text>`;
  if (note) svg += `<text x="${X0 + 430}" y="${oy + 31}" fill="#d22">${note}</text>`;
});
svg += "</svg>\n";
writeFileSync(new URL("thickness_strip.svg", OUT), svg);
console.log("wrote", new URL("thickness_strip.svg", OUT).pathname);
