# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Hand model of an eccentric clamping screw that holds an SSR15X rail sideways.

The concept replaces each rail pin and its countersunk screw by one NBK SLEC-B
clamping screw (catalogue page 696). The cylindrical head of this screw is off
the screw axis by e. A guide (ground shank, g7) under the head sits in an H8
bore in the base floor; the thread below it goes into the floor. When the
screw turns, the side of the head moves towards the rail like a cam and
presses the flat side of the rail foot. The guide carries the side force into
the base, so the screw does not bend.

Assumptions of the model (say so when you use the results):

- The head does not seat on the floor, so the screw has no axial force. NBK
  says the wedge effect gives a large clamping force at a low torque, which
  fits this. The head stands 0 to one thread pitch above the floor, set by
  where the thread starts: both ends are checked.
- The torque is taken by three moments: the normal force at the cam lever
  e sin(theta), the friction of the head sliding on the rail, and the
  friction of the guide in its bore. The thread takes no force.
- The guide is rigid in its bore, with a pressure that falls linearly along
  it (short rigid pin under a side force and a moment).
- All friction values are estimates. NBK gives no torque or force data on
  page 696: not confirmed.

Section across the rail: y from the rail side face (away from the rail), z up
from the base floor. Units: N, mm, MPa, N*mm.

    python3 eccentric_screw.py           # print the result, write eccentric_screw.json
    python3 eccentric_screw.py --check   # check one point worked by hand
