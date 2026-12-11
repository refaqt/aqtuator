# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""The wiper against the strip, for the design inputs.

The wiper section model (wiper_fe.py, CalculiX) and the coupling (couple.py) are the ones
of the wiper study of 2026-12-09. Only the strip is new: its shape and its response to
small loads now come from strip3d.py (the tangent stiffness at the solved state), in the
form engine.response() reads.
"""
from pathlib import Path

import numpy as np
import scipy.sparse.linalg as spla

import engine
import figs
import strip_fe

HERE = Path(__file__).resolve().parent


def strip_result(case, cfg, s, r):
    """The strip near the carriage end as engine.strip() returns it."""
    S = case["settings"]
    g = cfg["geometry"]
    t = cfg["strip"]["t"]
    xs, ys = r["xs"], r["ys"]
    Y = ys + g["y_mid"]
    rows = [i for i in range(len(xs)) if S["geometry"]["out_x"][0] - 1e-9 <= xs[i] <= S["geometry"]["out_x"][1] + 1e-9]
    slot = Y <= g["slot_y"]
    x_def = xs + r["u"][:, slot].mean(axis=1)
    pcfg = {"response": dict(S["response"]), "geometry": g}
    patches = strip_fe.response_patches(pcfg, xs, Y)
    Kr = (s.Tm.T @ r["K"] @ s.Tm).tocsc()
    lu = spla.splu(Kr)
    dz = []
    for pt in patches:
        f = np.zeros(3 * s.N)
        for (i, j, val) in pt["loads"]:
            f[3 * s.nid(i, j) + 2] += val
        w = (s.Tm @ lu.solve(s.Tm.T @ f))[2::3].reshape(s.nx, s.ny)
        dz.append(w[rows] / pt["q"])
    i_of = {float(xs[i]): i for i in rows}
    zm = g["base_top_z"] - t / 2
    return {"xs": [float(x_def[i]) for i in rows], "xs0": [float(xs[i]) for i in rows], "ys": Y.tolist(),
            "names": [], "z_base": zm + t / 2 + r["w"][rows], "dz": np.array(dz),
            "rf_base": np.zeros((0, 3)), "rf_patch": np.zeros((len(patches), 0, 3)),
            "patches": [{"x": round(float(x_def[i_of[pt["x0"]]]), 4), "x0": pt["x0"], "y0": pt["y0"],
                         "y1": pt["y1"], "q": pt["q"]} for pt in patches]}


def evaluate(p, case, cfg, s, r, work=None, log=None, progress=None):
    """Push-down of the strip by the chosen wiper. Returns plain numbers and lists, the
    result of each direction of travel, and the figures of the old wiper page (SVG text)."""
    S = case["settings"]
    cad = p.get("_cad", {})
    params = {"felt_press": p["wiper_press"], "scraper_gap": cad.get("scraper_gap", 0.2), "strip_pull": p["pull"]}
    _, runs = engine.default_requests(case, params)
    run = next((x for x in runs if x["name"] == p["wiper_run"]), None)
    if run is None:
        raise KeyError(f"unknown wiper: {p['wiper_run']}")
    run = engine.copy_run(run, press=float(p["wiper_press"]))
    work = Path(work or (HERE.parent.parent / "results" / HERE.name / "work"))
    wres = engine.wiper(engine.wiper_request(run, S["model"]["wiper_h"]), work, log, progress=progress)
    sres = strip_result(case, cfg, s, r)
    out = engine.couple_run(run, wres, sres, engine.response(sres), case, params)
    jobs = {k: v for k, v in out["jobs"].items() if "push_max" in v}
    if not jobs:
        return {"error": "; ".join(v.get("error", "") for v in out["jobs"].values()), "push_max": None}
    kind, worst = max(jobs.items(), key=lambda kv: kv[1]["push_max"])
    g = cfg["geometry"]
    lim = S["limits"]["push_down_max"]
    brass = params.get("scraper_gap", 0.2)
    table = []
    for k, v in out["jobs"].items():
        row = {"kind": k, "label": engine.JOB_LABEL[k]}
        if "push_max" not in v:
            row["error"] = v.get("error") or "no result"
        else:
            row.update({q: v[q] for q in ("push_max", "push_max_y", "force_per_wiper", "friction_per_wiper",
                                           "gap_brass_min", "gap_brass_max", "touch_y", "beyond_reach", "reach")})
            row["wiper_error"] = bool(v.get("wiper_error"))
            row["roller1_n"] = v["roller_force"]["ROLL1"][2] if "ROLL1" in v["roller_force"] else None
        table.append(row)
    one = [{"run": {"name": run["name"], "press": run["press"]}, "couple": out, "ys": sres["ys"]}]
    name = f"{run['name']}"
    figures = {
        "cross": figs.cross_section(g, figs.run_entries(g, one), lim, brass_gap=brass),
        "cross_all": figs.cross_section(g, figs.run_entries(g, one, worst_only=False), lim,
                                        "Every direction of travel", brass_gap=brass),
        "section": figs.wiper(wres, run["press"], f"Wiper section of {name}: {wres['label']}"),
        "top": figs.top(g, sres["xs"], sres["ys"], worst["field"], f"Push-down from above: {name}, {engine.JOB_LABEL[kind]}"),
    }
    view = {"x": np.round(np.asarray(sres["xs"]), 3).tolist(), "y": np.round(np.asarray(sres["ys"]) - g["y_mid"], 3).tolist(),
            "push": np.round(np.asarray(worst["field"]), 5).tolist()}
    return {"wiper": wres["label"], "material": wres["material"], "press": out["press"], "mu": run["mu"],
            "jobs": table, "figures": figures, "view": view, "limit": lim,
            "push_max": worst["push_max"], "push_max_y": worst["push_max_y"], "worst_case": worst["label"],
            "force_per_wiper": worst["force_per_wiper"], "friction_per_wiper": worst["friction_per_wiper"],
            "touch_y": worst["touch_y"], "gap_brass_min": worst["gap_brass_min"], "gap_brass_max": worst["gap_brass_max"],
            "extrapolated": bool(worst["beyond_reach"]),
            "y": sres["ys"], "push_line": worst["push_line"], "z_before": worst["z_line_before"]}
