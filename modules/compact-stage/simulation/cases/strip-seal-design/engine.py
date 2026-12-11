# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""The three stages of the case, shared by run.py (batch) and app.py (local page).

1. wiper(): the wiper section in CalculiX: line force against press-in, standing
   and while the strip slides each way. About 2 to 8 minutes; cached.
2. strip(): the strip laid into the carriage, and its response to small line
   loads under the wiper (CalculiX). The slow stage; cached per strip.
3. couple(): the wiper against the strip, in Python (milliseconds).

A stage is cached in work/<stage>-<hash of its inputs and the solver versions>/result.json,
so the same inputs never run twice with the same Gmsh and CalculiX. Delete work/ to run everything again.
"""
import concurrent.futures as cf
import copy
import hashlib
import json
import math
import time
import tomllib
from pathlib import Path

import numpy as np

import couple
import materials
import sections
import strip_fe
import tools
import wiper_fe

HERE = Path(__file__).resolve().parent
VERSION = 3          # raise when a model changes, so old cache entries are not used


def load_case():
    return tomllib.loads((HERE / "case.toml").read_text(encoding="utf-8"))


def solvers():
    """The Gmsh and CalculiX versions in use, for example "Gmsh 4.15.2, CalculiX 2.23".
    Part of the cache key: another solver version gives (slightly) other results."""
    try:
        return f"{tools.tool_version('gmsh', 'GMSH')}, {tools.tool_version('ccx', 'CCX')}"
    except RuntimeError:         # a tool is missing: the run itself will say so
        return "tools not found"


def digest(obj):
    text = json.dumps(obj, sort_keys=True, default=float)
    return hashlib.sha1(f"{VERSION}:{solvers()}:{text}".encode()).hexdigest()[:12]


def _cached(work_root, stage, req):
    d = Path(work_root) / f"{stage}-{digest(req)}"
    f = d / "result.json"
    return d, (json.loads(f.read_text(encoding="utf-8")) if f.exists() else None)


def _save(d, result):
    d.mkdir(parents=True, exist_ok=True)
    (d / "result.json").write_text(json.dumps(result), encoding="utf-8")


def _say(log, text):
    if log:
        log(text)


# ---------------------------------------------------------------------------
# requests from case.toml (the page sends the same dictionaries, changed)

def default_requests(case, params):
    """The strip request and one wiper request per run of the batch."""
    S = case["settings"]
    mats = S["materials"]
    st = S["strip"]
    strip_req = {
        "material": st["material"],
        "E": float(mats[st["material"]]["E"]),
        "nu": float(mats[st["material"]].get("nu", 0.3)),
        "t": float(st["t"]),
        "pull_n": float(st.get("pull_n", params.get("strip_pull", 270.0))),
        "front": float(S["model"]["front"]),
        "mesh": "normal",
    }
    runs = []
    for r in S["runs"]:
        sec = dict(S["sections"][r["section"]])
        press = r["press"]
        if isinstance(press, str):
            press = params[press]
        runs.append({
            "name": r["name"],
            "section": sec,
            "material_key": r["material"],
            "material": dict(mats[r["material"]]),
            "insert": dict(mats["steel"]),
            "mu": float(r["mu"]),
            "press": float(press),
        })
    return strip_req, runs


# ---------------------------------------------------------------------------
# stage 1: the wiper section

WIPER_JOBS = ("static", "slide+", "slide-")
JOB_LABEL = {
    "static": "standing (no sliding, no friction)",
    "slide+": "strip sliding along +u of the section",
    "slide-": "strip sliding along -u of the section",
}


def _press_max(press):
    """The press-in range of the wiper jobs: at least 1 mm (so runs that differ only in
    press-in share one result), else the press of the run up to the next 0.25 mm."""
    return max(1.0, math.ceil(float(press) / 0.25 - 1e-9) * 0.25)


def wiper_request(run, h):
    sec = {k: v for k, v in run["section"].items() if k not in ("x0", "dir", "label")}
    return {"section": sec, "material": run["material"], "insert": run["insert"],
            "mu": run["mu"], "press_max": _press_max(run["press"]), "h": float(h)}


def _edges(desc, U=None):
    """Outline of the section (each element edge on the boundary), as [u1, v1, u2, v2],
    moved by the displacements U when given."""
    out = []
    nodes = desc["nodes"]
    for (_, _, (a, b)) in wiper_fe._boundary_faces(desc["elems"]).values():
        pa, pb = nodes[a], nodes[b]
        if U is not None:
            pa = (pa[0] + U[a][0], pa[1] + U[a][1])
            pb = (pb[0] + U[b][0], pb[1] + U[b][1])
        out.append([round(pa[0], 4), round(pa[1], 4), round(pb[0], 4), round(pb[1], 4)])
    return out


def wiper(req, work_root, log=None, progress=None):
    """Line force against press-in for the three jobs. Cached.
    progress: a progress.Progress; its stage "wiper" follows the three jobs."""
    d, hit = _cached(work_root, "wiper", req)
    if hit and any(len(j["c"]) >= 2 for j in hit["jobs"].values()):
        _say(log, "wiper section: from the cache")
        if progress:
            progress.cached("wiper")
        return hit
    share = {k: 0.0 for k in WIPER_JOBS}
    # total time of CalculiX at the end of each job: one step pressing, or the staircase
    # of wiper_fe.build (8 levels, a press step and a slide step each)
    t_end = {k: (1.0 if k == "static" else 16.0) for k in WIPER_JOBS}
    if progress:
        progress.start("wiper", "three CalculiX jobs")

    def moved(kind, t):
        share[kind] = max(share[kind], min(1.0, t / t_end[kind]))
        if progress:
            progress.set(sum(share.values()) / len(share), key="wiper")
    sec = sections.make(req["section"])
    mats = {"body": req["material"], "steel": req["insert"]}
    t0 = time.time()
    _say(log, f"wiper section: 3 CalculiX jobs (standing, sliding +u, sliding -u), press-in to {req['press_max']} mm")

    def one(kind):
        mu = 0.0 if kind == "static" else req["mu"]
        work = d / kind
        n_last = [0]

        def on_line(line):
            # CalculiX prints "increment n attempt m" lines; show the step now and then
            if "STEP" in line and line.strip().startswith("STEP"):
                n_last[0] += 1
                if n_last[0] % 4 == 1:
                    _say(log, f"  {kind}: {line.strip().lower()}")
        try:
            r = wiper_fe.solve(sec, mats, "body", kind, req["press_max"], mu, work,
                               on_line=on_line, h=req["h"], threads=1, on_time=lambda t: moved(kind, t))
        except RuntimeError as e:
            return kind, {"error": str(e), "c": [0.0], "f": [0.0], "ff": [0.0], "contact": []}
        c, f, ff, pts = wiper_fe.curve(r, kind)
        res = {"c": c, "f": f, "ff": ff,
               "contact": [[p["press"]] + (p["contact_u"] or [None, None]) for p in pts],
               "error": r["error"],
               "reach": max(c)}
        if pts:
            last = pts[-1]
            res["deformed"] = {"c": last["press"], "slide": last["slide"],
                               "edges": _edges(r["desc"], last["U"])}
        res["outline"] = _edges(r["desc"])
        res["n_el"] = len(r["desc"]["elems"])
        return kind, res

    with cf.ThreadPoolExecutor(max_workers=3) as ex:
        jobs = dict(ex.map(one, WIPER_JOBS))
    outline = next((j["outline"] for j in jobs.values() if "outline" in j), [])
    for j in jobs.values():
        j.pop("outline", None)
    result = {"request": req, "jobs": jobs, "outline": outline,
              "label": sec["label"], "material": materials.describe(req["material"]),
              "seconds": round(time.time() - t0, 1)}
    for kind, j in jobs.items():
        if j.get("error"):
            _say(log, f"  {kind}: stopped at press-in {j.get('reach', 0):.3f} mm ({j['error'][:120]})")
    if not any(len(j["c"]) >= 2 for j in jobs.values()):
        # nothing to use: say why, and keep it out of the cache so the next run tries again
        raise RuntimeError(f"The wiper section '{sec['label']}' failed in all three CalculiX jobs. "
                           + " | ".join(f"{k}: {j.get('error') or 'no result'}" for k, j in jobs.items()))
    _save(d, result)
    _say(log, f"wiper section: done in {result['seconds']:.0f} s")
    return result


# ---------------------------------------------------------------------------
# stage 2: the strip

def strip_cfg(case, req):
    S = case["settings"]
    m = {k: v for k, v in S["model"].items() if k != "wiper_h"}   # only what the strip uses
    m["front"] = float(req["front"])
    if req.get("mesh") == "fine":
        m["h_fine"] = m["h_fine"] / 2
        m["h_y"] = m["h_y"] / 2
        m["h_far"] = m["h_far"] / 2
    return {"strip": {"t": req["t"], "E": req["E"], "nu": req["nu"], "pull_n": req["pull_n"]},
            "geometry": dict(S["geometry"]), "model": m, "response": dict(S["response"])}


def strip(case, req, work_root, log=None, threads=None):
    """The strip laid in, and its response to small line loads under the wiper. One
    CalculiX job (steps 1 to T_LAY lay the strip in, then one step per load patch). Cached."""
    cfg = strip_cfg(case, req)
    d, hit = _cached(work_root, "strip", cfg)
    if hit:
        _say(log, "strip: from the cache")
        return _strip_arrays(d, hit)
    t0 = time.time()
    desc = strip_fe.build(cfg, d, "resp", "response")
    n_p = len(desc["patches"])
    n_lay = int(strip_fe.T_LAY)
    _say(log, f"strip: CalculiX, {desc['n_strip_els']} shell elements. Step 1: pull. Step 2: lay the strip "
              f"into the carriage. Step 3: let go of the edge. This is the slow part "
              f"(tens of minutes; then cached).")
    _say(log, f"strip: {n_p} load patches under the wiper")
    state = {"step": 0, "shown": 0.0}

    def on_line(line):
        s = line.strip()
        if s.startswith("STEP") and s.split()[-1].isdigit():
            k = int(s.split()[-1])
            if k != state["step"]:
                state["step"] = k
                if k > n_lay:
                    _say(log, f"  strip step {k}: load patch {k - n_lay} of {n_p} ({time.time() - t0:.0f} s)")
                else:
                    _say(log, f"  strip step {k} ({time.time() - t0:.0f} s)")
        elif s.startswith("actual total time=") and 2 <= state["step"] <= n_lay:
            try:
                tt = float(s.split("=")[1])
            except ValueError:
                return
            # step 2 (lay in) is most of the time, letting go of the edge the rest
            f = 0.9 * (tt - 1.0) if tt <= 2.0 else 0.9 + 0.1 * (tt - 2.0)
            if f >= state["shown"] + 0.05:
                state["shown"] = f
                _say(log, f"  strip lay progress {min(f, 1.0):.2f} ({time.time() - t0:.0f} s)")
    tools.run_ccx("resp", d, threads=threads, on_line=on_line)
    reason = tools.ccx_failed(d, "resp")
    if reason:
        raise RuntimeError("CalculiX did not finish the strip: " + reason)
    res = _read_strip(desc, d / "resp.dat")
    res["cfg"] = cfg
    res["seconds"] = round(time.time() - t0, 1)
    np.savez_compressed(d / "fields.npz", **{k: np.asarray(res.pop(k)) for k in
                                             ("z_base", "dz", "rf_base", "rf_patch", "grid")})
    _save(d, res)
    _say(log, f"strip: done in {res['seconds']:.0f} s")
    return _strip_arrays(d, json.loads((d / "result.json").read_text(encoding="utf-8")))


def _strip_arrays(d, res):
    z = np.load(d / "fields.npz")
    res = dict(res)
    for k in z.files:
        res[k] = z[k]
    return res


def _last_block(blocks, set_name, kind, time_end):
    """The block of a set at the end of a step (total time = step number)."""
    cand = [b for b in blocks if b["set"] == set_name and b["kind"] == kind and abs(b["time"] - time_end) < 1e-6]
    if not cand:
        raise RuntimeError(f"no {kind} for {set_name} at time {time_end} in the strip results")
    return cand[-1]["rows"]


def _deformed_x(desc, base):
    """x after the lay of each node row in the output region: the mean over the open slot."""
    xs, ys, sid = desc["xs"], desc["ys"], desc["sid"]
    js = [j for j in range(len(ys)) if ys[j] <= desc["slot_y"]]
    out = {}
    for i in range(len(xs)):
        if sid[i][js[0]] in base:
            out[i] = xs[i] + float(np.mean([base[sid[i][j]][0] for j in js]))
    return out


def _read_strip(desc, dat):
    blocks = tools.read_dat(dat)
    xs, ys, sid = np.array(desc["xs"]), np.array(desc["ys"]), desc["sid"]
    t, z_mid, t_lay = desc["t"], desc["z_mid"], desc["t_lay"]
    out = set(desc["out_nodes"])
    i_out = sorted({i for i in range(len(xs)) for j in range(len(ys)) if sid[i][j] in out})
    grid = np.array([[sid[i][j] for j in range(len(ys))] for i in i_out])
    base = _last_block(blocks, "NOUT", "displacements", t_lay)
    z_base = np.array([[z_mid + t / 2 + base[n][2] for n in row] for row in grid])
    refs = desc["refs"]
    names = list(refs)
    rfb = _last_block(blocks, "NREF", "forces", t_lay)
    rf_base = np.array([rfb[refs[k]] for k in names])
    dz, rf_patch = [], []
    for k, p in enumerate(desc["patches"]):
        u = _last_block(blocks, "NOUT", "displacements", t_lay + 1.0 + k)
        dz.append(np.array([[u[n][2] - base[n][2] for n in row] for row in grid]) / p["q"])
        rf = _last_block(blocks, "NREF", "forces", t_lay + 1.0 + k)
        rf_patch.append((np.array([rf[refs[n]] for n in names]) - rf_base) / p["q"])
    # where each row is after the lay: the wiper and the brass are at fixed x, the strip moved
    x_def = _deformed_x(desc, base)
    i_of = {float(xs[i]): i for i in i_out}
    patches = [{"x": round(x_def[i_of[p["x0"]]], 4), "x0": p["x0"], "y0": p["y0"], "y1": p["y1"], "q": p["q"]}
               for p in desc["patches"]]
    return {"xs": [x_def[i] for i in i_out], "xs0": xs[i_out].tolist(), "ys": ys.tolist(), "names": names,
            "patches": patches, "grid": grid, "z_base": z_base, "dz": np.array(dz),
            "rf_base": rf_base, "rf_patch": np.array(rf_patch)}


def response(sres):
    """The strip response in the form couple.solve() needs: rows, bands, z0, G."""
    xs, ys = np.array(sres["xs"]), np.array(sres["ys"])
    P = sres["patches"]
    rows = sorted({p["x"] for p in P})
    bands = sorted({(p["y0"], p["y1"]) for p in P})
    w = _band_weights(ys, bands)                      # (n_bands, n_y)
    # the output row of each load row (the same node row, by its x before the lay)
    x0_of = {p["x"]: p["x0"] for p in P}
    xs0 = list(sres["xs0"])
    ir = [xs0.index(x0_of[X]) for X in rows]
    z0 = np.array([[w[b] @ sres["z_base"][i] for b in range(len(bands))] for i in ir])
    G = np.zeros((len(rows), len(bands), len(rows), len(bands)))
    F = np.zeros((len(rows), len(bands)) + sres["dz"].shape[1:])
    RF = np.zeros((len(rows), len(bands)) + sres["rf_patch"].shape[1:])
    for k, p in enumerate(P):
        r, b = rows.index(p["x"]), bands.index((p["y0"], p["y1"]))
        F[r, b] = sres["dz"][k]
        RF[r, b] = sres["rf_patch"][k]
        for s, i in enumerate(ir):
            G[r, b, s] = w @ sres["dz"][k][i]
    return {"rows": rows, "bands": bands, "z0": z0, "G": G, "fields": F, "rf": RF, "ir": ir, "w": w}


def _band_weights(ys, bands):
    """Average over a band: the share of each node by the part of its cell inside the band."""
    w = np.zeros((len(bands), len(ys)))
    for b, (y0, y1) in enumerate(bands):
        for j in range(len(ys)):
            lo, hi = strip_fe._cell(ys, j)
            w[b, j] = max(0.0, min(hi, y1) - max(lo, y0))
        w[b] /= w[b].sum()
    return w


# ---------------------------------------------------------------------------
# stage 3: the wiper against the strip

def couple_run(run, wres, sres, resp, case, params):
    """Push-down across the width for each job of the wiper. Returns plain lists."""
    S = case["settings"]
    g = S["geometry"]
    sec = run["section"]
    x0, sgn = float(sec.get("x0", 0.0)), float(sec.get("dir", 1))
    press = float(run["press"])
    xs, ys = np.array(sres["xs"]), np.array(sres["ys"])
    bands = resp["bands"]
    width = np.array([b1 - b0 for b0, b1 in bands])
    out = {"press": press, "x0": x0, "dir": sgn, "jobs": {}}
    for kind, j in wres["jobs"].items():
        c, f, ff = j["c"], j["f"], j["ff"]
        if len(c) < 2:
            out["jobs"][kind] = {"error": j.get("error") or "no result"}
            continue
        # where the wiper touches: the contact at the largest press-in of the job
        cont = [row for row in j["contact"] if row[1] is not None]
        u0, u1 = (cont[-1][1], cont[-1][2]) if cont else (0.0, 0.0)
        xa, xb = sorted((x0 + sgn * u0, x0 + sgn * u1))
        try:
            sol = couple.solve(resp, c, f, press, (xa, xb))
        except RuntimeError as e:
            out["jobs"][kind] = {"error": str(e)}
            continue
        p = sol["p"]
        wr = sol["row_weights"]
        # push-down at the wiper line, every node across (not only the band means)
        field = couple.field(resp["fields"], wr, p)            # (n_x, n_y), mm per the solved loads
        line = np.einsum("r,rj->j", wr, field[resp["ir"]])
        z_line0 = np.einsum("r,rj->j", wr, sres["z_base"][resp["ir"]])
        # brass underside (scraper_gap above the base top) to the strip top, after the lay
        # and the wiper; across the open slot only (the brass ends there)
        i_brass = int(np.argmin(abs(xs - 0.5 * sum(g["brass_x"]))))
        slot = ys <= g["slot_y"]
        gap = (g["base_top_z"] + params.get("scraper_gap", 0.2)) - (sres["z_base"][i_brass] + field[i_brass])
        touch = [b for b, pb in zip(bands, p) if pb > 1e-9]
        reach = j.get("reach", max(c))
        beyond = bool(np.any(sol["press_local"] > reach + 1e-6))
        rf = sres["rf_base"] + np.einsum("r,rbnk,b->nk", wr, resp["rf"], p)
        fric = couple.interp_curve(sol["press_local"], c, ff)
        out["jobs"][kind] = {
            "label": JOB_LABEL[kind],
            "x_contact": [xa, xb],
            "band_force": p.tolist(), "band_press": sol["press_local"].tolist(),
            "push_line": (-line).tolist(),                     # positive = down, mm
            "z_line_before": z_line0.tolist(),
            "push_max": float(max(0.0, -line.min())),
            "push_max_y": float(ys[int(np.argmin(line))]),
            "gap_brass_min": float(gap[slot].min()),
            "gap_brass_max": float(gap[slot].max()),
            "gap_brass_max_y": float(ys[slot][int(np.argmax(gap[slot]))]),
            "touch_y": [touch[0][0], touch[-1][1]] if touch else None,
            "force_per_wiper": float(2 * np.sum(p * width)),   # both halves of the width
            "friction_per_wiper": float(2 * np.sum(np.abs(fric) * width)),
            "roller_force": {n: (-rf[k]).tolist() for k, n in enumerate(sres["names"])},
            "field": (-field).tolist(),
            "beyond_reach": beyond,
            "reach": reach,
            "wiper_error": j.get("error"),
        }
    ok = [v for v in out["jobs"].values() if "push_max" in v]
    out["push_max"] = max(v["push_max"] for v in ok) if ok else None
    return out


def full_width_y(ys, g):
    """Half-model y and its mirror: the whole width of the stage (for the plots)."""
    ys = list(ys)
    return [2 * g["y_mid"] - y for y in reversed(ys)] + ys[1:]


def mirror(vals):
    vals = list(vals)
    return list(reversed(vals)) + vals[1:]


def copy_run(run, **changes):
    r = copy.deepcopy(run)
    r.update(changes)
    return r