"""
import json
import math
import os
import sys
import tomllib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import rail_pin  # noqa: E402  (Hertz formulas, rail screw grip)


def cam_angle(sc, c):
    """Turning angle of the head when its side touches a face c from the axis.

    theta = 0: the offset points at the rail (largest reach R + e).
    Returns (cos theta, sin theta). The reach of the head is R + e cos theta.
    """
    cos_t = (c - sc["D1"] / 2) / sc["e"]
    if not -1.0 <= cos_t <= 1.0:
        raise ValueError(f"face at {c} mm is outside the adjustment range of the head")
    return cos_t, math.sqrt(1.0 - cos_t ** 2)


def contact_band(rp, es, sc, z_b):
    """Lower and upper end of the head side that touches the flat side of the rail."""
    lo = max(z_b + es["head_chamfer"], rp["rail_flat_lo"])
    hi = min(z_b + sc["L1"] - es["head_chamfer"], rp["rail_flat_hi"])
    return lo, hi


def bore_pressure(a, length):
    """Rigid guide of length L in a bore, side force N at height a above the bore top.

    The force per unit length falls linearly from q0 at the bore top. Returns
    (q0, k_abs), both per newton of N: q0 in 1/mm, k_abs = integral of |q|
    (1 for a uniform pressure). Force and moment balance give
    q0 = (4 + 6 a / L) / L and dq/dz = -12 (a + L / 2) / L^3.
    """
    q0 = (4 + 6 * a / length) / length
    q1 = -12 * (a + length / 2) / length ** 3
    q_end = q0 + q1 * length
    if q_end >= 0:
        return q0, 0.5 * (q0 + q_end) * length
    z0 = -q0 / q1
    return q0, 0.5 * q0 * z0 + 0.5 * (-q_end) * (length - z0)


def geometry(rp, es, sc):
    """Fit of the screw beside the rail. Worst ends of the tolerances."""
    r_head = sc["D1"] / 2
    c_lo, c_hi = sc["E"], sc["E"] + es["c_tol"]
    bands = [contact_band(rp, es, sc, z) for z in (0.0, sc["pitch"])]
    head_top_max = sc["pitch"] + sc["L1"]
    g = {
        "c_lo": c_lo, "c_hi": c_hi,
        "reach_min": r_head - sc["e"], "reach_max": r_head + sc["e"],
        "contact_length_min": min(hi - lo for lo, hi in bands),
        "head_top_max": head_top_max,
        "block_clearance": rp["block_gap"] - head_top_max,
        # The far side of the head when the face is furthest away.
        "head_far_edge_y": c_hi + r_head + sc["e"],
        "bore_edge_to_rail": c_lo - sc["d"] / 2,
        # Head seated on the floor: the thread end is lowest.
        "thread_protrusion": sc["L3"] + sc["L2"] - es["floor_t"],
    }
    g["in_range"] = g["reach_min"] <= c_lo and c_hi <= g["reach_max"]
    g["fits_inner_side"] = g["head_far_edge_y"] <= rp["inner_gap"]
    g["fits_outer_side"] = g["head_far_edge_y"] <= rp["wall_gap"]
    return g


def evaluate(rp, es, sc, torque_nm, c, mu, z_b, mat):
    """Forces, stresses and contact pressures for one torque, face distance and friction."""
    r_head = sc["D1"] / 2
    _, sin_t = cam_angle(sc, c)
    lo, hi = contact_band(rp, es, sc, z_b)
    l_c = hi - lo
    a = (lo + hi) / 2                     # height of the side force above the bore top
    length = sc["L3"] - z_b               # guide length inside the bore
    q0, k_abs = bore_pressure(a, length)
    d = sc["d"]

    # Torque per newton of rail force (mm): cam lever, head friction, guide friction.
    lever = sc["e"] * sin_t + mu * c + mu * k_abs * d / 2
    t = torque_nm * 1000.0
    n = t / lever

    # Guide at the bore top: bending from the side force, torsion (full torque, conservative).
    sig_b = 32 * n * a / (math.pi * d ** 3)
    tau = 16 * t / (math.pi * d ** 3)
    red = math.sqrt(sig_b ** 2 + 3 * tau ** 2)

    es_ss = rail_pin.e_star(mat["e_steel"], mat["nu_steel"], mat["e_steel"], mat["nu_steel"])
    p_rail = rail_pin.hertz_line(n / l_c, r_head, es_ss)
    p_bore = n * q0 / d
    return {
        "torque_nm": torque_nm, "c_mm": c, "mu": mu, "z_b_mm": z_b, "sin_theta": sin_t,
        "contact_length_mm": l_c, "force_height_mm": a, "lever_mm": lever,
        "rail_force_n": n, "drag_along_rail_n": mu * n,
        "p_rail_mpa": p_rail, "p_bore_mpa": p_bore, "sigma_guide_mpa": red,
        "util_head_rail": p_rail / (rp["line_yield_factor"] * es["rp02_screw"]),
        "util_bore": p_bore / rp["rp02_base"],
        "util_guide": red / es["rp02_screw"],
        # The rail force tries to turn the head back with N e sin(theta);
        # friction at the head and in the bore holds it.
        "lock_ratio": mu * (c + k_abs * d / 2) / (sc["e"] * sin_t),
    }


def with_force(r, rp, es, sc, n_new, mat):
    """The same contact with a larger rail force (service load added); torque unchanged."""
    out = dict(r)
    f = n_new / r["rail_force_n"]
    out["rail_force_n"] = n_new
    es_ss = rail_pin.e_star(mat["e_steel"], mat["nu_steel"], mat["e_steel"], mat["nu_steel"])
    out["p_rail_mpa"] = rail_pin.hertz_line(n_new / r["contact_length_mm"], sc["D1"] / 2, es_ss)
    out["p_bore_mpa"] = r["p_bore_mpa"] * f
    out["util_head_rail"] = out["p_rail_mpa"] / (rp["line_yield_factor"] * es["rp02_screw"])
    out["util_bore"] = out["p_bore_mpa"] / rp["rp02_base"]
    d = sc["d"]
    sig_b = 32 * n_new * r["force_height_mm"] / (math.pi * d ** 3)
    tau = 16 * r["torque_nm"] * 1000.0 / (math.pi * d ** 3)
    out["sigma_guide_mpa"] = math.sqrt(sig_b ** 2 + 3 * tau ** 2)
    out["util_guide"] = out["sigma_guide_mpa"] / es["rp02_screw"]
    return out


def corners(rp, es, sc, torque_nm, mat):
    """Every combination of friction, face distance and head height at one torque."""
    g = geometry(rp, es, sc)
    cs = [g["c_lo"], (g["c_lo"] + g["c_hi"]) / 2, g["c_hi"]]
    mus = sorted({es["mu"], *es["mu_spread"]})
    return [evaluate(rp, es, sc, torque_nm, c, m, z, mat)
            for c in cs for m in mus for z in (0.0, sc["pitch"])]


def run(settings):
    """Everything the case reports about the eccentric clamping screw."""
    rp = settings["rail_pin"]
    es = settings["eccentric_screw"]
    mat = {k: settings[k] for k in ("e_steel", "nu_steel")}
    need = rp["block_share_n"] / rp["pins_per_block"]
    _, grip = rail_pin.rail_screw_grip(rp, rp["mu"])
    res = {"settings": es, "sizes": {}}
    for name in es["screw_order"]:
        sc = es["screws"][name]
        g = geometry(rp, es, sc)
        size = {"geometry": g}
        if g["in_range"]:
            c_mid = (g["c_lo"] + g["c_hi"]) / 2
            size["sweep"] = {str(m): [evaluate(rp, es, sc, t, c_mid, m, 0.0, mat) for t in es["torques_nm"]]
                             for m in sorted({es["mu"], *es["mu_spread"]})}
            rows = corners(rp, es, sc, es["torque_design_nm"], mat)
            low = min(rows, key=lambda r: r["rail_force_n"])
            high = max(rows, key=lambda r: r["rail_force_n"])
            service = [with_force(r, rp, es, sc, r["rail_force_n"] + need, mat) for r in rows]
            size["design"] = {
                "nominal": evaluate(rp, es, sc, es["torque_design_nm"], c_mid, es["mu"], 0.0, mat),
                "lowest_force": low, "highest_force": high,
                "util_head_rail_service": max(r["util_head_rail"] for r in service),
                "util_bore_service": max(r["util_bore"] for r in service),
                "util_guide_service": max(r["util_guide"] for r in service),
                "lock_ratio_min": min(r["lock_ratio"] for r in rows),
                "pair_difference_n": high["rail_force_n"] - low["rail_force_n"],
                "drag_along_rail_max_n": max(r["drag_along_rail_n"] for r in rows),
            }
        res["sizes"][name] = size
    res["chosen_screw"] = es["screw"]
    res["system"] = {"pin_load_needed_n": need, "rail_screw_grip_n": grip}
    return res


def summary_values(res):
    """Numbers for outputs.json (criteria in case.toml)."""
    size = res["sizes"][res["chosen_screw"]]
    g, d = size["geometry"], size["design"]
    s = res["system"]
    return {
        "ecc_rail_force_nominal_n": round(d["nominal"]["rail_force_n"], 1),
        "ecc_rail_force_min_n": round(d["lowest_force"]["rail_force_n"], 1),
        "ecc_rail_force_max_n": round(d["highest_force"]["rail_force_n"], 1),
        "ecc_preload_min_to_need": round(d["lowest_force"]["rail_force_n"] / s["pin_load_needed_n"], 3),
        "ecc_util_head_rail_service": round(d["util_head_rail_service"], 4),
        "ecc_util_bore_service": round(d["util_bore_service"], 4),
        "ecc_util_guide_service": round(d["util_guide_service"], 4),
        "ecc_lock_ratio_min": round(d["lock_ratio_min"], 3),
        "ecc_pair_difference_to_rail_grip": round(d["pair_difference_n"] / s["rail_screw_grip_n"], 4),
        "ecc_block_clearance_mm": round(g["block_clearance"], 3),
        "ecc_contact_length_min_mm": round(g["contact_length_min"], 3),
        "ecc_thread_protrusion_mm": round(g["thread_protrusion"], 3),
    }


def check():
    """One point worked by hand: SLEC-M4-B, 0.5 N.m, face 3.3 mm from the axis, mu 0.125, head on the floor."""
    rp = {"rail_flat_lo": 0.85, "rail_flat_hi": 4.377, "line_yield_factor": 1.67, "rp02_base": 470.0}
    es = {"head_chamfer": 0.3, "rp02_screw": 940.0}
    sc = {"D1": 7.0, "L1": 3.0, "L2": 7.0, "L3": 5.0, "d": 4.5, "e": 0.4, "pitch": 0.7, "E": 3.15}
    mat = {"e_steel": 210000.0, "nu_steel": 0.3}
    r = evaluate(rp, es, sc, 0.5, 3.3, 0.125, 0.0, mat)
    # By hand: band 0.85 to 2.7 mm, so a = 1.775, L = 5.
    # q0 = (4 + 6 x 0.355) / 5 = 1.226; q1 = -12 x 4.275 / 125 = -0.41040; q(L) = -0.826;
    # zero at 2.98733; k = 0.5 x 1.226 x 2.98733 + 0.5 x 0.826 x 2.01267 = 2.66246.
    # cos = -0.5, sin = 0.86603: lever = 0.34641 + 0.41250 + 0.125 x 2.66246 x 2.25 = 1.50771 mm.
    # N = 500 / 1.50771 = 331.6 N.
    assert abs(r["contact_length_mm"] - 1.85) < 1e-9
    assert abs(r["lever_mm"] - 1.50771) < 1e-4, r["lever_mm"]
    assert abs(r["rail_force_n"] - 331.6) < 0.1, r["rail_force_n"]
    # Hertz: E* = 210000 / (2 x 0.91) = 115385; q = 331.6 / 1.85 = 179.3 N/mm;
    # p0 = sqrt(179.3 x 115385 / (pi x 3.5)) = 1372 MPa.
    assert abs(r["p_rail_mpa"] - 1372) < 2, r["p_rail_mpa"]
    print("eccentric_screw check: ok (N = %.1f N, p0 = %.0f MPa)" % (r["rail_force_n"], r["p_rail_mpa"]))


def main():
    here = Path(os.environ.get("DOQS_CASE_DIR", Path(__file__).resolve().parent))
    results = Path(os.environ.get("DOQS_RESULTS_DIR", here.parent.parent / "results" / here.name))
    case = tomllib.loads((here / "case.toml").read_text(encoding="utf-8"))
    res = run(case["settings"])
    values = summary_values(res)
    results.mkdir(parents=True, exist_ok=True)
    (results / "eccentric_screw.json").write_text(json.dumps({"values": values, "result": res}, indent=1) + "\n")
    print(json.dumps(values, indent=1))
    return values, res


if __name__ == "__main__":
    if "--check" in sys.argv:
        check()
    else:
        main()
