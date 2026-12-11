# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Checks of the models against hand formulas and against a fuller model.

1. Felt section, no friction: line force = width x stress from the felt table
   (felt hardly bulges, nu about 0).
2. A tilted elastic lip pressed at its tip: stiffness against the cantilever
   3 E' I / L^3 (plane strain E' = E / (1 - nu^2)). Checks the section model for
   lips; shear and the clamp make the model a few % softer.
3. The fast route (superposition of small loads on the laid strip) against one
   non-linear strip run with the solved wiper loads (the full run).
4. Optional (CHECK_MESH=1): the strip mesh halved, and 600 mm of strip in front
   instead of 300 mm.
"""
import math
from pathlib import Path

import numpy as np

import engine
import sections
import strip_fe
import tools
import wiper_fe


def felt_check(results):
    """FE line force against width x table stress, at the run's press-in."""
    for res in results:
        mat, sec = res["run"]["material"], res["run"]["section"]
        if mat.get("kind") != "felt" or sec.get("shape") != "rect":
            continue
        j = res["wiper"]["jobs"]["static"]
        c = min(res["run"]["press"], max(j["c"]))
        f_fe = float(np.interp(c, j["c"], j["f"]))
        strain = c / float(sec["h"])
        sig = float(np.interp(strain, mat["strain"], mat["stress_kpa"])) / 1000.0
        f_hand = float(sec["w"]) * sig
        return f_fe / f_hand, (f"Felt {res['run']['name']}: at {c:.2f} mm the section model gives "
                               f"{f_fe:.4f} N/mm, width x table stress gives {f_hand:.4f} N/mm "
                               f"(ratio {f_fe / f_hand:.3f}).")
    return None, "Felt check: no felt rectangle in the runs."


def lip_check(work_root, log=None, L=10.0, t=1.0, E=10.0, nu=0.3, tilt_deg=3.0, press=0.05, h=0.5):
    """A straight elastic lip, clamped at one end and tilted down, pressed at the tip."""
    th = math.radians(tilt_deg)
    rot = lambda u, v: (u * math.cos(th) + v * math.sin(th), -u * math.sin(th) + v * math.cos(th))
    pts = [rot(0, 0), rot(L, 0), rot(L, t), rot(0, t)]
    spec = {"shape": "polygon", "points": [list(p) for p in pts], "clamped": [[list(pts[3]), list(pts[0])]]}
    sec = sections.make(spec)
    mats = {"body": {"kind": "elastic", "E": E, "nu": nu}}
    req = {"spec": spec, "E": E, "nu": nu, "press": press, "h": h}
    d = Path(work_root) / f"check-lip-{engine.digest(req)}"
    r = wiper_fe.solve(sec, mats, "body", "static", press, 0.0, d, h=h, n_inc=10, threads=1)
    c, f, _, _ = wiper_fe.curve(r, "static")
    if r["error"] or max(c) < press - 1e-6:
        return None, f"Lip check: the section model did not reach {press} mm ({r['error']})."
    k_fe = f[-1] / c[-1]
    Ep = E / (1 - nu ** 2)
    k_hand = 3 * Ep * (t ** 3 / 12) / (L * math.cos(th)) ** 3
    return k_fe / k_hand, (f"Lip check (elastic lip {L:g} x {t:g} mm, tilted {tilt_deg:g} degrees, pressed "
                           f"{press} mm at the tip): section model {k_fe:.5f} N/mm per mm, "
                           f"3 E' I / L^3 = {k_hand:.5f} (ratio {k_fe / k_hand:.3f}).")


