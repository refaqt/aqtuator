# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Run the wiper-strip-deflection case: every run of case.toml [[settings.runs]].

    doqs sim run modules/compact-stage/wiper-strip-deflection

or, without doqs (parameters then come from cad/params/default.csv):

    python modules/compact-stage/simulation/cases/wiper-strip-deflection/run.py

It runs the wiper sections, the strip, the coupling, the checks and the report. A
stage whose inputs did not change is read from work/ (see engine.py), so a second
run only redoes what changed. Set CHECK_MESH=1 to also run the mesh and front-length checks (two more strip runs).

Writes results/wiper-strip-deflection/outputs.json (read by doqs), summary.md,
and the figures fig_cross_section.svg, fig_wiper_<section>.svg and fig_top_<run>.svg.

Needs Python 3.11 or newer with numpy, and gmsh and ccx (FreeCAD 1.1 ships both;
see tools.find_tool).
"""
import concurrent.futures as cf
import csv
import json
import os
import platform
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parents[4]
RESULTS = Path(os.environ.get("DOQS_RESULTS_DIR", HERE.parent.parent / "results" / HERE.name))
WORK = RESULTS / "work"

import numpy as np   # noqa: E402

import checks   # noqa: E402
import engine   # noqa: E402
import figs     # noqa: E402


def read_params(case):
    """The parameters of [inputs] params: from doqs, or from cad/params/default.csv."""
    names = case["inputs"]["params"]
    if os.environ.get("DOQS_INPUTS"):
        inp = json.loads(Path(os.environ["DOQS_INPUTS"]).read_text(encoding="utf-8"))
        return {k: float(inp["params"][k]["value"]) for k in names}
    out = {}
    with open(ROOT / "modules/compact-stage/cad/params/default.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            key = row.get("alias") or row.get("name")
            if key in names:
                out[key] = float(row["value"])
    missing = [k for k in names if k not in out]
    if missing:
        raise RuntimeError(f"parameters not found in default.csv: {missing}")
    return out


def log(text):
    print(time.strftime("%H:%M:%S"), text, flush=True)


def main():
    case = engine.load_case()
    S = case["settings"]
    params = read_params(case)
    strip_req, runs = engine.default_requests(case, params)
    WORK.mkdir(parents=True, exist_ok=True)
    h = S["model"]["wiper_h"]

    # the wiper sections and the strip run at the same time: the strip uses most cores
    ncpu = os.cpu_count() or 2
    with cf.ThreadPoolExecutor(max_workers=2) as ex:
        fs = ex.submit(engine.strip, case, strip_req, WORK, log, max(1, ncpu - 2))
        wkeys = {}
        for r in runs:
            wkeys.setdefault(engine.digest(engine.wiper_request(r, h)), r)
        wres_by_key = {}
        for k, r in wkeys.items():
            wres_by_key[k] = engine.wiper(engine.wiper_request(r, h), WORK, log)
        sres = fs.result()
    resp = engine.response(sres)

    values = {}
    results = []
    for r in runs:
        wres = wres_by_key[engine.digest(engine.wiper_request(r, h))]
        cres = engine.couple_run(r, wres, sres, resp, case, params)
        results.append({"run": r, "wiper": wres, "couple": cres})
        ok = {k: v for k, v in cres["jobs"].items() if "push_max" in v}
        if not ok:
            raise RuntimeError(f"run {r['name']}: no wiper job gave a result")
        name = r["name"]
        values[f"{name}_push_down_max_mm"] = round(max(v["push_max"] for v in ok.values()), 5)
        values[f"{name}_force_per_wiper_n"] = round(max(v["force_per_wiper"] for v in ok.values()), 3)
        values[f"{name}_gap_brass_min_mm"] = round(min(v["gap_brass_min"] for v in ok.values()), 4)
        values[f"{name}_gap_brass_max_mm"] = round(max(v["gap_brass_max"] for v in ok.values()), 4)
        tys = [v["touch_y"][0] for v in ok.values() if v["touch_y"]]
        values[f"{name}_touch_from_y_mm"] = round(min(tys), 1) if tys else None
        values[f"{name}_roller1_force_min_n"] = round(min(v["roller_force"]["ROLL1"][2] for v in ok.values()), 3)
        values[f"{name}_beyond_wiper_reach"] = any(v["beyond_reach"] for v in ok.values())

    chk = checks.run_all(case, params, strip_req, runs, results, sres, resp, WORK, log,
                         mesh=os.environ.get("CHECK_MESH") == "1")
    values.update(chk["values"])

    figs.write_all(RESULTS, case, params, strip_req, results, sres, resp)
    write_summary(case, params, strip_req, results, sres, chk, values)
    (RESULTS / "outputs.json").write_text(json.dumps({
        "values": values,
        "tool": {"version": f"python {platform.python_version()}, " + tools_version()},
    }, indent=2) + "\n", encoding="utf-8")
    log("done: " + str(RESULTS / "summary.md"))


def tools_version():
    import tools
    try:
        import subprocess
        out = subprocess.run([tools.find_tool("ccx", "CCX"), "-v"], capture_output=True, text=True).stdout
        ver = next((ln.strip() for ln in out.splitlines() if "Version" in ln), "ccx")
    except Exception:            # noqa: BLE001 - only for the report
        ver = "ccx"
    return ver


def write_summary(case, params, strip_req, results, sres, chk, values):
    S = case["settings"]
    lim = S["limits"]["push_down_max"]
    L = ["# Seal strip and wiper: push-down across the width", "",
         "Written by run.py. Do not edit by hand.", "",
         "## Answer", ""]
    g = S["geometry"]
    zb = np.array(results[0]["couple"]["jobs"]["static"]["z_line_before"]) if results else None
    ys = np.array(sres["ys"])
    if zb is not None:
        L.append(f"- **Before any wiper**, the strip hangs low in the middle of the slot at the wiper line: "
                 f"its top is {g['base_top_z'] - zb.min():.2f} mm below the base top at y {ys[int(np.argmin(zb))]:.0f} mm, "
                 f"and {g['base_top_z'] - zb[np.argmin(abs(ys - 185))]:.2f} mm below at y 185 mm. The rollers hold the "
                 f"strip edges down up to roller 1; the middle takes a shorter path up into the carriage, has "
                 f"length to spare and sags. So a wiper that reaches {results[0]['run']['press']:.1f} mm "
                 f"below the nominal strip top only touches near the slot edges, and the brass scraper stands well "
                 f"above the strip in the middle.")
    for res in results:
        r, c = res["run"], res["couple"]
        worst = max((v for v in c["jobs"].values() if "push_max" in v), key=lambda v: v["push_max"])
        verdict = "within" if worst["push_max"] <= lim else "above"
        ty = worst["touch_y"]
        touch = (f"It touches the strip from y {ty[0]:.0f} to {ty[1]:.0f} mm (and the same on the other side)"
                 if ty else "It does not touch the strip")
        L.append(f"- **{r['name']}** ({res['wiper']['label']}, {r['material'].get('name', r['material_key'])}, "
                 f"press-in {r['press']:.2f} mm, friction {r['mu']}): {touch}. The wiper pushes the strip down "
                 f"by up to **{worst['push_max']:.3f} mm** at y {worst['push_max_y']:.0f} mm ({worst['label']}): "
                 f"{verdict} the {lim} mm limit. Wiper force {worst['force_per_wiper']:.1f} N per wiper. Gap under "
                 f"the brass {worst['gap_brass_min']:.2f} to {worst['gap_brass_max']:.2f} mm across the slot."
                 + (f" This worst case is extrapolated: the wiper model of this direction stopped at "
                    f"{worst['reach']:.2f} mm press-in (the lip jams), so treat it as a rough number."
                    if worst["beyond_reach"] else ""))
    L += ["", "## Every run and direction", "",
          "| Run | Strip moves | Largest push-down (mm) | Where (y, mm) | Touches from y (mm) "
          "| Gap under the brass, smallest to largest (mm) "
          "| Wiper force per wiper (N) | Friction per wiper (N) | Roller 1 force, half model (N) | Note |",
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for res in results:
        for kind, v in res["couple"]["jobs"].items():
            if "push_max" not in v:
                L.append(f"| {res['run']['name']} | {engine.JOB_LABEL[kind]} | no result | | | | | | | {v['error'][:80]} |")
                continue
            note = []
            if v["beyond_reach"]:
                note.append(f"needs press-in beyond the wiper result ({v['reach']:.2f} mm): extrapolated")
            if v["wiper_error"]:
                note.append(f"wiper model stopped at {v['reach']:.2f} mm")
            ty = f"{v['touch_y'][0]:.0f}" if v["touch_y"] else "none"
            L.append(f"| {res['run']['name']} | {v['label']} | {v['push_max']:.4f} | {v['push_max_y']:.0f} | {ty} | "
                     f"{v['gap_brass_min']:.3f} to {v['gap_brass_max']:.3f} | {v['force_per_wiper']:.2f} | {v['friction_per_wiper']:.2f} | "
                     f"{v['roller_force']['ROLL1'][2]:.1f} | {'; '.join(note)} |")
    L += ["", "## Checks", ""]
    for line in chk["lines"]:
        L.append(f"- {line}")
    L += ["", "## Inputs", "",
          f"- Strip: {strip_req['material']} (E {strip_req['E']:.0f} MPa, nu {strip_req['nu']}), "
          f"t {strip_req['t']} mm, pull {strip_req['pull_n']:.0f} N, {strip_req['front']:.0f} mm in front of the carriage.",
          f"- Parameters: " + ", ".join(f"{k} = {v:g}" for k, v in params.items()) + ".",
          f"- Strip model: {sres['cfg']['model']}, {sres['seconds']:.0f} s.", ""]
    for res in results:
        w = res["wiper"]
        L.append(f"- Wiper of {res['run']['name']}: {w['label']}; {w['material']}; "
                 f"{w['jobs']['static'].get('n_el', '?')} elements; {w['seconds']:.0f} s.")
    L += ["", "## Not confirmed", "",
          "- Felt stiffness: a range from distributor data for wool felt, not for the MISUMI FELHA4. Measure it.",
          "- HEMW B1: only H, S, W and T are from the Hennig table. The lip and insert are read from a drawing "
          "that is not to scale. The NBR hardness is not given by Hennig (70 Shore A assumed; 60 and 80 in the material list).",
          "- Friction coefficients (felt 0.3, NBR 0.8) are assumptions.",
          "- The magnet pull under the strip edge (0.005 N/mm²) is an estimate from the seal strip "
          "designer page. The edge springs use it.", "",
          "## What the model does not check", "",
          "- Wear, the felt taking a set over time, chips under the wiper, temperature.",
          "- Dynamics: speed effects, lip chatter. A lip pushed against its own direction can jam "
          "and fold over; the model then stops and says so.",
          "- The brass scraper itself (its underside is 0.2 mm above the base top; it does not touch the strip here).",
          "- Gravity. Across the 176 mm open slot the strip bends like a thin plate under its own weight: "
          "a hand estimate gives about 0.2 mm more sag with the edges held flat, up to 0.9 mm with the edges "
          "free to turn. The real strip in the middle is lower than shown.",
          "- Any set or curl the strip has from the roll.", ""]
    (RESULTS / "summary.md").write_text("\n".join(L), encoding="utf-8")


if __name__ == "__main__":
    main()
