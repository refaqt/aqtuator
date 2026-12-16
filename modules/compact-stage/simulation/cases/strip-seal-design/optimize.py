# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Optimise the pull, the place of rollers 2 and 3, and the height of rollers 1 and 4.

Goal (as legacy/strip-seal-fit/roller_position.mjs): the lowest load per roller bearing,
while the strip keeps its room to both carriage halves, stays below the yield strength
and has an infinite fatigue life with a margin of 1.1. Since 2026-12-15 also: in front of
the carriage the magnet strips hold the strip edge with no more pull than they give, and under
the carriage the strip edge does not touch the base (design.magnet_checks).

The search only knows the bounds of the four inputs, given as a range around the
current design. The height of rollers 1 and 4 (r1_bottom) goes from 0 to 1 mm above the
base top (Niels Bosmans, 2026-12-15 and 2026-12-16). It does not check the CAD geometry
(pockets, walls): do that after.

Method: a pattern search (try a step up and down in each input, keep the best, halve the
steps when nothing improves). A limit that is not met adds a large penalty, so the
search first finds a design that meets the limits and then lowers the bearing load.
web/model.js holds the same search for the page.

Two stages since 2026-12-15, because one run of the full model takes minutes:
1. Rough search: the same 3D model on a coarse grid (design.COARSE, seconds per run), over the
   whole range.
2. Refine: the full model at the start design and at the best design of the rough search, then
   the pattern search from the better one, with start steps a quarter of the usual ones.
The coarse grid is a first estimate only: every number in the result is from the full model.
optimise() keeps a history of all runs, which the page draws while the search runs.

