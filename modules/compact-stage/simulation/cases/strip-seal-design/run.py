# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Run the seal strip design tool without a window.

    doqs sim run modules/compact-stage/strip-seal-design      the current design, with checks
    python run.py                                             the same, by hand
    python run.py --set t=0.2 --set pull=200                  another design
    python run.py --optimize --out design.json                search pull and rollers 2/3, write the design file
    python run.py --optimize --range pull=-100,150 --range r2_dx=-2,2

Writes into results/strip-seal-design/: outputs.json (numbers for doqs), summary.md (the
report) and design.json (what to change in the CAD). An agent reads design.json.
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import checks     # noqa: E402
import design     # noqa: E402
import optimize   # noqa: E402
import engine     # noqa: E402

RESULTS = Path(os.environ.get("DOQS_RESULTS_DIR") or HERE.parent.parent / "results" / HERE.name)


def _value(text):
    if text.lower() in ("true", "false"):
        return text.lower() == "true"
    try:
        return float(text)
    except ValueError:
        return text


def _num(v, digits=3):
    return f"{v:.{digits}f}" if isinstance(v, float) else str(v)


def summary(res, chk, opt, seconds):
    p, m = res["inputs"], res["strip"]
    L = ["# Seal strip design: result", "",
         f"Design: strip {p['t']} mm ({p['material']}), pull {p['pull']:.0f} N, rollers 2/3 moved "
         f"{p['r2_dx']:+.2f} mm along the travel and {p['r2_dz']:+.2f} mm in height. "
         + ("This is the result of the optimization." if opt else "") , "",
         "## Limits", "", "| Limit | Value | Allowed | Result |", "| --- | --- | --- | --- |"]
    for c in res["checks"]:
        lim = f"at least {c['min']} {c['unit']}" if "min" in c else f"at most {c['max']} {c['unit']}"
        L.append(f"| {c['label']} | {c['value']:.3f} {c['unit']} | {lim} | {'pass' if c['ok'] else '**FAIL**'} |")
    L += ["", "## Strip (3D model)", "",
          f"- Across the width, the strip middle is {m['bump_roller1']:+.2f} mm against the roller line at rollers 1 and 4, "
          f"and {m['bump_roller2']:+.2f} mm at rollers 2 and 3.",
          f"- Room to carriage-top {m['gap_top']:.2f} mm, to carriage-bottom {m['gap_bottom']:.2f} mm "
          f"(0 means the strip touches). The smallest room to carriage-top is {m['gap_top_at'][0]:.0f} mm from the carriage "
          f"end face and {abs(m['gap_top_at'][1] - 105):.0f} mm from the middle of the stage; to carriage-bottom "
          f"{m['gap_bottom_at'][0]:.0f} mm and {abs(m['gap_bottom_at'][1] - 105):.0f} mm.",
          f"- Force per roller sleeve: {m['roller1_force']:.0f} N (rollers 1, 4), {m['roller2_force']:.0f} N (rollers 2, 3). "
          f"Per bearing: {m['bearing_load']:.0f} N.",
          f"- Highest stress {m['stress_peak']:.0f} MPa. Fatigue amplitude {m['fatigue_amp']:.0f} MPa against a limit of "
          f"{m['fatigue_limit']:.0f} MPa, worst at y = {m['fatigue_at_y']:.0f} mm.",
          f"- On the wiper line the strip middle is {m['wiper_line_low']:.2f} mm below the base top."]
    s = res.get("screw")
    if s and s.get("collapse"):
        L += ["", "## Preload hole (countersunk screw)", "",
              f"- The model carried {s['load_reached']:.0%} of the pull and then found no balance: the steel next to "
              f"the hole yields through. **The hole deforms permanently.**",
              f"- Hertz formula: {s['hertz_pressure']:.0f} MPa contact pressure; yield strength {s['yield_strength']:.0f} MPa."]
    elif s:
        L += ["", "## Preload hole (countersunk screw)", "",
              f"- Highest contact pressure {s['pressure_peak']:.0f} MPa (Hertz formula {s['hertz_pressure']:.0f} MPa); "
              f"yield strength {s['yield_strength']:.0f} MPa.",
              f"- Largest permanent strain {100 * s['plastic_strain_peak']:.3f} % (limit 0.2 %). "
              f"The hole stays {s['permanent_um']:.2f} µm longer after the load is taken away.",
              f"- Verdict: {'the hole deforms permanently' if s['permanent'] else 'no permanent deformation of the hole by the 0.2 % rule'}.",
              f"- The 45° cone first touches the top corner of the hole. Estimate: the corner is pressed flat over about "
              f"{s['corner_flat_mm']:.2f} mm. This is a local mark, and only an estimate."]
    w = res.get("wiper")
    if w and w.get("push_max") is not None:
        L += ["", "## Wiper", "",
              f"- {p['wiper_run']}: pushes the strip down {w['push_max']:.3f} mm at most; force {w['force_per_wiper']:.1f} N "
              f"and friction {w['friction_per_wiper']:.1f} N per wiper."]
    if opt:
        L += ["", "## Optimization", "",
              f"- {opt['evaluations']} model runs. Search range: pull {opt['bounds']['pull'][0]:.0f} to {opt['bounds']['pull'][1]:.0f} N, "
              f"rollers 2/3 along the travel {opt['bounds']['r2_dx'][0]:+.1f} to {opt['bounds']['r2_dx'][1]:+.1f} mm, "
              f"in height {opt['bounds']['r2_dz'][0]:+.1f} to {opt['bounds']['r2_dz'][1]:+.1f} mm.",
              "- The CAD geometry is not checked: check pockets and walls after the change.",
              ("- Limits still not met: " + ", ".join(opt["limits_not_met"]) + "."
               if opt["limits_not_met"] else "- All limits of the search are met.")]
    L += ["", "## Checks of the model", ""] + [f"- {c['line']}" for c in chk.values()]
    L += ["", "## Not confirmed", "",
          "- The fatigue limit and the strengths are the values of the Alleima 11R51 data as used by the old fatigue tool. "
          "The plastic strain at the tensile strength (1 %) is an assumption.",
          "- The magnet pull under the strip edges (0.005 N/mm²) is an estimate.",
          "- The steel strip itself is not measured yet. Only the paper test confirms the shape across the width.",
          "- Wiper: felt stiffness, the HEMW lip shape and the friction values are not confirmed (see the README).",
          "", f"Run time {seconds:.0f} s. Model: strip3d {res['model']['version']}, grid {res['model']['grid']}; {engine.solvers()}.", ""]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--set", action="append", default=[], metavar="KEY=VALUE", help="a design input (see params.json)")
    ap.add_argument("--optimize", action="store_true", help="search pull and the position of rollers 2/3")
    ap.add_argument("--range", action="append", default=[], metavar="KEY=LOW,HIGH",
                    help="search range around the current design, for pull, r2_dx or r2_dz")
    ap.add_argument("--out", help="also write the design file here")
    ap.add_argument("--strip-only", action="store_true", help="skip the wiper and the preload hole (no CalculiX)")
    ap.add_argument("--no-checks", action="store_true", help="skip the model checks")
    a = ap.parse_args(argv)
    inputs = {k: _value(v) for k, v in (s.split("=", 1) for s in a.set)}
    ranges = {k: tuple(float(x) for x in v.split(",")) for k, v in (s.split("=", 1) for s in a.range)}
    t0 = time.time()
    log = lambda msg: print(f"[{time.time() - t0:5.0f} s] {msg}", flush=True)
    opt = None
    if a.optimize:
        opt = optimize.optimise(inputs, ranges, log=log)
        inputs = {k: opt["inputs"][k] for k in set(inputs) | set(optimize.VARS)}
    parts = ("strip",) if a.strip_only else ("strip", "screw", "wiper")
    res = design.evaluate(inputs, log=log, parts=parts)
    chk = {} if a.no_checks else checks.run_all(log=log)
    des = design.cad_design(design.fill(inputs), res)
    if opt:
        des["optimization"] = {k: opt[k] for k in ("bounds", "evaluations", "limits_not_met", "cost")}
        des["optimization"]["start"] = opt["start"]["strip"]

    values = {f"{c['key']}_value": float(c["value"]) for c in res["checks"]}
    values.update({"bump_roller1_mm": res["strip"]["bump_roller1"], "bump_roller2_mm": res["strip"]["bump_roller2"]})
    for c in chk.values():
        values.update({k: float(v) for k, v in c.items() if k not in ("ok", "line")})
    values = {k: round(v, 4) for k, v in values.items()}
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "design.json").write_text(json.dumps(des, indent=1), encoding="utf-8")
    if a.out:
        Path(a.out).write_text(json.dumps(des, indent=1), encoding="utf-8")
    (RESULTS / "summary.md").write_text(summary(res, chk, opt, time.time() - t0), encoding="utf-8")
    (RESULTS / "outputs.json").write_text(json.dumps({
        "values": values, "tool": {"version": f"strip3d {design.VERSION}; {engine.solvers()}"}}, indent=1), encoding="utf-8")
    for c in res["checks"]:
        log(f"{'pass' if c['ok'] else 'FAIL'}  {c['label']}: {c['value']:.3f} {c['unit']}")
    log(f"written: {RESULTS / 'design.json'}")


if __name__ == "__main__":
    main()
