# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Checks of the models against things known without them.

    python checks.py            the quick checks (about 2 minutes)
    python checks.py --grid     also the grid-size checks of the strip model (about 10 minutes)
    python checks.py --edge     only the study of the stress at the roller sleeve ends (about 30 minutes)

paper():  the paper test of 2026-12-10. A sheet of paper over rollers at the edges only,
          no carriage and no base. Seen by hand: across the width the sheet makes a bump up
          between the two rollers 1 and goes down between the two rollers 2.
hertz():  the preload bolt sheet model without yield against the Hertz formula for a
          cylinder (the bolt head) on a flat edge (the straight side of the slot).
hold():   the strip edge held on the magnet strips stays on the base; the two figures of the
          wiper line give the same lowest point.
grid():   the strip model with a finer grid.
coarse(): the coarse grid of the rough search of the optimiser against the full grid.
edge():   the stress at the sharp ends of the roller sleeves: does it keep rising with a
          finer grid (made by the model) or not (real)? And with round ends.
multistart(): the optimiser on a made-up score with a trap near the current design: one start
          stops in the trap, the scan and the starts of the rough search find the deeper best.
server(): the page server (app.py) takes its port alone, and its ping says that it runs the
          code on disk (mistake 2026-12-15_old-local-server-answered-the-page).
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import design    # noqa: E402
import strip3d   # noqa: E402

WORK = HERE.parent.parent / "results" / HERE.name / "work"


def _bump(r, g, x):
    """Height of the strip middle above the strip on the roller line, at travel position x."""
    xs, ys, w = r["xs"], r["ys"], r["w"]
    i = int(np.argmin(abs(xs - x)))
    y_roll = 0.5 * (g["roller_y"][0] + g["roller_y"][1]) - g["y_mid"]
    j = int(np.argmin(abs(ys - y_roll)))
    return float(w[i, 0] - w[i, j])


def paper(h=2.0):
    """Paper sheet (0.1 mm, E 3500 MPa: usual for office paper, not measured), pull 5 N."""
    g = dict(design.load_case()["settings"]["geometry"])
    cfg = {"strip": {"t": 0.1, "E": 3500.0, "nu": 0.3, "pull_n": 5.0, "rho": 0.8e-3}, "geometry": g,
           "options": {"carriage": False, "base": False, "gravity": False, "front": 108.5}}
    r = strip3d.Strip(cfg, h=h).solve()
    b1, b2 = _bump(r, g, g["roller1_x"]), _bump(r, g, g["roller2_x"])
    return {"paper_bump_roller1_mm": b1, "paper_bump_roller2_mm": b2, "ok": bool(b1 > 0 and b2 < 0),
            "line": f"Paper test: the middle is {b1:+.2f} mm against the roller line at rollers 1 (seen: up) and "
                    f"{b2:+.2f} mm at rollers 2 (seen: down): {'agrees' if b1 > 0 and b2 < 0 else 'DOES NOT AGREE'}."}


def hertz():
    """Preload bolt, elastic: highest contact pressure of the model / Hertz formula."""
    import life
    import screw3d
    import screw_fe
    p = design.fill({})
    case = design.load_case()
    m = case["settings"]["materials"][p["material"]]
    s = life.MATERIALS[p["material"]]
    mat = {"E": float(m["E"]), "nu": float(m.get("nu", 0.3)), "Rp02": s["Rp02"], "Rm": s["Rm"]}
    g = screw3d.bolt_geometry(case, p)          # default bolt_turn 90: contact in the middle of the straight side
    r = screw_fe.solve(WORK / "check-screw-elastic", g, mat, p["pull"], plastic=False)
    p0, _ = screw_fe.hertz(p["pull"], p["t"], g["R"], mat["E"], mat["nu"])
    ratio = r["pressure_peak"] / p0
    return {"screw_hertz_ratio": ratio, "ok": bool(0.9 <= ratio <= 1.1),
            "line": f"Preload bolt without yield: model {r['pressure_peak']:.0f} MPa, Hertz formula {p0:.0f} MPa, "
                    f"ratio {ratio:.2f}."}