When no design meets every limit, limits_summary() says which limit blocks most: the one
that misses by the largest share of its own limit at the best design. It also gives, per
limit, the closest any run of the search came to it, so a limit that no design in the range
can meet shows up as well.
"""
import math
import time

import design

VARS = ("pull", "r2_dx", "r2_dz", "r1_bottom")
# pull: a change from the default 270 N, so 80 to 470 N. The low end was 150 N until the middle
# roller (log 2026-12-12): the preload hole carries less at a low pull.
# r1_bottom: from the default 0, so 0 to 1 mm (Niels Bosmans: 0.5 mm on 2026-12-15, 1 mm on
# 2026-12-16). Carriage-top in front of rollers 1 moves up with it (design.top_room).
DEFAULT_RANGE = {"pull": (-190.0, 200.0), "r2_dx": (-4.0, 6.0), "r2_dz": (-2.0, 1.0), "r1_bottom": (0.0, 1.0)}
STEP0 = {"pull": 40.0, "r2_dx": 2.0, "r2_dz": 0.5, "r1_bottom": 0.25}
STEP_MIN = {"pull": 2.5, "r2_dx": 0.125, "r2_dz": 0.03, "r1_bottom": 0.02}
ROUND = {"pull": 0, "r2_dx": 2, "r2_dz": 2, "r1_bottom": 2}
EDGE_CONTACT = 0.01    # mm: scale of the penalty for an edge that touches the base under the carriage


def cost(p, m):
    """Bearing load as a share of the rating, plus penalties for limits not met."""
    viol = {
        "gap_top": max(0.0, p["gap_min"] - m["gap_top"]),
        "gap_bottom": max(0.0, p["gap_min"] - m["gap_bottom"]),
        "fatigue": max(0.0, m["fatigue_use"] * 1.1 - 1.0),
        "yield": max(0.0, m["yield_use"] - 1.0),
        "bearing": max(0.0, m["bearing_load"] / design.BEARING_C0R - 1.0),
        # in front of the carriage: the pull the magnets must give over what they give (edge
        # held), on a log scale, or the lift of the edge (not held). Linear, a miss of 5 times
        # weighed as much as 5 mm of room, and the search laid the strip on carriage-bottom to
        # lower it (rollers 2 without load, log 2026-12-15_strip-seal-magnet-limits)
        "magnet": math.log(max(1.0, m["magnet_use"])) if m.get("edge_hold") else
        max(0.0, m["edge_lift"] - design.EDGE_LIFT_MAX) / design.EDGE_LIFT_MAX,
        # under the carriage: the strip edge must not touch the base
        "edge_inside": max(0.0, -m["edge_gap_inside"]) / EDGE_CONTACT,
    }
    # a strip that lies on a carriage face has no room left to lose: its contact force
    # then tells the search which way is better
    rub = (m["carriage_top_force"] + m["carriage_bottom_force"]) / 100.0
    return m["bearing_load"] / design.BEARING_C0R + 20.0 * sum(viol.values()) + rub, viol


LIMIT_LABELS = {"gap_top": "room to carriage-top", "gap_bottom": "room to carriage-bottom",
                "fatigue": "fatigue with a margin of 1.1", "yield": "stress / yield strength",
                "bearing": "load per roller bearing",
                "magnet": "magnet pull in front of the carriage (miss: ln of needed / given)", "edge_inside": "strip edge clear of the base under the carriage (miss: contact depth / 0.01 mm)"}


def share(p, key, v):
    """A violation as a share of its limit: the gaps are in mm, the others are ratios to 1."""
    return v / p["gap_min"] if key.startswith("gap_") and p["gap_min"] > 0 else v   # magnet, edge_inside: already shares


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


def _run_record(n, stage, q, c, m, v, seconds):
    """One run for the history: the inputs, the cost, each limit and the forces."""
    rec = {"n": n, "stage": stage, "x": {k: q[k] for k in VARS}, "cost": c, "seconds": round(seconds, 1),
           "not_met": {k: val for k, val in v.items() if isinstance(val, float) and val > 1e-9}}
    if m is None:
        rec["error"] = v.get("model", "no solution")
        return rec
    rec["limits"] = {"gap_top": m["gap_top"], "gap_bottom": m["gap_bottom"], "fatigue": m["fatigue_use"] * 1.1,
                     "yield": m["yield_use"], "bearing": m["bearing_load"] / design.BEARING_C0R,
                     "magnet": m["magnet_use"] if m.get("edge_hold") else m["edge_lift"],
                     "edge_inside": m["edge_gap_inside"]}
    rec["forces"] = {"roller1": m["roller1_force"], "roller1m": m["roller1m_force"], "roller2": m["roller2_force"],
                     "roller2m": m.get("roller2m_force", 0.0),
                     "bearing_load": m["bearing_load"], "carriage_top": m["carriage_top_force"],
                     "carriage_bottom": m["carriage_bottom_force"], "edge_hold_line": m.get("edge_hold_line")}
    return rec


def optimise(inputs=None, ranges=None, evaluator=None, log=None, max_eval=400, progress=None, rough=True):
    """Returns {"inputs": best inputs, "strip": its results, "cost", "limits_not_met",
    "evaluations", "start": the results of the start design, "bounds", "history", "stages"}.
    evaluator(p) -> the "strip" results, for a test or another model: then the search has one
    stage. Default: the 3D model, coarse grid first and then the full grid (rough=False: the
    full grid only, as before 2026-12-15).
    progress: a progress.Progress. It gets the state of the search after every run."""
    import progress as prog
    p0 = design.fill(inputs)
    say = log or (lambda m: None)
    pr = progress or prog.Null()
    if evaluator is None:
        model = lambda q, grid: design.evaluate({k: v for k, v in q.items() if not k.startswith("_")},
                                                parts=("strip",), progress=pr, grid=grid)["strip"]
    else:
        model, rough = (lambda q, grid: evaluator(q)), False
    ranges = {**DEFAULT_RANGE, **(ranges or {})}
    base = design.defaults()
    plist = {q["key"]: q for q in design.load_params()["params"]}
    bounds = {}
    for k in VARS:
        lo, hi = base[k] + ranges[k][0], base[k] + ranges[k][1]
        bounds[k] = (max(lo, plist[k]["min"]), min(hi, plist[k]["max"]))
    history = []
    limits = {"gap_top": ["min", p0["gap_min"]], "gap_bottom": ["min", p0["gap_min"]], "fatigue": ["max", 1.0],
              "yield": ["max", 1.0], "bearing": ["max", 1.0],
              "magnet": ["max", 1.0] if p0["edge_hold"] else ["max", design.EDGE_LIFT_MAX], "edge_inside": ["min", 0.0]}

    def search(stage, grid, x, step0, budget, note=None):
        """The pattern search with one model, for at most `budget` new runs. Returns the best
        x, its (cost, results, violations), and the same for the first x."""
        seen = cache[grid]                     # a design is never run twice on the same grid
        n0 = len(seen)
        state = {"best": None, "step": dict(step0)}

        def f(x):
            key = tuple(round(x[k], 4) for k in VARS)
            if key not in seen:
                pr.check()
                pr.opt_run(stage, len(history) + 1, state["step"], STEP_MIN, note)
                q = dict(p0, **x)
                t0 = time.time()
                try:
                    m = model(q, grid)
                    c, v = cost(q, m)
                except RuntimeError as e:          # a design the model cannot solve
                    m, c, v = None, 1e9, {"model": str(e)}
                seen[key] = (c, m, v)
                rec = _run_record(len(history) + 1, stage, q, c, m, v, time.time() - t0)
                if state["best"] is None or c < state["best"][0] - 1e-6:
                    state["best"] = seen[key]
                    rec["best"] = True
                history.append(rec)
                pr.opt_done(rec, limits)
                say(f"    {stage} run {rec['n']}: pull {q['pull']:.0f} N, dx {q['r2_dx']:+.2f}, dz {q['r2_dz']:+.2f}, "
                    f"r1 {q['r1_bottom']:.2f}: cost {c:.3f}, "
                    + (", ".join(f"{k} {val:.3f}" for k, val in rec["not_met"].items()) or "all limits met")
                    + f" ({rec['seconds']:.0f} s)")
            return seen[key]
        x = {k: min(max(x[k], bounds[k][0]), bounds[k][1]) for k in VARS}
        best = first = f(x)
        step = state["step"]
        while len(seen) - n0 < budget and any(step[k] > STEP_MIN[k] for k in VARS):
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
                        break
            if not improved:
                for k in VARS:
                    step[k] = max(step[k] / 2, STEP_MIN[k] * 0.999)
                if all(step[k] <= STEP_MIN[k] for k in VARS):
                    break
        xr_ = {k: round(x[k], ROUND[k]) for k in VARS}
        r = f(xr_)
        if r[0] > best[0] + 1e-3:              # the rounded design is worse: keep the design as found
            say(f"  {stage}: rounding the inputs would raise the cost from {best[0]:.3f} to {r[0]:.3f}; kept as found")
            return x, best, first
        x = xr_
        return x, r, first

    x0 = {k: p0[k] for k in VARS}
    stages = []
    cache = {"coarse": {}, "full": {}}
    if rough:
        say("rough search: coarse grid")
        xr, br, _ = search("rough", "coarse", x0, STEP0, max_eval)
        stages.append({"stage": "rough", "runs": len(history), "best": xr, "cost": br[0]})
        say(f"rough search done: {len(history)} runs, pull {xr['pull']:.0f} N, dx {xr['r2_dx']:+.2f}, dz {xr['r2_dz']:+.2f}, "
            f"r1 {xr['r1_bottom']:.2f}")
        say("refine: full model")
        # the full model at the start design (for the comparison) and from the rough best
        n_before = len(history)
        start = search("full", "full", x0, {k: STEP_MIN[k] * 0.999 for k in VARS}, 1,
                       note="the start design with the full model, for the comparison")[2]
        x, best, _ = search("full", "full", xr, {k: STEP0[k] / 4 for k in VARS}, max(8, max_eval // 8))
        if start[0] < best[0] - 1e-6:          # the rough search led away from a better start: keep the start
            say("  the start design is better than the refined design of the rough search: refine from the start")
            x, best, _ = search("full", "full", x0, {k: STEP0[k] / 4 for k in VARS}, max(8, max_eval // 8))
        stages.append({"stage": "full", "runs": len(history) - n_before, "best": x, "cost": best[0]})
    else:
        x, best, start = search("full", "full", x0, STEP0, max_eval)
        stages.append({"stage": "full", "runs": len(history), "best": x, "cost": best[0]})
    runs = list(cache["full"].values())
    out_p = dict(p0, **x)
    solved = [v for c, m, v in runs if m is not None]
    return {"limits_summary": limits_summary(p0, best[2], solved), "inputs": {k: v for k, v in out_p.items() if not k.startswith("_")}, "strip": best[1], "cost": best[0],
            "limits_not_met": {k: v for k, v in best[2].items() if v and v > 1e-9},
            "evaluations": len(history), "evaluations_full": sum(1 for h in history if h["stage"] == "full"),
            "bounds": {k: list(bounds[k]) for k in VARS},
            "start": {"strip": start[1], "cost": start[0]}, "history": history, "stages": stages, "limits": limits}
