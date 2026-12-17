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


def _deg(v):
    """Angle of a force [x, z] from vertical, in degrees (+: towards +x)."""
    import math
    return f"{math.degrees(math.atan2(v[0], abs(v[1]))):+.0f}°"


def _num(v, digits=3):
    return f"{v:.{digits}f}" if isinstance(v, float) else str(v)


def summary(res, chk, opt, seconds):
    p, m = res["inputs"], res["strip"]
    L = ["# Seal strip design: result", "",
         f"Design: strip {p['t']} mm ({p['material']}), pull {p['pull']:.0f} N, rollers 2/3 moved "
         f"{p['r2_dx']:+.2f} mm along the travel and {p['r2_dz']:+.2f} mm in height, rollers 1/4 "
         f"{p['r1_bottom']:.2f} mm above the base top. "
         + ("Rollers 1 and 4 have a third roller in the middle of the width. " if p.get("r1_middle") else "")
         + ("Rollers 2 and 3 have a third roller in the middle of the width. " if p.get("r2_middle") else "")
         + f"Room wanted to the carriage: {p['gap_min']:g} mm. "
         + ("This is the result of the optimization." if opt else "") , "",
         "## Limits", "", "| Limit | Value | Allowed | Result |", "| --- | --- | --- | --- |"]
    for c in res["checks"]:
        lim = f"at least {c['min']} {c['unit']}" if "min" in c else f"at most {c['max']} {c['unit']}"
        L.append(f"| {c['label']} | {c['value']:.3f} {c['unit']} | {lim} | {'pass' if c['ok'] else '**FAIL**'} |")
    L += ["", "## Strip (3D model)", "",
          f"- Across the width, the strip middle is {m['bump_roller1']:+.2f} mm against the roller line at rollers 1 and 4, "
          f"and {m['bump_roller2']:+.2f} mm at rollers 2 and 3."
          + (f" Between the middle roller and an edge roller the strip rises {m['bump_roller1_max']:.2f} mm at most "
             "above the edge roller line." if p.get("r1_middle") else ""),
          f"- Room to carriage-top {m['gap_top']:.2f} mm, to carriage-bottom {m['gap_bottom']:.2f} mm "
          f"(0 means the strip touches). The smallest room to carriage-top is {m['gap_top_at'][0]:.0f} mm from the carriage "
          f"end face and {abs(m['gap_top_at'][1] - 105):.0f} mm from the middle of the stage; to carriage-bottom "
          f"{m['gap_bottom_at'][0]:.0f} mm and {abs(m['gap_bottom_at'][1] - 105):.0f} mm.",
          f"- Force per roller sleeve: {m['roller1_force']:.0f} N (rollers 1, 4), {m['roller2_force']:.0f} N (rollers 2, 3). "
          + (f"{m['roller1m_force']:.0f} N (middle roller of rollers 1, 4). " if p.get("r1_middle") else "")
          + (f"{m['roller2m_force']:.0f} N (middle roller of rollers 2, 3). " if p.get("r2_middle") else "")
          + f"Per bearing: {m['bearing_load']:.0f} N.",
          (f"- The strip edge is held on the magnet strips from the end clamp to the carriage end face. For this the "
           f"magnets must pull with up to {m['edge_hold_line']:.3f} N per mm of strip length in front of the carriage, "
           f"{m['magnet_use']:.1f} times what the magnet strip gives ({m['magnet_line_estimate']:.3f} N per mm: "
           f"{p['magnet_pull']:g} N/cm² on 3 mm), and {m['edge_hold_force']:.0f} N in total for one edge at one "
           f"carriage end." if m["edge_hold"] else
           f"- The strip edge is not held: it lifts up to {m['edge_lift']:.3f} mm off the base in front of the carriage."),
          f"- Under the carriage the strip edge is {m['edge_gap_inside']:.3f} mm above the base at the lowest place, "
          f"{m['edge_gap_inside_at']:.1f} mm from the carriage end face (0 or less: it touches the magnet strips).",
          f"- Direction of the force of the strip on a sleeve: roller 1 {_deg(m['roller1_vec'])}, roller 2 {_deg(m['roller2_vec'])} "
          "from vertical (+: towards the carriage middle).",
          f"- Highest stress {m['stress_peak']:.0f} MPa, {m['stress_peak_at'][0]:.1f} mm from the carriage end face and "
          f"{m['stress_peak_at'][1] - 105 - p['roller_y']:+.1f} mm from the inner end of the roller sleeve. Within 1 mm of a sleeve "
          f"end {m['stress_sleeve_end']:.0f} MPa, elsewhere {m['stress_elsewhere']:.0f} MPa. Sleeve ends rounded with "
          f"{p['roller_edge_r']:g} mm (not confirmed).",
          f"- Fatigue amplitude {m['fatigue_amp']:.0f} MPa against a limit of "
          f"{m['fatigue_limit']:.0f} MPa, worst at y = {m['fatigue_at_y']:.0f} mm.",
          f"- On the wiper line the strip middle is {m['wiper_line_low']:.2f} mm below the base top.",
          f"- Each strip end is drawn in {m['end_draw_in']:.2f} mm from the flat strip, mostly when the strip is laid "
          "into the carriage."]
    bt = res.get("bolt_travel")
    if bt and bt.get("error"):
        L += [f"- Bolt travel from 0 N to the set pull: not calculated: {bt['error']}"]
    elif bt:
        L += [f"- Bolt travel from 0 N to {bt['pull']:.0f} N: {bt['travel']:.3f} mm at each strip end, "
              f"{bt['travel_both']:.3f} mm for both ends. One bolt gives {bt['stroke']:.2f} mm, so this is "
              f"{100 * bt['share']:.0f} % of its stroke. Left out: friction of the strip on the base and the magnets."]
    s3 = res.get("screw3d")
    if s3 and s3.get("error"):
        L += ["", "## Preload bolt slot in 3D (eccentric bolt)", "", f"- Not calculated: {s3['error']}"]
    elif s3:
        L += ["", "## Preload bolt slot in 3D (eccentric bolt)", ""]
        if s3.get("collapse"):
            L += [f"- The model carried {s3['load_reached']:.0%} of the pull and then found no balance: the strip at "
                  "the slot yields through. **The slot deforms permanently.** The numbers below are at that load."]
        L += [f"- Head {s3['head_d']:g} mm at a turn of {s3['bolt_turn']:g}° from mid-stroke; slot {s3['slot_w']:.1f} mm "
              f"along the strip; {s3['bridge']:.2f} mm of strip between the strip end and the slot.",
              f"- Highest stress under load {s3['von_mises_peak']:.0f} MPa; yield strength {s3['yield_strength']:.0f} MPa.",
              f"- Largest permanent strain {100 * s3['plastic_strain_peak']:.2f} % (limit 0.2 %). "
              f"The slot stays {s3['permanent_um']:.0f} µm longer after the load is taken away "
              f"({s3['hole_growth_loaded_um']:.0f} µm under load).",
              f"- The slot edge at the head lifts {s3['edge_up_loaded_um']:.0f} µm under load and stays "
              f"{s3['edge_up_permanent_um']:.0f} µm up. The head touches the slot side over {s3['contact_length_mm']:.2f} mm.",
              f"- Verdict: {'the slot deforms permanently' if s3['permanent'] else 'no permanent deformation by the 0.2 % rule'}.",
              "- Why the edge lifts: the strip slopes about 20° at the head, so the upright head pushes on its lower "
              f"corner. Over the counterbore ({s3['cbore_r']:.2f} mm round the screw axis) the strip has no support.",
              "- Left out: friction, the end clamp on top (loose while the bolt is set), the stress of bending the "
              "strip onto the ramp."]
    s = res.get("screw")
    if s and s.get("error"):
        L += ["", "## Preload bolt slot, sheet model (2D)", "", f"- Not calculated: {s['error']}"]
    elif s and s.get("collapse"):
        L += ["", "## Preload bolt slot, sheet model (2D)", "",
              f"- The model carried {s['load_reached']:.0%} of the pull and then found no balance: the steel next to "
              f"the slot yields through. **The slot deforms permanently.**",
              f"- Hertz formula: {s['hertz_pressure']:.0f} MPa contact pressure; yield strength {s['yield_strength']:.0f} MPa."]
    elif s:
        L += ["", "## Preload bolt slot, sheet model (2D)", "",
              f"- Highest contact pressure {s['pressure_peak']:.0f} MPa (Hertz formula for a cylinder on a flat edge "
              f"{s['hertz_pressure']:.0f} MPa); yield strength {s['yield_strength']:.0f} MPa.",
              f"- Largest permanent strain {100 * s['plastic_strain_peak']:.3f} % (limit 0.2 %). "
              f"The slot stays {s['permanent_um']:.2f} µm longer after the load is taken away.",
              f"- Verdict: {'the slot deforms permanently' if s['permanent'] else 'no permanent deformation by the 0.2 % rule'}.",
              "- The sheet model has no slope: the load is spread evenly over the thickness. The 3D model has the "
              "slope, so its contact is on the lower corner only."]
    w = res.get("wiper")
    if w and w.get("push_max") is not None:
        L += ["", "## Wiper", "",
              f"- {p['wiper_run']}: pushes the strip down {w['push_max']:.3f} mm at most; force {w['force_per_wiper']:.1f} N "
              f"and friction {w['friction_per_wiper']:.1f} N per wiper."]
    if opt:
        L += ["", "## Optimization", "",
              f"- {opt['evaluations']} model runs, {opt['evaluations_full']} of them with the full model (the others: "
              f"the rough search on a coarse grid). Search range: pull {opt['bounds']['pull'][0]:.0f} to {opt['bounds']['pull'][1]:.0f} N, "
              f"rollers 2/3 along the travel {opt['bounds']['r2_dx'][0]:+.1f} to {opt['bounds']['r2_dx'][1]:+.1f} mm, "
              f"in height {opt['bounds']['r2_dz'][0]:+.1f} to {opt['bounds']['r2_dz'][1]:+.1f} mm, rollers 1/4 "
              f"{opt['bounds']['r1_bottom'][0]:.2f} to {opt['bounds']['r1_bottom'][1]:.2f} mm above the base top.",
              "- The CAD geometry is not checked: check pockets and walls after the change.",
              ("- Rough search: a scan of " + str(opt.get("scan", 0)) + " designs over the range, then a search from "
               + str(opt.get("starts", 0)) + " starts (the current design and the best scan designs). "
               "When the starts end at different designs, the score has more than one low point in the range."
               if opt.get("scan") else "- One search from the current design (no scan)."),
              *[f"  - {s['stage']} from {optimize._fmt(s['start'])}: ends at {optimize._fmt(s['best'])}, "
                f"cost {s['cost']:.3f} ({s['runs']} runs{', coarse grid' if s['stage'] == 'rough' else ', full model'})"
                for s in opt.get("stages", []) if "start" in s],
              ("- Limits still not met: " + ", ".join(opt["limits_not_met"]) + "."
               if opt["limits_not_met"] else "- All limits of the search are met.")]
        if opt["limits_not_met"]:
            L += ["", "### Which limit blocks most", "",
                  "Miss at the best design: how far it misses the limit (mm for the room, a ratio for the others), and "
                  "that miss as a share of the limit. Closest in the search: the smallest miss of any design the search "
                  "ran, so 0 means some design met this limit on its own.", "",
                  "| Limit | Miss at the best design | Share of the limit | Closest in the search | Runs that fail it |",
                  "| --- | --- | --- | --- | --- |"]
            for r in opt["limits_summary"]:
                L.append(f"| {r['label']} | {r['miss_at_best']:.3f} | {r['share_at_best']:.0%} | {r['closest_in_search']:.3f} | "
                         f"{r['runs_failing']} of {r['runs']} |")
            top = opt["limits_summary"][0]
            L += ["", f"Blocking most: **{top['label']}**"
                  + ("" if top["met_somewhere"] else ", and no design in the search range meets it") + "."]
    L += ["", "## Checks of the model", ""] + [f"- {c['line']}" for c in chk.values()]
    L += ["", "## Not confirmed", "",
          "- The fatigue limit and the strengths are the values of the Alleima 11R51 data as used by the old fatigue tool. "
          "The plastic strain at the tensile strength (1 %) is an assumption.",
          f"- The magnet pull under the strip edges ({p['magnet_pull']:g} N/cm² on a 3 mm magnet strip) is the value of "
          "Niels Bosmans (2026-12-15); no data sheet of the magnet strip is in the repository. The model holds the strip "
          "edge on the magnet strips in front of the carriage; under the carriage the magnets pull with this value, "
          "fading to nothing at 1 mm lift (an assumption).",
          "- The steel strip itself is not measured yet. Only the paper test confirms the shape across the width.",
          "- Wiper: felt stiffness, the HEMW lip shape and the friction values are not confirmed (see the README).",
          "- The round edge at the ends of the roller sleeves (input roller_edge_r): the CAD sleeve is a plain cut tube. "
          "See the edge study in the README for how much it matters.",
          "- Preload bolt: the head size and offset (NBK SLEC-M4-B, 7 mm, 0.4 mm) and the slot come from the CAD "
          "parameters; the cavity edge from the CAD log of 2026-11-24. The head is rigid and the slot side slides on it "
          "without friction.",
          "", f"Run time {seconds:.0f} s. Model: strip3d {res['model']['version']}, grid {res['model']['grid']}; {engine.solvers()}.", ""]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--set", action="append", default=[], metavar="KEY=VALUE", help="a design input (see params.json)")
    ap.add_argument("--optimize", action="store_true",
                    help="search pull, the position of rollers 2/3 and the height of rollers 1/4")
    ap.add_argument("--range", action="append", default=[], metavar="KEY=LOW,HIGH",
                    help="search range around the current design, for pull, r2_dx, r2_dz or r1_bottom")
    ap.add_argument("--no-rough", action="store_true",
                    help="with --optimize: the full model for every run, without the rough search on a coarse grid")
    ap.add_argument("--preset", help="start from a stored design (presets.json); --set changes it")
    ap.add_argument("--out", help="also write the design file here")
    ap.add_argument("--strip-only", action="store_true", help="skip the wiper and the preload bolt (no CalculiX)")
    ap.add_argument("--no-checks", action="store_true", help="skip the model checks")
    a = ap.parse_args(argv)
    inputs = dict(design.preset(a.preset)["inputs"]) if a.preset else {}
    inputs.update({k: _value(v) for k, v in (s.split("=", 1) for s in a.set)})
    ranges = {k: tuple(float(x) for x in v.split(",")) for k, v in (s.split("=", 1) for s in a.range)}
    t0 = time.time()
    log = lambda msg: print(f"[{time.time() - t0:5.0f} s] {msg}", flush=True)
    opt = None
    if a.optimize:
        opt = optimize.optimise(inputs, ranges, log=log, rough=not a.no_rough)
        inputs = {k: opt["inputs"][k] for k in set(inputs) | set(optimize.VARS)}
    parts = ("strip",) if a.strip_only else ("strip", "screw", "wiper")
    res = design.evaluate(inputs, log=log, parts=parts)
    chk = {} if a.no_checks else checks.run_all(log=log)
    des = design.cad_design(design.fill(inputs), res)
    if opt:
        des["optimization"] = {k: opt[k] for k in ("bounds", "evaluations", "evaluations_full", "scan", "starts", "limits_not_met", "cost",
                                                           "limits_summary", "stages", "history")}
        des["optimization"]["start"] = opt["start"]["strip"]

    values = {f"{c['key']}_value": float(c["value"]) for c in res["checks"]}
    values.update({"bump_roller1_mm": res["strip"]["bump_roller1"], "bump_roller2_mm": res["strip"]["bump_roller2"],
                   "roller1m_force_n": res["strip"]["roller1m_force"], "roller2m_force_n": res["strip"]["roller2m_force"],
                   "edge_hold_line_n_mm": res["strip"]["edge_hold_line"], "edge_gap_inside_mm": res["strip"]["edge_gap_inside"]})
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
