# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Hand model of a cylinder pin that holds an SSR15X rail sideways.

A 3 mm pin lies on the base floor against the flat side of the rail foot. The
90 degree cone of an ISO 10642 countersunk screw presses the pin against the
rail. Two layouts:

- A (sketch of 2026-12-07): the head stands on the floor and touches only the
  pin. The pin pushes the head up and sideways off the screw axis, so the
  screw bends at the floor.
- B (THK needle roller layout): the head sits in a countersink cut in a base
  land on the far side of the screw. The cone presses the pin on one side and
  the countersink wall on the other side. The side forces cancel and the screw
  is pulled almost straight.

Section across the rail: y from the rail side face (away from the rail), z up
from the base floor. Units: N, mm, MPa, N*mm.

    python3 rail_pin.py           # print the result, write rail_pin.json and the page data
    python3 rail_pin.py --check   # check one point worked by hand
"""
import json
import math
import os
import sys
import tomllib
from pathlib import Path

S45 = math.sin(math.radians(45.0))
SQ2 = math.sqrt(2.0)


def e_star(e1, nu1, e2, nu2):
    """Contact modulus 1/E* = (1 - nu1^2)/E1 + (1 - nu2^2)/E2 (Hertz)."""
    return 1.0 / ((1 - nu1 ** 2) / e1 + (1 - nu2 ** 2) / e2)


def hertz_line(q, r, es):
    """Peak pressure of a cylinder of radius r on a flat, q = force per length."""
    return math.sqrt(q * es / (math.pi * r))


def hertz_point(n, r1, r2, es):
    """Peak pressure of two cylinders crossed at 90 degrees (radii r1, r2).

    Equivalent sphere radius sqrt(r1 r2): an approximation for the
    elliptical contact, good enough to compare with the yield limit.
    """
    re = math.sqrt(r1 * r2)
    return (6 * n * es ** 2 / (math.pi ** 3 * re ** 2)) ** (1 / 3)


def geometry(rp, sc, layout):
    """Where the pin, the cone and the head sit, and what they hit."""
    r = rp["pin_d"] / 2
    yc, zc = r, r                       # pin on the floor, against the rail
    z_rail = zc                         # pin touches the rail at its centre height
    y_p = yc + r / SQ2                  # pin touches the 45 degree cone here
    z_p = zc + r / SQ2
    if layout == "A":
        z_b = 0.0                       # cone tip end (shank diameter) at the floor
    else:
        z_b = rp["head_top_max"] - sc["k"]   # head top flush with the land
    z_t = z_b + sc["k"]
    # The cone generatrix on the pin side: y + z = a - d/2 + z_b; tangent to the pin.
    a = yc + zc + r * SQ2 + sc["d"] / 2 - z_b
    rho_p = sc["d"] / 2 + z_p - z_b     # cone radius at the pin contact
    y_out = a + sc["dk"] / 2            # head edge away from the rail
    g = {
        "layout": layout, "pin_r": r, "z_rail": z_rail, "y_p": y_p, "z_p": z_p,
        "z_b": z_b, "z_top": z_t, "axis_y": a, "rho_p": rho_p, "head_edge_y": y_out,
        "block_clearance": rp["block_gap"] - z_t,
        "contact_on_rail_flat": rp["rail_flat_lo"] <= z_rail <= rp["rail_flat_hi"],
        "contact_on_cone": z_b <= z_p <= z_t,
        "head_below_limit": z_t <= rp["head_top_max"] + 1e-9,
        "fits_inner_side": y_out <= rp["inner_gap"],
        # A: the head stands free on the floor and must clear the base wall.
        # B: the head is sunk in the land, which may be the foot of the wall.
        "fits_outer_side": (y_out <= rp["wall_gap"]) if layout == "A" else True,
    }
    if layout == "B":
        z_c = z_b + sc["k"] / 2         # middle of the countersink contact band
        g["z_cs"] = z_c
        g["rho_cs"] = sc["d"] / 2 + z_c - z_b
        g["lever"] = z_p - z_c          # same cone: rho_p - rho_c = z_p - z_c
    g["fits"] = all(g[k] for k in ("contact_on_rail_flat", "contact_on_cone",
                                   "head_below_limit", "fits_inner_side"))
    return g


def evaluate(rp, sc, layout, torque_nm, mu=None, mat=None):
    """Forces, stresses and contact pressures for one tightening torque."""
    mu = rp["mu"] if mu is None else mu
    g = geometry(rp, sc, layout)
    mat = mat or {}
    e_s, nu_s = mat.get("e_steel", 210000.0), mat.get("nu_steel", 0.3)
    rp_screw = mat.get("rp02_screw", 1100.0)

    # Share of the axial force that the pin takes. B: the countersink contact
    # spreads over +-phi, so its side force per unit of vertical force is
    # f = sin(phi) / phi of the pin's. Side forces in balance: V_p = f V_c.
    if layout == "A":
        share = 1.0
        rho_h = g["rho_p"]
    else:
        phi = math.radians(rp["phi_cs_deg"])
        f = math.sin(phi) / phi
        share = f / (1 + f)
        rho_h = share * g["rho_p"] + (1 - share) * g["rho_cs"]

    # Preload from the torque, VDI 2230 form. The head friction acts on 45
    # degree cone contacts, so it is larger than on a flat seat by 1 / sin 45.
    thread = 0.16 * sc["pitch"] + 0.58 * sc["d2"] * mu
    head = rho_h * mu / S45
    t = torque_nm * 1000.0
    f_v = t / (thread + head)
    m_g = f_v * thread

    v_p = share * f_v                       # vertical force on the pin
    wedge = (1 - mu) / (1 + mu)             # side / vertical on a 45 degree cone, head sliding down
    h = v_p * wedge                         # side force on the rail, upper value
    h_low = max(v_p * (wedge - rp["mu_floor"]), 0.0)   # if the pin also slides on the floor
    n_p = v_p / (S45 * (1 + mu))            # normal force on the cone at the pin

    # Bending moment in the screw at the floor (or at the cone end in B).
    if layout == "A":
        m_b = f_v * g["rho_p"] + h * g["z_p"]
    else:
        m_b = (v_p + h) * abs(g["lever"])
    d_s = sc["d_s"]
    a_s = math.pi * d_s ** 2 / 4
    w_b = math.pi * d_s ** 3 / 32
    w_t = 2 * w_b
    sig_ax = f_v / a_s
    sig_b = m_b / w_b
    tau = m_g / w_t
    red = math.sqrt((sig_ax + sig_b) ** 2 + 3 * tau ** 2)

    # Contacts
    es_ss = e_star(e_s, nu_s, e_s, nu_s)
    es_sa = e_star(e_s, nu_s, rp["e_base"], rp["nu_base"])
    r = g["pin_r"]
    p_rail = hertz_line(h / rp["pin_l"], r, es_ss)
    p_floor = hertz_line(v_p / rp["pin_l"], r, es_sa)
    p_head = hertz_point(n_p, r, g["rho_p"] / S45, es_ss)
    out = {
        "torque_nm": torque_nm, "mu": mu, "preload_n": f_v, "pin_share": share,
        "pin_vertical_n": v_p, "rail_force_n": h, "rail_force_low_n": h_low,
        "cone_normal_n": n_p, "bending_nmm": m_b,
        "sigma_axial_mpa": sig_ax, "sigma_bending_mpa": sig_b, "tau_mpa": tau,
        "util_screw": red / rp_screw,
        "p_rail_mpa": p_rail, "p_floor_mpa": p_floor, "p_head_mpa": p_head,
        "util_floor": p_floor / (rp["line_yield_factor"] * rp["rp02_base"]),
        "util_head": p_head / (rp["point_yield_factor"] * rp["rp02_head"]),
        # The pin itself: a DIN 7 / ISO 2338 pin is not hardened, so it can
        # dent before the rail or the head. Without rp02_pin, the pin is taken
        # as hard as the head.
        "util_pin_rail": p_rail / (rp["line_yield_factor"] * rp.get("rp02_pin", rp["rp02_head"])),
        "util_pin_head": p_head / (rp["point_yield_factor"]
                                   * min(rp["rp02_head"], rp.get("rp02_pin", rp["rp02_head"]))),
        # The rail pushes the pin back: the pin must lift the head up the cone
        # against the screw force and the cone friction.
        "hold_n": f_v * (1 + mu) / (1 - mu),
    }
    if layout == "B":
        phi = math.radians(rp["phi_cs_deg"])
        v_c = f_v - v_p
        a_proj = (2 * phi) / (2 * math.pi) * math.pi / 4 * (sc["dk"] ** 2 - sc["d"] ** 2)
        out["p_countersink_mpa"] = v_c / a_proj
        out["util_countersink"] = out["p_countersink_mpa"] / rp["rp02_base"]
    return out


def torque_limit(rp, sc, layout, key, mu=None, mat=None):
    """Largest torque with evaluate(...)[key] <= 1."""
    lo, hi = 0.0, 50.0
    if evaluate(rp, sc, layout, hi, mu, mat)[key] <= 1:
        return hi
    for _ in range(60):
        mid = (lo + hi) / 2
        if evaluate(rp, sc, layout, mid, mu, mat)[key] <= 1:
            lo = mid
        else:
            hi = mid
    return lo


def rail_screw_grip(rp, mu):
    """Sideways grip of one M4 rail screw (ISO 4762 head, flat seat), VDI 2230 form."""
    p, d2 = 0.7, 3.545
    f = rp["rail_screw_torque_nm"] * 1000 / (0.16 * p + 0.58 * d2 * mu + rp["rail_screw_dkm"] / 2 * mu)
    return f, mu * f


def run(settings, block_grip_n):
    """Everything the case reports about the rail pins."""
    rp = settings["rail_pin"]
    mat = {k: settings[k] for k in ("e_steel", "nu_steel", "rp02_screw")}
    screws = rp["screws"]
    res = {"settings": rp, "layouts": {}}
    for name in rp["screw_order"]:
        sc = screws[name]
        for lay in ("A", "B"):
            g = geometry(rp, sc, lay)
            sweep = {str(m): [evaluate(rp, sc, lay, t, m, mat) for t in rp["torques_nm"]]
                     for m in [rp["mu"]] + list(rp["mu_spread"])}
            lims = {k: torque_limit(rp, sc, lay, k, None, mat)
                    for k in ("util_screw", "util_floor", "util_head", "util_pin_rail", "util_pin_head")}
            if lay == "B":
                lims["util_countersink"] = torque_limit(rp, sc, lay, "util_countersink", None, mat)
            res["layouts"][f"{name}-{lay}"] = {
                "screw": name, "layout": lay, "geometry": g, "sweep": sweep,
                "torque_limits_nm": lims,
                "design": evaluate(rp, sc, lay, rp["torque_design_nm"], None, mat),
            }
    # The screw size to use: the first in screw_order whose layout B fits.
    chosen = next(n for n in rp["screw_order"] if res["layouts"][f"{n}-B"]["geometry"]["fits"])
    res["chosen_screw"] = chosen
    sc = screws[chosen]
    td = rp["torque_design_nm"]
    lo = evaluate(rp, sc, "B", td, rp["mu_spread"][1], mat)    # high friction: less force
    hi = evaluate(rp, sc, "B", td, rp["mu_spread"][0], mat)
    f_rail, grip = rail_screw_grip(rp, rp["mu"])
    need = rp["block_share_n"] / rp["pins_per_block"]
    res["system"] = {
        "pin_load_needed_n": need,
        "hold_design_n": evaluate(rp, sc, "B", td, None, mat)["hold_n"],
        "hold_high_friction_case_n": lo["hold_n"],
        "pair_difference_n": hi["rail_force_n"] - lo["rail_force_n"],
        "rail_screw_preload_n": f_rail,
        "rail_screw_grip_n": grip,
        "block_grip_n": block_grip_n,
        "block_slip_safety": block_grip_n / rp["block_share_n"],
        "vdi_slip_factor": rp["vdi_slip_factor"],
    }
    return res


def summary_values(res):
    """Numbers for outputs.json (criteria in case.toml)."""
    c = res["chosen_screw"]
    b = res["layouts"][f"{c}-B"]
    a = res["layouts"][f"{c}-A"]
    s = res["system"]
    return {
        "pin_b_rail_force_design_n": round(b["design"]["rail_force_n"], 1),
        "pin_b_util_screw_design": round(b["design"]["util_screw"], 4),
        "pin_b_util_floor_design": round(b["design"]["util_floor"], 4),
        "pin_b_util_pin_head_design": round(b["design"]["util_pin_head"], 4),
        "pin_b_util_pin_rail_design": round(b["design"]["util_pin_rail"], 4),
        "pin_b_block_clearance_mm": round(b["geometry"]["block_clearance"], 3),
        "pin_a_torque_limit_screw_nm": round(a["torque_limits_nm"]["util_screw"], 3),
        "pin_b_torque_limit_screw_nm": round(b["torque_limits_nm"]["util_screw"], 3),
        "pin_hold_to_need": round(s["hold_high_friction_case_n"] / s["pin_load_needed_n"], 3),
        "pin_pair_difference_to_rail_grip": round(s["pair_difference_n"] / s["rail_screw_grip_n"], 4),
        "block_slip_safety": round(s["block_slip_safety"], 3),
    }


def block_grip(settings):
    """Sideways grip of one guide block on carriage-bottom after settling.

    Two ISO 4762 M4 12.9 screws at 5 N.m (HIWIN Table 5.4), flat head, VDI
    2230 form; the settling loss is the share found by the insert model.
    """
    p, d2, mu = 0.7, 3.545, settings["mu_g"]
    dkm = (7.0 + settings["hole_d"]) / 2
    f = settings["torque_nm"] * 1000 / (0.16 * p + 0.58 * d2 * mu + dkm / 2 * mu)
    loss_share = 1066.8 / 5374.7    # model.py, settling over preload (run of 2026-12-03)
    return settings["screws_per_block"] * settings["mu_t"] * f * (1 - loss_share)


def check():
    """One point worked by hand: M5, layout B, 1.0 N.m, mu 0.125."""
    rp = {"pin_d": 3.0, "pin_l": 10.0, "rail_flat_lo": 0.7, "rail_flat_hi": 2.5, "block_gap": 4.0,
          "head_top_max": 3.5, "inner_gap": 18.5, "wall_gap": 11.5, "phi_cs_deg": 60.0, "mu": 0.125,
          "mu_floor": 0.125, "e_base": 72000.0, "nu_base": 0.33, "rp02_base": 470.0, "rp02_head": 1100.0,
          "line_yield_factor": 1.67, "point_yield_factor": 1.60}
    sc = {"d": 5.0, "pitch": 0.8, "d2": 4.480, "d_s": 4.250, "dk": 10.0, "k": 3.1}
    g = geometry(rp, sc, "B")
    # By hand: z_b = 3.5 - 3.1 = 0.4; z_p = 1.5 + 1.0607 = 2.5607; a = 1.5 + 1.5 + 2.1213 + 2.5 - 0.4
    assert abs(g["z_b"] - 0.4) < 1e-9 and abs(g["z_p"] - 2.56066) < 1e-4
    assert abs(g["axis_y"] - 7.22132) < 1e-4
    r = evaluate(rp, sc, "B", 1.0)
    # By hand: f = sin60 / (pi/3) = 0.82699, share = 0.45265; rho_p = 2.5 + 2.1607 = 4.6607,
    # rho_c = 2.5 + 1.55 = 4.05, rho_h = 4.3264; thread = 0.128 + 0.3248 = 0.4528;
    # head = 4.3264 x 0.125 / 0.70711 = 0.76481; F = 1000 / 1.21761 = 821.3 N;
    # V_p = 371.8 N; H = 371.8 x 0.875 / 1.125 = 289.2 N.
    assert abs(r["preload_n"] - 821.3) < 0.5, r["preload_n"]
    assert abs(r["rail_force_n"] - 289.2) < 0.5, r["rail_force_n"]
    print("rail_pin check: ok (F = %.1f N, H = %.1f N)" % (r["preload_n"], r["rail_force_n"]))


def main():
    here = Path(os.environ.get("DOQS_CASE_DIR", Path(__file__).resolve().parent))
    results = Path(os.environ.get("DOQS_RESULTS_DIR", here.parent.parent / "results" / here.name))
    page = here.parents[4] / "simulation" / "cases" / "eccentric-insert-preload-results"
    case = tomllib.loads((here / "case.toml").read_text(encoding="utf-8"))
    s = case["settings"]
    res = run(s, block_grip(s))
    values = summary_values(res)
    results.mkdir(parents=True, exist_ok=True)
    (results / "rail_pin.json").write_text(json.dumps({"values": values, "result": res}, indent=1) + "\n")
    head = "// Made by modules/compact-stage/simulation/cases/eccentric-insert-preload/rail_pin.py. Do not edit.\n"
    if page.is_dir():
        (page / "pin_data.js").write_text(head + "window.PIN_DATA = " + json.dumps(
            {"values": values, "result": res}, separators=(",", ":")) + ";\n")
    print(json.dumps(values, indent=1))
    return values, res


if __name__ == "__main__":
    if "--check" in sys.argv:
        check()
    else:
        main()
