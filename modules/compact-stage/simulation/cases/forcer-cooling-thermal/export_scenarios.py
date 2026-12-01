# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Write the scenario data of the thermal results page.

Run it with the Python that comes with FreeCAD, from the repository root,
after the scenario runs (THERMAL_SCENARIO=... run_thermal.py) and lumped.py:

    freecadcmd modules/compact-stage/simulation/cases/forcer-cooling-thermal/export_scenarios.py

It writes simulation/cases/forcer-cooling-thermal-results/thermal_scenarios.js:

- every scenario of scenarios.toml that has a result file in
  results/forcer-cooling-thermal/scenarios/ (thermal_<name>.json);
- the simple network model (lumped.json);
- the temperature of each steady scenario on the points of the 3D view
  (thermal_fields.js), when its field (exports/scenario_<name>.npz) exists.

thermal_fields.js itself does not change: the scenario temperatures are
sampled on its points. Each point takes the value of the closest point on the
surface of the same part of the solver mesh.
"""

import base64
import functools
import json
import os
import sys
import tomllib

import numpy as np

print = functools.partial(print, flush=True)
CASE = "forcer-cooling-thermal"


def module_root():
    here = globals().get("__file__")
    if here:
        return os.path.abspath(os.path.join(os.path.dirname(here), "..", "..", ".."))
    return os.path.join(os.getcwd(), "modules", "compact-stage")


ROOT = module_root()
REPO = os.path.abspath(os.path.join(ROOT, "..", ".."))
HERE = os.path.join(ROOT, "simulation", "cases", CASE)
sys.path.insert(0, HERE)
os.environ["THERMAL_NO_MAIN"] = "1"
import fem          # noqa: E402
import run_thermal  # noqa: E402

HEADER = ("// SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors\n"
          "// SPDX-License-Identifier: GPL-3.0-or-later\n"
          "// Made by modules/compact-stage/simulation/cases/forcer-cooling-thermal/export_scenarios.py. Do not edit.\n")
PAGE = os.path.join(REPO, "simulation", "cases", "forcer-cooling-thermal-results")


def q16(values):
    v = np.asarray(values, dtype=float)
    lo, hi = float(v.min()), float(v.max())
    span = hi - lo if hi > lo else 1.0
    q = np.round((v - lo) / span * 65535.0).astype("<u2")
    return {"lo": lo, "hi": hi, "b64": base64.b64encode(q.tobytes()).decode("ascii")}


def unq16(q):
    raw = np.frombuffer(base64.b64decode(q["b64"]), dtype="<u2").astype(float)
    return q["lo"] + raw / 65535.0 * (q["hi"] - q["lo"])


def load_js(path, var):
    with open(path) as f:
        txt = f.read()
    a = txt.index("window.%s = " % var) + len("window.%s = " % var)
    return json.loads(txt[a:txt.rindex(";")])


def thin_history(h, keep=("t", "P", "forcer_max", "carriage_bottom_max", "carriage_bottom_mean", "cooling_block_max",
                          "carriage_top_mean", "base_mean", "water_out")):
    return [{k: x[k] for k in keep if k in x} for x in h]


def main():
    res_dir = os.path.join(ROOT, "simulation", "results", CASE)
    sdir = os.path.join(res_dir, "scenarios")
    with open(os.path.join(HERE, "scenarios.toml"), "rb") as f:
        scn = tomllib.load(f)
    out = {"scenarios": [], "fields": {}, "limits": scn.get("limits", {}), "defaults": scn.get("defaults", {})}
    for s in scn["scenario"]:
        p = os.path.join(sdir, "thermal_%s.json" % s["name"])
        if not os.path.exists(p):
            print("no result for scenario %s: skipped" % s["name"])
            continue
        with open(p) as f:
            r = json.load(f)
        r.pop("Tw", None)
        if "history" in r:
            r["history"] = thin_history(r["history"])
        if "start" in r:
            r["start"].pop("water_profile", None)
        out["scenarios"].append(r)
        print("scenario %-22s %s" % (s["name"], r.get("kind")))
    lp = os.path.join(sdir, "lumped.json")
    if os.path.exists(lp):
        with open(lp) as f:
            L = json.load(f)
        for s in L.get("scenarios", []):
            if "history" in s:
                h = s["history"]
                step = max(1, len(h["t"]) // 200)
                s["history"] = {k: v[::step] for k, v in h.items()}
        out["lumped"] = L

    # temperature fields on the points of the 3D view
    names = [s["name"] for s in out["scenarios"]
             if os.path.exists(os.path.join(res_dir, "exports", "scenario_%s.npz" % s["name"]))]
    if names:
        F = load_js(os.path.join(PAGE, "thermal_fields.js"), "THERMAL_FIELDS")
        P = np.c_[unq16(F["x"]), unq16(F["y"]), unq16(F["z"])]
        body = np.frombuffer(base64.b64decode(F["body"]), dtype="<u1")
        cfg, geom, gdir = run_thermal.load()
        model = run_thermal.Model(cfg, geom, gdir)
        maps = {}
        for bi, b in enumerate(F["bodies"]):
            if b["name"] not in model.index:
                continue
            i = model.index[b["name"]]
            sel = np.where(body == bi)[0]
            pj = fem.Surface(model.xyz[i], model.faces[i]).project(P[sel])
            maps[bi] = (sel, pj["nodes"] + model.offset[i], fem.shape_tri(pj["lam"]))
        for nm in names:
            T = np.load(os.path.join(res_dir, "exports", "scenario_%s.npz" % nm))["T"]
            if len(T) < model.n:
                print("field of %s does not fit the mesh: skipped" % nm)
                continue
            Tv = np.full(len(P), np.nan)
            for sel, g, N in maps.values():
                Tv[sel] = (T[g] * N).sum(axis=1)
            Tv = np.where(np.isnan(Tv), np.nanmin(Tv), Tv)
            out["fields"][nm] = q16(Tv)
            print("field %-22s %.1f to %.1f C" % (nm, Tv.min(), Tv.max()))
    with open(os.path.join(PAGE, "thermal_scenarios.js"), "w") as f:
        f.write(HEADER)
        f.write("window.THERMAL_SCENARIOS = " + json.dumps(out, separators=(",", ":"), default=float) + ";\n")
    print("Done: %s" % os.path.join(PAGE, "thermal_scenarios.js"))


main()
