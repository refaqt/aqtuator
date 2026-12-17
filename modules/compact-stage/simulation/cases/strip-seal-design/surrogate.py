# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""The grid of full-model runs behind the simplified model of the web page.

GitHub Pages cannot run the full model. The page there interpolates between runs of the
full model on a grid of five inputs: strip thickness, pull, the move of rollers 2 and 3
along the travel and in height, and the middle roller at rollers 1 and 4 (off or on).
Everything else is the current design.

    python surrogate.py build [--jobs 3]     run the grid and the test points (cached in work/)
    python surrogate.py export               write web/surrogate_data.js and the accuracy table
    python surrogate.py bolt [--jobs 3]      the preload bolt: the sheet model on a grid of thickness
                                             and pull, and one 3D run of the default design with its
                                             view; writes web/bolt_data.js (about 15 minutes)

The test points lie between the grid points and are not used for the fit. 'export'
compares the interpolation with the full model there and writes the errors into the data
file, so the page can show how far to trust it (mistake note 2026-12-01: check a reduced
model on cases of every kind you will ask it about).
"""
import hashlib
import itertools
import json
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import design   # noqa: E402

# one folder per model version and default design, so a new model or a new default never reuses
# runs of the old one (a grid point only names its five axis values)
_DEFAULTS = {k: v for k, v in design.defaults().items() if not k.startswith("_")}
WORK = (HERE.parent.parent / "results" / HERE.name / "work"
        / f"surrogate-{design.VERSION}-{hashlib.sha1(json.dumps(_DEFAULTS, sort_keys=True).encode()).hexdigest()[:8]}")
# grid across the strip at the sleeve ends: 0.6 mm instead of the default (a third of the
# edge radius). The edge study (checks.py --edge, 2026-12-11) gives a peak stress 1.6 % lower
# with 0.6 mm at a 0.5 mm edge, and the runs take much less time.
GRID_EDGE = 0.6
# Built round the default design of 2026-12-17 (0.15 mm, 170 N, rollers 2/3 at +6 mm, rollers 1/4
# at 0.6 mm, which is not an axis). The default is a grid point.
AXES = {
    "t": [0.15, 0.20, 0.25, 0.30],
    "pull": [70.0, 110.0, 170.0, 230.0, 300.0, 430.0],    # 70: the search goes down to 80 N (2026-12-12)
    "r2_dx": [0.0, 2.0, 4.0, 6.0],                        # the search: -4 to +6 mm
    "r2_dz": [-0.5, -0.25, 0.0, 0.25, 0.5],
    "r1_middle": [0, 1],                                   # 1: a third roller in the middle at rollers 1 and 4
}
# The grid is for small changes around the current design. A wider one does not work with
# straight interpolation: 4 mm towards roller 1 and 1 mm up pinches the strip between
# roller 2 and carriage-top (thousands of newtons), and 1 mm down takes roller 2 off the strip.
# test points: between the grid points, every thickness, low and high pull
TESTS = [{"t": t, "pull": pull, "r2_dx": dx, "r2_dz": dz, "r1_middle": mid}
         for mid, t, (pull, dx, dz) in itertools.product(
             [0, 1], [0.15, 0.20, 0.25, 0.30, 0.225],
             [(140.0, 3.0, -0.125), (265.0, 1.0, 0.375), (200.0, 5.0, -0.375), (365.0, 3.0, 0.125),
              (250.0, 2.5, 0.1)])]
TESTS += [{"t": t, "pull": 90.0, "r2_dx": 5.0, "r2_dz": 0.1, "r1_middle": mid} for mid in (0, 1) for t in (0.15, 0.2)]
SCREW_AXES = {"t": AXES["t"], "pull": AXES["pull"]}
N_X, N_Y = 48, 16
SCALARS = ["gap_top", "gap_bottom", "roller1_force", "roller2_force", "roller1m_force", "bearing_load", "carriage_top_force",
           "carriage_bottom_force", "end_draw_in", "bump_roller1", "bump_roller1_max", "bump_roller2", "wiper_line_low",
           "wiper_line_edge", "stress_peak", "yield_use", "fatigue_amp", "fatigue_limit", "fatigue_use", "radius_min",
           "bolt_travel"]
WIPER = ["push_max", "force_per_wiper", "friction_per_wiper", "gap_brass_min", "gap_brass_max"]
SCREW = ["pressure_peak", "plastic_strain_peak", "permanent_um", "hole_growth_loaded_um", "hertz_pressure",
         "hertz_half_width", "bearing_stress", "collapse", "load_reached"]


def _file(pt):
    return WORK / ("p_" + "_".join(f"{k}{pt[k]:g}" for k in AXES) + ".json")


def run_line(points):
    """Points that differ only in the pull, in one process: each starts from the last one.
    bolt_travel: the draw-in at 0 N minus the draw-in at the pull of the point (design.bolt_travel).
    The strip at 0 N is the same for every pull of the line, so it is solved once."""
    out = []
    zero = None
    for pt in points:
        f = _file(pt)
        if f.exists():
            continue
        t0 = time.time()
        try:
            r = design.evaluate(dict(pt, mesh=2.0), parts=("strip", "wiper"), grid_edge=GRID_EDGE)
            g = design.strip_cfg(design.fill(dict(pt)))["geometry"]
            cfg, s, raw = design.solve_strip(design.fill(dict(pt, mesh=2.0)), grid_edge=GRID_EDGE)
            if zero is None:
                zero = design.bolt_travel(design.fill(dict(pt)), s)["draw_in_zero"]
            r["strip"]["bolt_travel"] = zero - float(s.q[0])
            _, aux = design.strip_metrics(design.fill(dict(pt)), cfg, raw)
            fld = design.field_for_page(aux, g, N_X, N_Y)
            rec = {"point": pt, "strip": r["strip"], "wiper": {k: r.get("wiper", {}).get(k) for k in WIPER},
                   "z": fld["z"], "x": fld["x"], "y": fld["y"], "seconds": round(time.time() - t0, 1)}
        except RuntimeError as e:
            rec = {"point": pt, "error": str(e)}
        WORK.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(rec), encoding="utf-8")
        out.append((pt, rec.get("seconds"), rec.get("error")))
    return out


def _bolt_file(pt):
    # "bolt_": the eccentric bolt (the files "screw_" were the countersunk screw)
    return WORK / f"bolt_t{pt['t']:g}_pull{pt['pull']:g}.json"


def run_screw(pt):
    f = _bolt_file(pt)
    if not f.exists():
        import screw_fe
        p = design.fill(pt)
        f.parent.mkdir(parents=True, exist_ok=True)
        try:
            r = screw_fe.evaluate(p, design.load_case())
            f.write_text(json.dumps({"point": pt, "screw": {k: r[k] for k in SCREW}}), encoding="utf-8")
        except RuntimeError as e:
            f.write_text(json.dumps({"point": pt, "error": str(e)}), encoding="utf-8")
    return pt


def build(jobs=3):
    lines = []
    for t, dx, dz, mid in itertools.product(AXES["t"], AXES["r2_dx"], AXES["r2_dz"], AXES["r1_middle"]):
        lines.append([{"t": t, "pull": pull, "r2_dx": dx, "r2_dz": dz, "r1_middle": mid} for pull in AXES["pull"]])
    lines += [[pt] for pt in TESTS]
    screws = [{"t": t, "pull": pull} for t in SCREW_AXES["t"] for pull in SCREW_AXES["pull"]]
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=jobs) as ex:
        done = 0
        for res in ex.map(run_line, lines):
            done += 1
            for pt, sec, err in res:
                print(f"[{time.time() - t0:6.0f} s] line {done}/{len(lines)} {pt} {sec} s {err or ''}", flush=True)
        for pt in ex.map(run_screw, screws):
            print(f"[{time.time() - t0:6.0f} s] screw {pt}", flush=True)


def _interp(table, pt):
    """Multilinear interpolation in the grid; table[index tuple] -> array or number."""
    idx, w = [], []
    for k in AXES:
        ax = AXES[k]
        v = min(max(pt[k], ax[0]), ax[-1])
        i = min(max(int(np.searchsorted(ax, v) - 1), 0), len(ax) - 2)
        f = (v - ax[i]) / (ax[i + 1] - ax[i])
        idx.append(i)
        w.append(f)
    out = 0.0
    for corner in itertools.product((0, 1), repeat=len(AXES)):
        wt = math.prod(w[d] if c else 1 - w[d] for d, c in enumerate(corner))
        if wt:
            out = out + wt * np.asarray(table[tuple(i + c for i, c in zip(idx, corner))], float)
    return out


def export():
    names = list(AXES)
    shape = [len(AXES[k]) for k in names]
    recs, missing = {}, []
    for ii in itertools.product(*[range(n) for n in shape]):
        pt = {k: AXES[k][i] for k, i in zip(names, ii)}
        f = _file(pt)
        rec = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"error": "not run"}
        if "error" in rec:
            missing.append((pt, rec["error"]))
        recs[ii] = rec
    if missing:
        raise SystemExit(f"{len(missing)} grid points have no result, first: {missing[0]}")
    keys = SCALARS + ["wiper:" + k for k in WIPER]

    def val(rec, k):
        v = rec["wiper"].get(k[6:]) if k.startswith("wiper:") else rec["strip"][k]
        return float("nan") if v is None else float(v)
    tables = {k: {ii: val(r, k) for ii, r in recs.items()} for k in keys}
    ztab = {ii: np.array(r["z"]) for ii, r in recs.items()}
    # accuracy on the test points
    acc, rows = {}, []
    for pt in TESTS:
        f = _file(pt)
        if not f.exists():
            continue
        rec = json.loads(f.read_text(encoding="utf-8"))
        if "error" in rec:
            continue
        row = {"point": pt}
        for k in keys:
            full, fast = val(rec, k), float(_interp(tables[k], pt))
            row[k] = [full, fast]
        dz = np.abs(_interp(ztab, pt) - np.array(rec["z"]))
        row["z_max_err"] = float(dz.max())
        rows.append(row)
    for k in keys:
        pairs = np.array([r[k] for r in rows if not any(map(math.isnan, r[k]))])
        if len(pairs) == 0:
            continue
        # error as a share of the spread of the value over the whole grid: a value near zero
        # (a gap of 0.01 mm) has no meaningful relative error of its own
        spread = np.nanmax(list(tables[k].values())) - np.nanmin(list(tables[k].values()))
        scale = np.maximum(np.abs(pairs[:, 0]), 0.25 * spread + 1e-12)
        err = np.abs(pairs[:, 1] - pairs[:, 0]) / scale
        acc[k] = {"mean": round(float(err.mean()), 4), "worst": round(float(err.max()), 4),
                  "abs_worst": round(float(np.abs(pairs[:, 1] - pairs[:, 0]).max()), 4)}
    acc["z_max_err_mm"] = round(max(r["z_max_err"] for r in rows), 3) if rows else None
    acc["n_tests"] = len(rows)
    first = recs[tuple(0 for _ in names)]
    flat = lambda tab, nd=4: [None if isinstance(tab[ii], float) and math.isnan(tab[ii]) else round(tab[ii], nd)
                              for ii in itertools.product(*[range(n) for n in shape])]
    data = {
        "made_by": "surrogate.py export. Do not edit.", "tool_version": design.VERSION,
        "axes": AXES, "order": names, "scalars": {k: flat(tables[k]) for k in keys},
        "x": first["x"], "y": first["y"],
        "z": [np.round(ztab[ii], 2).ravel().tolist() for ii in itertools.product(*[range(n) for n in shape])],
        "accuracy": acc,
        "defaults": {k: v for k, v in design.defaults().items() if not k.startswith("_")},
        "limits": {"bearing_c0r": design.BEARING_C0R, "fatigue_margin": 1.1},
        # what the CAD holds now, for the design file of the page
        "cad_now": {r["input"]: r["cad_now"] for r in design.cad_design(design.fill({}))["parameters"]},
    }
    out = HERE / "web" / "surrogate_data.js"
    out.write_text("// " + data["made_by"] + "\nwindow.STRIP_SURROGATE = " + json.dumps(data, separators=(",", ":")) + ";\n",
                   encoding="utf-8")
    write_params()
    res = HERE.parent.parent / "results" / HERE.name
    (res / "surrogate_accuracy.json").write_text(json.dumps({"accuracy": acc, "tests": rows}, indent=1), encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size / 1e6:.2f} MB); accuracy: {json.dumps(acc)[:600]}")


def write_params():
    (HERE / "web" / "params.js").write_text(
        "// Made by surrogate.py export from params.json. Do not edit.\nwindow.STRIP_PARAMS = "
        + json.dumps(design.load_params(), separators=(",", ":")) + ";\n", encoding="utf-8")


def _screw_tables():
    tables = {}
    for k in SCREW:
        tables[k] = []
        for t in SCREW_AXES["t"]:
            line = []
            for pull in SCREW_AXES["pull"]:
                f = _bolt_file({"t": t, "pull": pull})
                rec = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
                v = rec.get("screw", {}).get(k)
                line.append(float(v) if isinstance(v, bool) else v)
            tables[k].append(line)
    return tables


def bolt(jobs=3):
    """The preload bolt for the web page: the sheet model (2D) on the grid of thickness and
    pull, and the 3D model of the default design with its view. The web page cannot run the
    3D model; it shows this stored run and says so when the inputs differ."""
    import screw3d
    t0 = time.time()
    pts = [{"t": t, "pull": pull} for t in SCREW_AXES["t"] for pull in SCREW_AXES["pull"]]
    with ProcessPoolExecutor(max_workers=jobs) as ex:
        for pt in ex.map(run_screw, pts):
            print(f"[{time.time() - t0:6.0f} s] sheet model {pt}", flush=True)
    p = design.fill({})
    r3 = screw3d.evaluate(p, design.load_case(), log=print)
    print(f"[{time.time() - t0:6.0f} s] 3D model of the default design", flush=True)
    keys = ("t", "pull", "bolt_turn", "head_d", "head_e", "slot_gap", "material")
    data = {"made_by": "surrogate.py bolt. Do not edit.", "tool_version": design.VERSION,
            "screw_version": __import__("screw_fe").VERSION, "screw3d_version": screw3d.VERSION,
            "axes": SCREW_AXES, "tables": _screw_tables(),
            "inputs_3d": {k: p[k] for k in keys}, "screw3d": r3}
    out = HERE / "web" / "bolt_data.js"
    out.write_text("// " + data["made_by"] + "\nwindow.STRIP_BOLT = " + json.dumps(data, separators=(",", ":")) + ";\n",
                   encoding="utf-8")
    write_params()
    print(f"wrote {out} ({out.stat().st_size / 1e6:.2f} MB)")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "build":
        build(int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 3)
    elif cmd == "export":
        export()
    elif cmd == "bolt":
        bolt(int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 3)
    else:
        raise SystemExit(__doc__)
