# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""The strip seal design as one function: evaluate(inputs) -> results.

inputs: a dictionary of the design inputs in params.json (missing keys take their
default; a default of null comes from the CAD parameters of the module).
results: plain numbers and lists (JSON), see evaluate().

The page (app.py), the batch run (run.py), the optimiser (optimize.py) and the grid of
runs behind the simplified web model (surrogate.py) all call this file.
"""
import csv
import json
import math
import os
import tomllib
from pathlib import Path

import numpy as np

import life
import strip3d

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
CAD_PARAMS = ROOT / "modules/compact-stage/cad/params/default.csv"
VERSION = "1.3"
BEARINGS_PER_SLEEVE = 2      # each roller sleeve turns on two bearings (decision 2026-10-28)


def load_case():
    return tomllib.loads((HERE / "case.toml").read_text(encoding="utf-8"))


def load_params():
    return json.loads((HERE / "params.json").read_text(encoding="utf-8"))


def cad_values(names):
    """Values of CAD parameters: from doqs (DOQS_INPUTS), else from cad/params/default.csv."""
    if os.environ.get("DOQS_INPUTS"):
        inp = json.loads(Path(os.environ["DOQS_INPUTS"]).read_text(encoding="utf-8"))
        return {k: float(inp["params"][k]["value"]) for k in names if k in inp["params"]}
    out = {}
    with open(CAD_PARAMS, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row.get("alias") in names:
                try:
                    out[row["alias"]] = float(row["value"])
                except ValueError:
                    pass             # a formula: the list gives its own default
    return out


def defaults():
    """The current design: every input with its default (CAD values filled in)."""
    plist = load_params()["params"]
    cad = cad_values([p["cad"] for p in plist if p.get("cad")] + ["scraper_gap"])
    out = {}
    for p in plist:
        if p["default"] is None:
            if p["cad"] not in cad:
                raise RuntimeError(f"CAD parameter {p['cad']} not found for input {p['key']}")
            out[p["key"]] = cad[p["cad"]]
        else:
            out[p["key"]] = p["default"]
    out["_cad"] = cad
    return out


def fill(inputs):
    d = defaults()
    for k, v in (inputs or {}).items():
        if k not in d:
            raise KeyError(f"unknown design input: {k}")
        # the page sends 270 for 270.0: keep the type of the default, so the cache keys
        # (JSON text of the inputs) are the same for the same design
        if isinstance(d[k], bool) and isinstance(v, (int, float)):
            d[k] = bool(v)               # the grid of the web model sends 0 and 1 for a yes/no input
        else:
            d[k] = float(v) if isinstance(d[k], float) and isinstance(v, (int, float)) and not isinstance(v, bool) else v
    return d


def edge_h(p):
    """Grid spacing across the strip at the sleeve ends: a third of the edge radius, so
    the round edge has a few grid lines; 0.3 mm for a sharp end (checks.py --edge)."""
    re = float(p.get("roller_edge_r", 0.0))
    return min(0.3, re / 3) if re > 0 else 0.3


def strip_cfg(p, case=None, grid_edge=None):
    """The model settings of strip3d for the design inputs p."""
    case = case or load_case()
    S = case["settings"]
    g = dict(S["geometry"])
    mat = S["materials"][p["material"]]
    r = p["roller_d"] / 2
    dx2 = p["r2_dx"]
    g.update({
        "strip_y_max": g["y_mid"] + p["width"] / 2,
        "roller_r": r,
        "roller_y": [g["y_mid"] + p["roller_y"], g["y_mid"] + p["roller_y"] + p["roller_len"]],
        "roller_edge_r": float(p["roller_edge_r"]),
        "roller1_x": p["r1_x"],
        "roller1_axis_z": g["base_top_z"] + p["r1_bottom"] + r,
        "roller2_x": S["geometry"]["roller2_x"] + dx2,
        "roller2_axis_z": S["geometry"]["roller2_axis_z"] + (S["geometry"]["roller_r"] - r) + p["r2_dz"],
        "top_under_z": g["base_top_z"] + p["top_room"],
        "ceiling_z": p["ceiling_z"],
        "bottom_flat_z": p["bottom_flat_z"],
        "slope_deg": p["slope_deg"],
        # the roller pockets move with the rollers; so does the end of the carriage-top slope,
        # whose length in the CAD is the roller 2 place (case.toml, top_slope_end_x)
        "bottom_pocket_x": [x + dx2 for x in g["bottom_pocket_x"]],
        "roller_pocket_x": [x + p["r1_x"] - S["geometry"]["roller1_x"] for x in g["roller_pocket_x"]],
        # the optional middle sleeve of rollers 1 and 4: same sleeve, centred on the width
        "roller_mid": bool(p["r1_middle"]),
        "roller_mid_len": p["roller_len"],
        "roller_mid_pocket_y": [g["y_mid"] - p["roller_len"] / 2 - g["roller_mid_pocket_margin"],
                                g["y_mid"] + p["roller_len"] / 2 + g["roller_mid_pocket_margin"]],
    })
    if "top_slope_end_x" in g:
        g["top_slope_end_x"] = S["geometry"]["top_slope_end_x"] + dx2
    return {"strip": {"t": p["t"], "E": float(mat["E"]), "nu": float(mat.get("nu", 0.3)), "pull_n": p["pull"]},
            "geometry": g,
            "options": {"carriage": bool(p["carriage"]), "base": True, "gravity": bool(p["gravity"]),
                        "front": p["front"], "edge_h": grid_edge or edge_h(p)}}


# ---------------------------------------------------------------------------
# results of the strip

def _line(xd, vals, x):
    """Value at the place x along the travel, for each line across (deformed places xd)."""
    return np.array([np.interp(x, xd[:, j], vals[:, j]) for j in range(xd.shape[1])])


def strip_metrics(p, cfg, r):
    """Numbers for the page from one strip3d result."""
    g = cfg["geometry"]
    t = p["t"]
    xs, ys, w, u = r["xs"], r["ys"], r["w"], r["u"]
    zm = g["base_top_z"] - t / 2
    xd = xs[:, None] + u                         # where each node is along the travel
    ztop = zm + w + t / 2
    Y = ys + g["y_mid"]
    out = {}
    # room to the carriage halves (even when the faces are switched off in the model), only
    # where the face is there in the CAD (strip3d.face_there)
    zt, _ = strip3d.top_surface(g, xd)
    in_pocket_y = (Y > g["roller_pocket_y"][0]) & (Y < g["roller_pocket_y"][1])
    if g.get("roller_mid"):
        in_pocket_y |= (Y > g["roller_mid_pocket_y"][0]) & (Y < g["roller_mid_pocket_y"][1])
    in_top = (xd >= g["wiper_pocket_x"]) & ~((xd > g["roller_pocket_x"][0]) & (xd < g["roller_pocket_x"][1]) &
                                             in_pocket_y[None, :]) & strip3d.face_there(g, "top", xd, Y[None, :])
    gap_top = np.where(in_top, zt - ztop, np.inf)
    zb, _ = strip3d.bottom_surface(g, xd)
    in_bot = (xd >= g["carriage_bottom_x0"]) & (Y[None, :] <= g["bottom_y_max"]) & \
        ~((xd > g["bottom_pocket_x"][0]) & (xd < g["bottom_pocket_x"][1]) &
          (Y[None, :] > g["bottom_pocket_y"][0]) & (Y[None, :] < g["bottom_pocket_y"][1])) & \
        strip3d.face_there(g, "bottom", xd, Y[None, :])
    gap_bot = np.where(in_bot, (ztop - t) - zb, np.inf)
    for name, gp in (("top", gap_top), ("bottom", gap_bot)):
        i, j = np.unravel_index(int(np.argmin(gp)), gp.shape)
        out[f"gap_{name}"] = float(gp[i, j])
        out[f"gap_{name}_at"] = [float(xd[i, j]), float(Y[j])]
    f = r["forces"]
    # the model is a quarter of the strip: one sleeve of roller 1 and one of roller 2, and
    # half of the middle sleeve of roller 1 when there is one
    out["roller1_force"] = abs(f.get("ROLL1", 0.0))
    out["roller2_force"] = abs(f.get("ROLL2", 0.0))
    out["roller1m_force"] = 2 * abs(f.get("ROLL1M", 0.0))
    out["bearing_load"] = max(out["roller1_force"], out["roller2_force"], out["roller1m_force"]) / BEARINGS_PER_SLEEVE
    fv = r.get("fvec", {})
    v = fv.get("ROLL1M", [0.0, 0.0])                              # the whole middle sleeve
    out["roller1m_vec"] = [-2 * v[0], -2 * v[1]]
    # force of the strip on each body (x along the travel into the carriage, z up), per
    # sleeve for the rollers and per quarter of the strip for the carriage halves
    for name, key in (("ROLL1", "roller1_vec"), ("ROLL2", "roller2_vec"), ("CTOP", "carriage_top_vec"),
                      ("CBOT", "carriage_bottom_vec")):
        v = fv.get(name, [0.0, 0.0])
        out[key] = [-v[0], -v[1]]
    out["carriage_top_force"] = 4 * abs(f.get("CTOP", 0.0))        # whole carriage
    out["carriage_bottom_force"] = 4 * abs(f.get("CBOT", 0.0))
    out["end_draw_in"] = float(-r["end_travel"])                  # mm the strip end moved towards the carriage
    # shape across the width at the rollers and at the wiper
    jr = int(np.argmin(abs(ys - (p["roller_y"] + p["roller_len"] / 2))))
    z1 = _line(xd, ztop, g["roller1_x"])
    z2 = _line(xd, ztop, g["roller2_x"])
    out["bump_roller1"] = float(z1[0] - z1[jr])                   # + : the middle is higher than at the rollers
    # the highest point on the line of rollers 1 between the middle and the edge sleeve: with a
    # middle roller the bump moves off the middle line, so bump_roller1 alone would miss it
    out["bump_roller1_max"] = float(z1[:jr + 1].max() - z1[jr])
    out["bump_roller2"] = float(z2[0] - z2[jr])
    xw = 0.5 * (0.6 + 4.6)                                        # middle of the felt (case.toml response rows)
    zw = _line(xd, ztop, xw)
    slot = Y <= g["slot_y"]
    out["wiper_line_x"] = xw
    out["wiper_line_low"] = float(g["base_top_z"] - zw[slot].min())      # mm below the base top
    out["wiper_line_edge"] = float(g["base_top_z"] - zw[slot][-1])
    # stress: fibre stress along the travel on both faces, the pull included
    mem = r["nxx"] / t
    top, bot = mem + r["sb_x"], mem - r["sb_x"]
    memy = np.zeros_like(mem)
    vm = 0.0
    for sx, sy in ((top, memy + r["sb_y"]), (bot, memy - r["sb_y"])):
        vm = max(vm, float(np.sqrt(sx * sx - sx * sy + sy * sy).max()))
    vmf = np.maximum(*(np.sqrt(sx * sx - sx * sy + sy * sy) for sx, sy in ((top, memy + r["sb_y"]), (bot, memy - r["sb_y"]))))
    i, j = np.unravel_index(int(np.argmax(vmf)), vmf.shape)
    out["stress_peak_at"] = [float(xd[i, j]), float(Y[j])]
    # the same, split: within 1 mm of a sleeve end (across), and everywhere else
    sleeve_ends = list(g["roller_y"]) + ([g["y_mid"] + 0.5 * g["roller_mid_len"]] if g.get("roller_mid") else [])
    near_end = np.min(np.abs(Y[:, None] - np.array(sleeve_ends)[None, :]), axis=1) <= 1.0 + 1e-9
    out["stress_sleeve_end"] = float(vmf[:, near_end].max()) if near_end.any() else 0.0
    out["stress_elsewhere"] = float(vmf[:, ~near_end].max()) if (~near_end).any() else 0.0
    out["roller_edge_r"] = float(g.get("roller_edge_r", 0.0))
    mat = life.MATERIALS[p["material"]]
    out["stress_peak"] = vm
    out["yield_use"] = vm / mat["Rp02"]
    # fatigue: every line across sees the profile along the travel, there and back
    worst = None
    for j in range(len(ys)):
        for face in (top, bot):
            h = face[:, j]
            a = life.assess(np.concatenate([h, h[::-1]]), p["material"], t)
            if worst is None or a["sar"] > worst["sar"]:
                worst = dict(a, y=float(Y[j]))
    out["fatigue_amp"] = worst["sar"]
    out["fatigue_limit"] = worst["sigma_w"]
    out["fatigue_use"] = worst["sar"] / worst["sigma_w"]
    out["fatigue_life"] = None if math.isinf(worst["life"]) else worst["life"]
    out["fatigue_at_y"] = worst["y"]
    mt = mat["measured_t"]
    out["fatigue_extrapolated"] = bool(mt and not (mt[0] <= t <= mt[1]))
    out["radius_min"] = float(1 / max(1e-9, np.abs(r["kxx"]).max()))
    return out, {"xd": xd, "ztop": ztop, "Y": Y, "z1": z1, "z2": z2, "zw": zw, "top": top, "bot": bot, "vm": vmf}


def field_for_page(aux, g, n_x=90, n_y=None):
    """The strip surface on a fixed lattice, for the 3D view and for the simplified web
    model: x along the travel (from 40 mm in front of the carriage to its middle), y from
    the middle of the stage to the strip edge, z of the top face (mm), and the fibre
    stress on the top face (MPa). The other half and the other carriage end mirror it."""
    xd, ztop, Y = aux["xd"], aux["ztop"], aux["Y"]
    xl = np.concatenate([np.linspace(-40.0, 0.0, max(3, n_x // 6), endpoint=False),
                         np.linspace(0.0, g["x_mid"], n_x - max(3, n_x // 6))])
    # n_y None: the grid lines of the model across (fine at the sleeve ends)
    yl = Y - g["y_mid"] if n_y is None else np.linspace(0.0, Y[-1] - g["y_mid"], n_y)

    def lat(a):
        cols = np.array([np.interp(xl, xd[:, j], a[:, j]) for j in range(xd.shape[1])]).T
        return np.array([np.interp(yl, Y - g["y_mid"], row) for row in cols])
    rnd = lambda a, k=3: np.round(a, k).tolist()
    return {"x": rnd(xl), "y": rnd(yl), "z": rnd(lat(ztop)), "stress": rnd(lat(aux["vm"]), 0),
            "across": {"y": rnd(Y - g["y_mid"]), "roller1": rnd(aux["z1"]), "roller2": rnd(aux["z2"]),
                       "wiper": rnd(aux["zw"])}}


_LAST = {}          # the last solved strip per grid, for a warm start


def solve_strip(p, log=None, case=None, warm=True, grid_edge=None, tick=None):
    cfg = strip_cfg(p, case, grid_edge)
    s = strip3d.Strip(cfg, h=float(p["mesh"]))
    s.tick = tick
    key = (s.nx, s.ny, round(float(s.xs[0]), 3), round(float(s.ys[-1]), 3), p["carriage"], bool(p["r1_middle"]))
    start = _LAST.get(key) if warm else None
    r = s.solve(log=log, start=start)
    _LAST[key] = s.q.copy()
    return cfg, s, r


def evaluate(inputs=None, log=None, parts=("strip", "screw", "wiper"), work=None, warm=True, grid_edge=None,
             progress=None):
    """All results for one set of design inputs.

    parts: which models run. "strip": the 3D strip (always). "screw": the strip end at the
    eccentric preload bolt, as a sheet in 2D and as a solid in 3D (CalculiX, cached); a part
    that cannot be calculated gives {"error": why}. "wiper": the wiper against
    the strip (CalculiX section model, cached). progress: a progress.Progress (percent
    for the page, and the Stop button). Returns {"inputs", "strip", "field", "screw",
    "screw3d", "wiper", "checks", "model"}."""
    import progress as prog
    p = fill(inputs)
    case = load_case()
    say = log or (lambda m: None)
    pr = progress or prog.Null()
    for k in ("strip",) + (("screw", "screw3d") if "screw" in parts else ()) + \
            (("wiper",) if "wiper" in parts and p["wiper_run"] != "none" else ()):
        pr.stages.setdefault(k, {"w": prog.WEIGHT[k], "f": 0.0, "done": False, "text": ""})
    say("strip: 3D model")
    pr.start("strip", "laying the strip over the rollers")
    n_it = [0]

    def tick(lam):
        # lam: share of the rise of roller 2 that is done. None: one Newton iteration, which
        # only fills the first 3 % (the flat strip under the pull, or a warm start).
        pr.check()
        n_it[0] += 1
        pr.set(0.03 * min(1.0, n_it[0] / 10) if lam is None else 0.03 + 0.97 * lam, key="strip")
    cfg, s, r = solve_strip(p, log=None, case=case, warm=warm, grid_edge=grid_edge, tick=tick)
    pr.finish("strip")
    m, aux = strip_metrics(p, cfg, r)
    res = {"inputs": {k: v for k, v in p.items() if not k.startswith("_")},
           "strip": m, "field": field_for_page(aux, cfg["geometry"]),
           "model": {"name": "strip3d", "version": VERSION, "level": "full", "grid": [s.nx, s.ny],
                     "warm_start": bool(getattr(s, "warm", False)), "residual_n": r["residual"]}}
    def part(key, text, fn):
        # Each part on its own: when one stops (Gmsh or CalculiX missing, no convergence), the
        # others still give their results, and the page says which part is missing and why.
        # Before, one stop dropped the 3D view of the preload bolt as well.
        say(text)
        try:
            res[key] = fn()
        except RuntimeError as e:
            say(f"{key} not calculated: {e}")
            res[key] = {"error": str(e)}
        pr.finish(key)
    if "screw" in parts:
        import screw_fe
        import screw3d
        part("screw", "preload bolt: sheet model (about a minute the first time, then stored)",
             lambda: screw_fe.evaluate(p, case, work=work, log=log, progress=pr))
        part("screw3d", "preload bolt in 3D (about 10 minutes the first time, then stored)",
             lambda: screw3d.evaluate(p, case, work=work, log=log, progress=pr))
    if "wiper" in parts and p["wiper_run"] != "none":
        import wiper_link
        part("wiper", "wiper: section model and its push on the strip",
             lambda: wiper_link.evaluate(p, case, cfg, s, r, work=work, log=log, progress=pr))
    res["checks"] = verdicts(p, res)
    return res


BEARING_C0R = 98.0     # N, static load rating of the NSK F692ZZ (stoq nsk table; legacy thickness.mjs)


def verdicts(p, res):
    """Pass or fail of each design limit. A limit without a confirmed source says so."""
    m = res["strip"]
    out = [
        {"key": "gap_top", "label": "Room to carriage-top", "value": m["gap_top"], "min": p["gap_min"], "unit": "mm"},
        {"key": "gap_bottom", "label": "Room to carriage-bottom", "value": m["gap_bottom"], "min": p["gap_min"], "unit": "mm"},
        {"key": "yield", "label": "Highest stress / yield strength", "value": m["yield_use"], "max": 1.0, "unit": ""},
        {"key": "fatigue", "label": "Fatigue: Goodman amplitude / limit, with a margin of 1.1",
         "value": m["fatigue_use"] * 1.1, "max": 1.0, "unit": ""},
        {"key": "bearing", "label": "Load per roller bearing / static rating (NSK F692ZZ, 98 N)",
         "value": m["bearing_load"] / BEARING_C0R, "max": 1.0, "unit": ""},
    ]
    s3 = res.get("screw3d")
    if s3 and "permanent" in s3:
        out.append({"key": "screw3d", "label": "Preload bolt slot in 3D: largest permanent strain / 0.2 % (the measure of the proof strength)",
                    "value": s3["plastic_strain_peak"] / s3["plastic_strain_limit"], "max": 1.0, "unit": ""})
    if res.get("screw") and "permanent" in res["screw"]:
        out.append({"key": "screw", "label": "Preload bolt slot, sheet model (2D): largest permanent strain / 0.2 %",
                    "value": res["screw"]["plastic_strain_peak"] / res["screw"]["plastic_strain_limit"], "max": 1.0, "unit": ""})
    if res.get("wiper") and res["wiper"].get("push_max") is not None:
        out.append({"key": "wiper", "label": "Wiper pushes the strip down", "value": res["wiper"]["push_max"],
                    "max": 0.1, "unit": "mm"})
    for c in out:
        c["ok"] = bool(("min" not in c or c["value"] >= c["min"] - 1e-9) and ("max" not in c or c["value"] <= c["max"] + 1e-9))
    return out


def cad_design(p_new, res=None):
    """The design file for the CAD: which parameter or feature changes, from what to what."""
    base = defaults()
    plist = load_params()["params"]
    rows = []
    for q in plist:
        k = q["key"]
        if q["group"] == "model" or k in ("gap_min",):
            continue
        cur = base["_cad"].get(q["cad"], base[k]) if q.get("cad") else base[k]   # a formula in the CAD list: the default
        new = p_new[k]
        rows.append({"input": k, "label": q["label"], "unit": q["unit"], "cad_parameter": q.get("cad"),
                     "feature": q.get("feature"), "cad_now": cur, "design": new,
                     "change": (new != cur)})
    out = {"schema": "strip-seal-design-v1", "tool_version": VERSION,
           "how_to_use": "For each row with change true: set cad_parameter in modules/compact-stage/cad/params/default.csv "
                         "to 'design'. A row without cad_parameter names the CAD feature to move instead. Then run the "
                         "normal parameter sync in FreeCAD (never edit a .FCStd file directly) and ./doqs.sh pre-pr. "
                         "The optimiser does not check the CAD geometry: check the pockets and walls after the change.",
           "parameters": rows}
    if res:
        out["results"] = {"strip": res["strip"], "checks": res["checks"], "model": res["model"]}
        for k in ("screw", "screw3d", "wiper"):
            if res.get(k):
                out["results"][k] = {a: b for a, b in res[k].items() if not isinstance(b, (list, dict))}
    return out
