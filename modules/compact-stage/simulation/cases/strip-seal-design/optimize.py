# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Optimise the pull and the place of rollers 2 and 3.

Goal (as legacy/strip-seal-fit/roller_position.mjs): the lowest load per roller bearing,
while the strip keeps its room to both carriage halves, stays below the yield strength
and has an infinite fatigue life with a margin of 1.1.

The search only knows the bounds of the three inputs, given as a range around the
current design. It does not check the CAD geometry (pockets, walls): do that after.

Method: a pattern search (try a step up and down in each input, keep the best, halve the
steps when nothing improves). A limit that is not met adds a large penalty, so the
search first finds a design that meets the limits and then lowers the bearing load.
web/model.js holds the same search for the page.

When no design meets every limit, limits_summary() says which limit blocks most: the one
that misses by the largest share of its own limit at the best design. It also gives, per
limit, the closest any run of the search came to it, so a limit that no design in the range
can meet shows up as well.
"""
import math

import design

VARS = ("pull", "r2_dx", "r2_dz")
# pull: a change from the default 270 N, so 80 to 470 N. The low end was 150 N until the middle
# roller (log 2026-12-12): the preload hole carries less at a low pull.
DEFAULT_RANGE = {"pull": (-190.0, 200.0), "r2_dx": (-4.0, 6.0), "r2_dz": (-2.0, 1.0)}
STEP0 = {"pull": 40.0, "r2_dx": 2.0, "r2_dz": 0.5}
STEP_MIN = {"pull": 2.5, "r2_dx": 0.125, "r2_dz": 0.03}
ROUND = {"pull": 0, "r2_dx": 2, "r2_dz": 2}


def cost(p, m):
    """Bearing load as a share of the rating, plus penalties for limits not met."""
    viol = {
        "gap_top": max(0.0, p["gap_min"] - m["gap_top"]),
        "gap_bottom": max(0.0, p["gap_min"] - m["gap_bottom"]),
        "fatigue": max(0.0, m["fatigue_use"] * 1.1 - 1.0),
        "yield": max(0.0, m["yield_use"] - 1.0),
        "bearing": max(0.0, m["bearing_load"] / design.BEARING_C0R - 1.0),
    }
    # a strip that lies on a carriage face has no room left to lose: its contact force
    # then tells the search which way is better
    rub = (m["carriage_top_force"] + m["carriage_bottom_force"]) / 100.0
    return m["bearing_load"] / design.BEARING_C0R + 20.0 * sum(viol.values()) + rub, viol


LIMIT_LABELS = {"gap_top": "room to carriage-top", "gap_bottom": "room to carriage-bottom",
                "fatigue": "fatigue with a margin of 1.1", "yield": "stress / yield strength",
                "bearing": "load per roller bearing"}


def share(p, key, v):
    """A violation as a share of its limit: the gaps are in mm, the others are ratios to 1."""
    return v / p["gap_min"] if key.startswith("gap_") and p["gap_min"] > 0 else v


def limits_summary(p, best_viol, all_viol):
    """Per limit: how far the best design misses it, and the closest any run came to it.
    Sorted with the limit that blocks most first."""
    rows = []
    for k, label in LIMIT_LABELS.items():
        vb = best_viol.get(k, 0.0)
        vmin = min((v.get(k, 0.0) for v in all_viol), default=vb)
        rows.append({"limit": k, "label": label, "miss_at_best": vb, "share_at_best": share(p, k, vb),
                     "closest_in_search": vmin, "met_somewhere": vmin <= 1e-9,
                     "runs_failing": sum(1 for v in all_viol if v.get(k, 0.0) > 1e-9), "runs": len(all_viol)})
    rows.sort(key=lambda r: (-r["share_at_best"], -r["closest_in_search"]))
    return rows


def optimise(inputs=None, ranges=None, evaluator=None, log=None, max_eval=400, progress=None):
    """Returns {"inputs": best inputs, "strip": its results, "cost", "limits_not_met",
    "evaluations", "start": the results of the start design, "bounds"}.
    evaluator(p) -> the "strip" results; default: the full 3D model.
    progress: a progress.Progress. The search ends when its steps have been halved about
    four times, so the percent is the number of halvings done (an estimate)."""
    import progress as prog
    p0 = design.fill(inputs)
    say = log or (lambda m: None)
    pr = progress or prog.Null()
    halvings = [0, 0]                       # halvings done, runs since the last one
    n_half = max(math.log2(STEP0[k] / STEP_MIN[k]) for k in VARS) + 1
    if evaluator is None:
        evaluator = lambda q: design.evaluate({k: v for k, v in q.items() if not k.startswith("_")},
                                              parts=("strip",), progress=pr)["strip"]
    ranges = {**DEFAULT_RANGE, **(ranges or {})}
    base = design.defaults()
    plist = {q["key"]: q for q in design.load_params()["params"]}
    bounds = {}
    for k in VARS:
        lo, hi = base[k] + ranges[k][0], base[k] + ranges[k][1]
        bounds[k] = (max(lo, plist[k]["min"]), min(hi, plist[k]["max"]))
    seen = {}

    def f(x):
        key = tuple(round(x[k], 4) for k in VARS)
        if key not in seen:
            pr.check()
            pr.outer_share(min(0.97, (halvings[0] + min(0.9, halvings[1] / 8)) / n_half), 0.6 / n_half / 8)
            halvings[1] += 1
            q = dict(p0, **x)
            try:
                m = evaluator(q)
                c, v = cost(q, m)
            except RuntimeError as e:          # a design the model cannot solve
                m, c, v = None, 1e9, {"model": str(e)}
            say(f"    run {len(seen) + 1}: pull {q['pull']:.0f} N, dx {q['r2_dx']:+.2f}, dz {q['r2_dz']:+.2f}: cost {c:.3f}, "
                + (", ".join(f"{k} {val:.3f}" for k, val in v.items() if isinstance(val, float) and val > 1e-9) or "all limits met"))
            seen[key] = (c, m, v)
        return seen[key]
    x = {k: min(max(p0[k], bounds[k][0]), bounds[k][1]) for k in VARS}
    best = f(x)
    start = best
    step = dict(STEP0)
    say(f"start: cost {best[0]:.3f}")
    while len(seen) < max_eval and any(step[k] > STEP_MIN[k] for k in VARS):
        improved = False
        for k in VARS:
            for sgn in (1, -1):
                y = dict(x)
                y[k] = round(min(max(x[k] + sgn * step[k], bounds[k][0]), bounds[k][1]), 4)
                if y[k] == x[k]:
                    continue
                r = f(y)
                if r[0] < best[0] - 1e-6:
                    x, best, improved = y, r, True
                    say(f"  {len(seen)} runs: pull {x['pull']:.0f} N, rollers 2/3 dx {x['r2_dx']:+.2f} dz {x['r2_dz']:+.2f} mm, "
                        f"cost {best[0]:.3f}")
                    break
        if not improved:
            step = {k: max(step[k] / 2, STEP_MIN[k] * 0.999) for k in VARS}
            halvings[0] += 1
            halvings[1] = 0
            if all(step[k] <= STEP_MIN[k] for k in VARS):
                break
    x = {k: round(x[k], ROUND[k]) for k in VARS}
    best = f(x)
    out_p = dict(p0, **x)
    solved = [v for c, m, v in seen.values() if m is not None]
    return {"limits_summary": limits_summary(p0, best[2], solved), "inputs": {k: v for k, v in out_p.items() if not k.startswith("_")}, "strip": best[1], "cost": best[0],
            "limits_not_met": {k: v for k, v in best[2].items() if v and v > 1e-9},
            "evaluations": len(seen), "bounds": {k: list(bounds[k]) for k in VARS},
            "start": {"strip": start[1], "cost": start[0]}}
