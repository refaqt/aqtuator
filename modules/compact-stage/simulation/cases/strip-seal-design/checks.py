# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Checks of the models against things known without them.

    python checks.py            the quick checks (about 2 minutes)
    python checks.py --grid     also the grid-size check of the strip model (about 5 minutes)

paper():  the paper test of 2026-12-10. A sheet of paper over rollers at the edges only,
          no carriage and no base. Seen by hand: across the width the sheet makes a bump up
          between the two rollers 1 and goes down between the two rollers 2.
hertz():  the preload hole model without yield against the Hertz formula for a cylinder
          in a cylindrical seat.
grid():   the strip model with a finer grid.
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
    """Preload hole, elastic: highest contact pressure of the model / Hertz formula."""
    import life
    import screw_fe
    p = design.fill({})
    case = design.load_case()
    m = case["settings"]["materials"][p["material"]]
    s = life.MATERIALS[p["material"]]
    mat = {"E": float(m["E"]), "nu": float(m.get("nu", 0.3)), "Rp02": s["Rp02"], "Rm": s["Rm"]}
    r = screw_fe.solve(WORK / "check-screw-elastic", p, mat, p["pull"], plastic=False)
    p0, _ = screw_fe.hertz(p["pull"], p["t"], p["cone_r"], p["hole_d"] / 2, mat["E"], mat["nu"])
    ratio = r["pressure_peak"] / p0
    return {"screw_hertz_ratio": ratio, "ok": bool(0.9 <= ratio <= 1.1),
            "line": f"Preload hole without yield: model {r['pressure_peak']:.0f} MPa, Hertz formula {p0:.0f} MPa, "
                    f"ratio {ratio:.2f}."}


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


def run_all(slow=False, log=print):
    out = {}
    for name, fn in (("paper", paper), ("hertz", hertz)) + ((("grid", grid),) if slow else ()):
        try:
            out[name] = fn()
        except (RuntimeError, OSError) as e:      # for example: CalculiX is not installed
            out[name] = {"ok": None, "line": f"Check '{name}' did not run: {str(e)[:200]}"}
        log(out[name]["line"])
    return out


if __name__ == "__main__":
    res = run_all(slow="--grid" in sys.argv)
    sys.exit(0 if all(r["ok"] for r in res.values()) else 1)