def edge(out_dir=None):
    """Is the stress peak at the roller sleeves real, or made by the model? The sleeve
    ends are sharp in the CAD. A rigid support that stops at a sharp edge gives a stress
    in a thin plate that keeps rising as the grid gets finer. So: first the sharp end on
    finer and finer grids across the strip, then round ends of 0.2, 0.5 and 1 mm."""
    runs = [(0.0, h) for h in (2.4, 1.2, 0.6, 0.3, 0.15)] + [(r, None) for r in (0.2, 0.5, 1.0)] + [(0.5, 0.6)]
    rows = []
    for re, h in runs:
        res = design.evaluate({"roller_edge_r": re}, parts=("strip",), warm=False, grid_edge=h)
        m = res["strip"]
        rows.append({"edge_r": re, "grid_at_end": h or design.edge_h({"roller_edge_r": re}), "grid": res["model"]["grid"],
                     **{k: m[k] for k in ("stress_peak", "stress_peak_at", "stress_sleeve_end", "stress_elsewhere",
                                          "fatigue_amp", "fatigue_use", "fatigue_at_y", "roller1_force", "roller2_force")}})
    sharp = [r for r in rows if r["edge_r"] == 0.0]
    rise = sharp[-1]["stress_sleeve_end"] / sharp[0]["stress_sleeve_end"]
    peak_rise = sharp[-1]["stress_peak"] / sharp[0]["stress_peak"]
    lines = ["| Sleeve edge radius (mm) | Grid across at the end (mm) | Highest stress (MPa) | Where: from the carriage end face, from the inner sleeve end (mm) | Within 1 mm of a sleeve end (MPa) | Elsewhere (MPa) | Fatigue amplitude / limit |",
             "| --- | --- | --- | --- | --- | --- | --- |"]
    y0 = design.fill({})["roller_y"] + 105.0
    for r in rows:
        lines.append(f"| {r['edge_r']:g} | {r['grid_at_end']:g} | {r['stress_peak']:.0f} | {r['stress_peak_at'][0]:.1f}, "
                     f"{r['stress_peak_at'][1] - y0:+.1f} | {r['stress_sleeve_end']:.0f} | {r['stress_elsewhere']:.0f} | "
                     f"{r['fatigue_use']:.2f} |")
    if out_dir:
        Path(out_dir).mkdir(parents=True, exist_ok=True)
        (Path(out_dir) / "edge_study.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        (Path(out_dir) / "edge_study.json").write_text(__import__("json").dumps(rows, indent=1), encoding="utf-8")
    ok = bool(peak_rise < 1.1)
    return {"edge_peak_rise": peak_rise, "edge_end_rise": rise, "ok": ok, "table": "\n".join(lines),
            "line": f"Sharp sleeve ends, grid across from {sharp[0]['grid_at_end']:g} to {sharp[-1]['grid_at_end']:g} mm: the highest "
                    f"stress changes by a factor {peak_rise:.2f}, the stress at the sleeve ends by {rise:.2f}. "
                    + ("The peak does not keep rising: it is not made by the sharp edge of the model." if ok else
                       "The peak keeps rising with a finer grid: the sharp edge of the model makes it.")}


def hold():
    """The strip edge held on the magnet strips (coarse grid, about 20 s): held, it stays on
    the base in front of the carriage; not held, it lifts. And the two figures of the page that
    show the wiper line have the same lowest point (one zero: the base top).
    On the default design until 2026-12-17 (0.25 mm, 270 N), where a free edge lifts. The default
    since then (0.15 mm, 170 N) hardly lifts its edge without the hold, so it cannot show the hold."""
    old = {"t": 0.25, "pull": 270.0, "r1_bottom": 0.0, "r2_dx": 0.0}
    a = design.evaluate(old, parts=("strip",), warm=False, grid="coarse")
    b = design.evaluate(dict(old, edge_hold=False), parts=("strip",), warm=False, grid="coarse")["strip"]
    m, ac = a["strip"], a["field"]["across"]
    g = design.load_case()["settings"]["geometry"]
    low = g["base_top_z"] - min(z for y, z in zip(ac["y"], ac["wiper"]) if y <= g["slot_y"] - g["y_mid"])
    # the page gets where the edge is held and the pull along it (the 3D view and the chart)
    fh = a["field"].get("hold") or {}
    page_ok = bool(fh.get("held") and fh.get("x") and len(fh["x"]) == len(fh.get("n_per_mm", [])))
    ok = m["edge_lift"] < 0.01 and b["edge_lift"] > 0.05 and abs(low - m["wiper_line_low"]) < 0.02 and page_ok
    return {"edge_lift_held_mm": m["edge_lift"], "edge_lift_free_mm": b["edge_lift"], "edge_hold_line_n_mm": m["edge_hold_line"],
            "wiper_low_figure_mm": low, "wiper_low_number_mm": m["wiper_line_low"], "ok": bool(ok),
            "line": f"Strip edge in front of the carriage (coarse grid, 0.25 mm at 270 N): held, it lifts {m['edge_lift']:.3f} mm and the magnets must pull "
                    f"up to {m['edge_hold_line']:.2f} N per mm in front of the carriage; not held, it lifts {b['edge_lift']:.2f} mm. Lowest point under the wiper: "
                    f"{low:.3f} mm in the figure across the width, {m['wiper_line_low']:.3f} mm as key number: "
                    f"{'agrees' if ok else 'DOES NOT AGREE'}. "
                    f"The page gets the hold data: {'yes' if page_ok else 'NO'}."}


def server():
    """A second page server on the same port must not start, and the ping of the first one
    gives the fingerprint of the code on disk and stale false (under a second)."""
    import threading
    import app
    first = app.Server(("127.0.0.1", 0), app.Handler)
    port = first.server_address[1]
    threading.Thread(target=first.serve_forever, daemon=True).start()
    try:
        try:
            app.Server(("127.0.0.1", port), app.Handler).server_close()
            second = True
        except OSError:
            second = False
        p = app.ping(port) or {}
    finally:
        first.shutdown()
        first.server_close()
    ok = not second and p.get("code") == app.CODE and p.get("stale") is False
    return {"ok": bool(ok),
            "line": f"Page server: a second server on the same port {'STARTED' if second else 'did not start'}; "
                    f"the ping {'gives' if p.get('code') == app.CODE else 'DOES NOT GIVE'} the code on disk "
                    f"(stale: {p.get('stale')})."}


COARSE_KEYS = ("gap_bottom", "fatigue_use", "yield_use", "bearing_load", "roller1_force", "roller2_force")


def coarse():
    """The coarse grid of the rough search against the full grid, at the default design."""
    a = design.evaluate({}, parts=("strip",), warm=False)["strip"]
    b = design.evaluate({}, parts=("strip",), warm=False, grid="coarse")["strip"]
    ch = {k: abs(b[k] - a[k]) / max(abs(a[k]), 1e-9) for k in COARSE_KEYS}
    worst = max(ch, key=ch.get)
    return {"coarse_change": ch[worst], "ok": bool(ch[worst] <= 0.15),
            "line": f"Coarse grid of the rough search against the full grid: the main results differ by at most "
                    f"{100 * ch[worst]:.1f} % ({worst})."}


def multistart():
    """The search on a made-up score with a trap: a shallow best near the current design and a
    deeper best far from it (in the corner of high pull, rollers 2/3 back and down, rollers 1/4
    up). One pattern search from the current design must stop in the trap, or the test proves
    nothing; the rough search with its scan and starts must find the deeper best."""
    import optimize
    b = optimize.search_bounds()
    u = lambda q: np.array([(q[k] - b[k][0]) / (b[k][1] - b[k][0]) for k in optimize.VARS])
    x0 = {k: min(max(design.defaults()[k], b[k][0]), b[k][1]) for k in optimize.VARS}
    trap, deep = u(x0), np.array([0.8, 0.75, 0.2, 0.8])

    def score(q):
        z = u(q)
        load = 1.0 - 0.3 * np.exp(-np.sum((z - trap) ** 2) / 0.15 ** 2) - 0.6 * np.exp(-np.sum((z - deep) ** 2) / 0.15 ** 2)
        return {"gap_top": 5.0, "gap_bottom": 5.0, "fatigue_use": 0.5, "yield_use": 0.5, "edge_hold": True,
                "magnet_use": 0.5, "edge_lift": 0.0, "edge_gap_inside": 1.0, "carriage_top_force": 0.0,
                "carriage_bottom_force": 0.0, "roller1_force": 0.0, "roller1m_force": 0.0, "roller2_force": 0.0,
                "bearing_load": float(load) * design.BEARING_C0R}

    one = optimize.optimise(evaluator=score, rough=False)
    multi = optimize.optimise(evaluator=score, rough=True)
    off = lambda r: float(np.max(abs(u(r["inputs"]) - deep)))
    ok = off(one) > 0.3 and off(multi) < 0.05
    return {"ok": bool(ok),
            "line": f"Search with a trap: one start {'stops in the trap' if off(one) > 0.3 else 'DOES NOT STOP IN THE TRAP'} "
                    f"(cost {one['cost']:.2f}); the scan and {optimize.N_STARTS} starts "
                    f"{'find' if off(multi) < 0.05 else 'DO NOT FIND'} the deeper best (cost {multi['cost']:.2f}, "
                    f"{multi['evaluations']} runs)."}


GRID_KEYS = ("roller1_force", "roller2_force", "stress_peak", "fatigue_amp", "wiper_line_low", "end_draw_in")


def grid(h_fine=1.5):
    """Largest change of the main strip results when the grid goes from the default to h_fine."""
    a = design.evaluate({}, parts=("strip",), warm=False)["strip"]
    b = design.evaluate({"mesh": h_fine}, parts=("strip",), warm=False)["strip"]
    ch = {k: abs(b[k] - a[k]) / max(abs(b[k]), 1e-9) for k in GRID_KEYS}
    worst = max(ch, key=ch.get)
    return {"grid_change": ch[worst], "ok": bool(ch[worst] <= 0.05),
            "line": f"Finer grid ({h_fine} mm instead of {design.fill({})['mesh']} mm): the main results change by "
                    f"at most {100 * ch[worst]:.1f} % ({worst})."}


def run_all(slow=False, log=print, edge_study=False):
    out = {}
    for name, fn in (("server", server), ("multistart", multistart), ("paper", paper), ("hold", hold), ("hertz", hertz)) + ((("grid", grid), ("coarse", coarse)) if slow else ()) + \
            ((("edge", lambda: edge(WORK.parent)),) if edge_study else ()):
        try:
            out[name] = fn()
        except (RuntimeError, OSError) as e:      # for example: CalculiX is not installed
            out[name] = {"ok": None, "line": f"Check '{name}' did not run: {str(e)[:200]}"}
        log(out[name]["line"])
    return out


if __name__ == "__main__":
    if "--edge" in sys.argv:
        r = edge(WORK.parent)
        print(r["table"])
        print(r["line"])
        sys.exit(0)
    res = run_all(slow="--grid" in sys.argv)
    sys.exit(0 if all(r["ok"] for r in res.values()) else 1)
