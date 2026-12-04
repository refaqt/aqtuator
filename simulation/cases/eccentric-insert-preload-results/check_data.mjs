// Checks the data of the eccentric insert preload page before it is published.
// Node 18 or newer, no packages:
//   node simulation/cases/eccentric-insert-preload-results/check_data.mjs
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const ctx = { window: {}, Math };
ctx.globalThis = ctx;
vm.createContext(ctx);
for (const f of ["preload_model.js", "preload_data.js", "fem_fields.js"]) {
  vm.runInContext(fs.readFileSync(path.join(here, f), "utf8"), ctx, { filename: f });
}
new vm.Script(fs.readFileSync(path.join(here, "page.js"), "utf8"), { filename: "page.js" });

const D = ctx.window.PRELOAD_DATA;
const F = ctx.window.FEM_FIELDS;
const M = ctx.window.PreloadModel;
let failed = 0;
function check(ok, text) {
  console.log((ok ? "ok    " : "FAIL  ") + text);
  if (!ok) failed++;
}

// 1. The JavaScript model gives the same numbers as model.py.
let worst = 0, count = 0;
for (const pr of D.probes) {
  const q = M.derive(Object.assign({}, D.params, { floor: pr.floor }));
  const js = M.evaluate(q, pr.delta);
  for (const [k, v] of Object.entries(pr.out)) {
    if (typeof v !== "number") continue;
    const d = Math.abs(js[k] - v) / Math.max(1e-9, Math.abs(v));
    worst = Math.max(worst, Math.abs(v) < 1e-9 ? Math.abs(js[k]) : d);
    count++;
  }
}
check(count > 100 && worst < 1e-9, `JavaScript model equals model.py (${count} numbers, worst relative difference ${worst.toExponential(1)})`);

// 2. The finite element runs are all there and sound.
const runs = D.fea_runs;
check(runs.length === D.fea_settings.runs.length + 1, `${runs.length} finite element runs (case.toml lists ${D.fea_settings.runs.length} plus the mesh check)`);
for (const r of runs) {
  const ax = r.axial_force_n / D.values.preload_n;
  if (Math.abs(ax - 1) > 0.05) check(false, `${r.tag}: axial force ${r.axial_force_n.toFixed(0)} N is not the preload (${(100 * (ax - 1)).toFixed(1)} %)`);
  if (!(r.shoulder_force_n >= 0)) check(false, `${r.tag}: shoulder force missing`);
}
check(failed === 0, "every run holds the preload within 5 % (the cut in the screw carries the preload)");

// 3. Fields for the 3D view.
const n = (b64) => Buffer.from(b64, "base64").length / 4;
for (const [tag, f] of Object.entries(F)) {
  const ok = n(f.xyz) === 3 * f.n && n(f.u) === 3 * f.n && n(f.vm) === f.n && n(f.pe) === f.n &&
    Object.values(f.tris).every((t) => n(t) % 3 === 0);
  check(ok, `${tag}: ${f.n} surface nodes, every field complete`);
}

if (failed) { console.log(`${failed} check(s) failed`); process.exit(1); }
console.log("all checks passed");