def full_check(case, strip_req, res, sres, resp, work_root, log=None):
    """One non-linear strip run with the wiper loads of the fast route."""
    c = res["couple"]
    ok = [(k, v) for k, v in c["jobs"].items() if "push_max" in v]
    if not ok:
        return None, ("Full check: the wiper has no result in any direction, so there is nothing to check. "
                      + " | ".join(f"{k}: {v.get('error', 'no result')}" for k, v in c["jobs"].items()))
    kind, v = max(ok, key=lambda kv: kv[1]["push_max"])
    wr = engine.couple.row_weights(resp["rows"], *v["x_contact"])
    # each row on the node row it was in the strip run (by its x before the lay)
    x0 = {p["x"]: p["x0"] for p in sres["patches"]}
    loads = [(x0[X], y0, y1, wr[r] * p) for r, X in enumerate(resp["rows"]) if wr[r] > 0
             for (y0, y1), p in zip(resp["bands"], v["band_force"]) if p > 0]
    cfg = engine.strip_cfg(case, strip_req)
    req = {"cfg": cfg, "loads": loads}
    d = Path(work_root) / f"check-full-{engine.digest(req)}"
    done = d / "line.npy"
    if not done.exists():
        desc = strip_fe.build(cfg, d, "check", "check", wiper={"loads": loads})
        engine._say(log, f"check: full non-linear strip run with the loads of {res['run']['name']} "
                         f"({kind}); it lays the strip in again (tens of minutes)")
        tools.run_ccx("check", d)
        reason = tools.ccx_failed(d, "check")
        if reason:
            return None, f"Full check: CalculiX did not finish ({reason[:200]})."
        blocks = tools.read_dat(d / "check.dat")
        base = engine._last_block(blocks, "NOUT", "displacements", desc["t_lay"])
        end = engine._last_block(blocks, "NOUT", "displacements", desc["t_lay"] + 1.0)
        xs = np.array(desc["xs"])
        line = np.zeros(len(desc["ys"]))
        for r, X in enumerate(resp["rows"]):
            if wr[r] == 0:
                continue
            i = int(np.argmin(abs(xs - x0[X])))
            line += wr[r] * np.array([end[desc["sid"][i][j]][2] - base[desc["sid"][i][j]][2]
                                      for j in range(len(desc["ys"]))])
        np.save(done, -line)
    full = np.load(done)
    fast = np.array(v["push_line"])
    ratio = float(full.max() / fast.max()) if fast.max() > 0 else None
    return ratio, (f"Full check ({res['run']['name']}, {engine.JOB_LABEL[kind]}): largest push-down "
                   f"{fast.max():.4f} mm by the fast route, {full.max():.4f} mm in one non-linear run "
                   f"with the same wiper loads (ratio {ratio:.3f}).")


def mesh_checks(case, params, strip_req, runs, results, work_root, log=None):
    """The strip again with half the element size, and with 600 mm in front."""
    out = []
    for what, change in (("mesh halved", {"mesh": "fine"}), ("600 mm in front", {"front": 600.0})):
        req = dict(strip_req, **change)
        s2 = engine.strip(case, req, work_root, log)
        r2 = engine.response(s2)
        # the sag before any wiper (lowest strip top at the wiper line of the first run)
        sag = []
        for k, res in enumerate(results):
            c2 = engine.couple_run(res["run"], res["wiper"], s2, r2, case, params)
            if k == 0:
                for c in (res["couple"], c2):
                    z = [min(v["z_line_before"]) for v in c["jobs"].values() if "z_line_before" in v]
                    sag.append(40.0 - min(z) if z else None)
            a, b = res["couple"]["push_max"], c2["push_max"]
            out.append((f"{what}, {res['run']['name']}", b / a if a else None,
                        f"Strip with {what}: {res['run']['name']} push-down {b:.4f} mm against {a:.4f} mm "
                        f"(ratio {b / a:.3f})."))
        a, b = sag if len(sag) == 2 else (None, None)
        if a and b:
            out.append((f"{what}, sag", b / a,
                        f"Strip with {what}: lowest point of the strip before the wiper (any direction of travel) "
                        f"{b:.3f} mm below the base top against {a:.3f} mm (ratio {b / a:.3f})."))
    return out


def run_all(case, params, strip_req, runs, results, sres, resp, work_root, log=None, mesh=False):
    values, lines = {}, []
    r, text = felt_check(results)
    lines.append(text)
    if r is not None:
        values["felt_check_ratio"] = round(r, 4)
    r, text = lip_check(work_root, log)
    lines.append(text)
    if r is not None:
        values["lip_check_ratio"] = round(r, 4)
    worst = max(results, key=lambda res: res["couple"]["push_max"] or 0)
    r, text = full_check(case, strip_req, worst, sres, resp, work_root, log)
    lines.append(text)
    if r is not None:
        values["full_check_ratio"] = round(r, 4)
    if mesh:
        for name, ratio, text in mesh_checks(case, params, strip_req, runs, results, work_root, log):
            lines.append(text)
            if ratio is not None:
                values["mesh_" + name.split(",")[0].replace(" ", "_") + "_ratio_" + name.split(", ")[1]] = round(ratio, 4)
    else:
        lines.append("Mesh and front-length checks: not run this time (set CHECK_MESH=1).")
    return {"values": values, "lines": lines}
