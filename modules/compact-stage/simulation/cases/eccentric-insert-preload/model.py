# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Analytical model of the eccentric countersunk insert joint.

A countersunk M4 screw goes through an insert in carriage-bottom into the
thread of a QEH15SA guide block. The 90 degree countersink of the insert is
off the insert axis by e. When the head seats, it centres the cone on the
screw axis, so the carriage moves by e. After the carriage reference shoulder
touches the block side (start gap s), the rest, delta = e - s, can only be
taken up by bending the screw and by squeezing the parts between the head and
the shoulder. That gives the sideways force on the shoulder and the bending
stress in the screw.

The same formulas are in the results page (preload_model.js). check_data.mjs
compares the two.

Units: N, mm, MPa, N*mm.
"""
import math

S45 = math.sin(math.radians(45.0))


def tightening(p, mu_g, mu_k):
    """Preload and torsion from the tightening torque (VDI 2230 form).

    The head bears on a 90 degree cone, so the normal force on the cone is
    F / sin(45 deg) and the head friction torque is larger than on a flat
    seat by 1 / sin(45 deg).
    """
    d_w = min(p["dk"], p["cs_d"])             # outer edge of the cone contact
    r_m = (d_w + p["hole_d"]) / 4             # mean friction radius on the cone
    thread = 0.16 * p["pitch"] + 0.58 * p["d2"] * mu_g
    head = r_m * mu_k / S45
    f_v = p["torque_nmm"] / (thread + head)
    m_g = f_v * thread
    m_k = f_v * head
    return f_v, m_g, m_k, r_m, d_w


def evaluate(p, delta, mu=None):
    """All checks for one residual eccentricity delta = e - s (mm)."""
    mu_g = mu if mu is not None else p["mu_g"]
    mu_k = mu if mu is not None else p["mu_k"]
    f_v, m_g, m_k, r_m, d_w = tightening(p, mu_g, mu_k)
    d_s = p["d_s"]
    a_s = math.pi * d_s ** 2 / 4
    i_s = math.pi * d_s ** 4 / 64
    w_b = math.pi * d_s ** 3 / 32
    w_t = math.pi * d_s ** 3 / 16
    e_s = p["e_steel"]

    # Lateral stiffness of the screw: a beam clamped in the block thread.
    # head_end "free": the head tilts in the cone (cantilever, k = 3 E I / L^3,
    # moment F L at the thread). "guided": the head stays square
    # (k = 12 E I / L^3, moment F L / 2 at both ends). The FE runs show which.
    l_b = p["l_bend"]
    guided = p.get("head_end", "free") == "guided"
    k_screw = (12 if guided else 3) * e_s * i_s / l_b ** 3
    k_eff = 1 / (1 / k_screw + 1 / p["k_struct"])
    d = max(delta, 0.0)
    f_lat = k_eff * d
    # The cone can push sideways only up to the wedge limit; above it the head
    # stays off-centre and the force does not rise further.
    wedge = f_v * (1 - mu_k) / (1 + mu_k)
    seated = f_lat <= wedge
    f_lat = min(f_lat, wedge)
    u_screw = f_lat / k_screw                 # head moves this far off the thread axis
    m_b = f_lat * l_b / (2 if guided else 1)  # largest moment, at the thread
    sig_ax = f_v / a_s
    sig_b = m_b / w_b
    tau = m_g / w_t
    rp = p["rp02_screw"]
    red_tight = math.sqrt((sig_ax + sig_b) ** 2 + 3 * tau ** 2)
    red_serv = math.sqrt((sig_ax + sig_b) ** 2 + 3 * (0.5 * tau) ** 2)

    # Pressure on the cone, full ring contact (projected area).
    a_cone = math.pi / 4 * (d_w ** 2 - p["hole_d"] ** 2)
    p_cone = f_v / a_cone

    # Insert: torque from the head friction against the friction torque under
    # the insert. Above 1 the insert turns with the screw unless it is locked.
    r_floor = (p["insert_d"] + p["hole_d"]) / 4
    insert_turn_ratio = m_k / (mu_k * f_v * r_floor)

    # Bearing of the insert on the counterbore wall: f_lat over the projected
    # wall area of the insert.
    p_bore = f_lat / (p["insert_d"] * p["insert_h"])

    # Shank against the carriage hole: the carriage hole moves e relative to
    # the screw axis; the head moves back u_screw.
    hole_gap = (p["hole_d"] - p["d"]) / 2 - (delta + p["s"]) + u_screw

    # Thread in the block: shear stress in the internal thread at the
    # preload and at the minimum breaking load of the countersunk screw.
    a_strip = math.pi * p["d"] * p["engage"] * p["strip_factor"]
    tau_strip_fv = f_v / a_strip
    tau_strip_break = p["f_break_10642"] / a_strip

    # Embedding (settling) after tightening.
    f_z = p["f_z_um"] / 1000.0
    l_k = p["clamp_len"]
    delta_screw = (l_k + 0.5 * p["d"] + 0.4 * p["d"]) / (e_s * a_s)
    d_out = d_w + l_k * 0.6
    a_sub = math.pi / 4 * (d_out ** 2 - p["hole_d"] ** 2)
    delta_part = l_k / (p["e_carriage"] * a_sub)
    loss_ax = f_z / (delta_screw + delta_part)
    # Sinking into the cone by f_head relieves the head sideways by about
    # f_head / sin(45 deg).
    f_head = p["f_z_head_um"] / 1000.0
    loss_lat = min(f_lat, k_eff * f_head / S45) if d > 0 else 0.0

    slip_cap = p["mu_t"] * (f_v - loss_ax) * p["screws_per_block"]
    return {
        "delta_mm": delta,
        "preload_n": f_v,
        "thread_torque_nmm": m_g,
        "head_torque_nmm": m_k,
        "k_screw_n_per_mm": k_screw,
        "k_eff_n_per_mm": k_eff,
        "lateral_n": f_lat,
        "seated": seated,
        "wedge_limit_n": wedge,
        "head_offset_mm": u_screw,
        "sigma_axial_mpa": sig_ax,
        "sigma_bending_mpa": sig_b,
        "tau_mpa": tau,
        "sigma_red_tightening_mpa": red_tight,
        "sigma_red_service_mpa": red_serv,
        "util_tightening": red_tight / rp,
        "util_service": red_serv / rp,
        "p_cone_mpa": p_cone,
        "insert_turn_ratio": insert_turn_ratio,
        "p_bore_mpa": p_bore,
        "hole_gap_mm": hole_gap,
        "tau_strip_preload_mpa": tau_strip_fv,
        "tau_strip_break_mpa": tau_strip_break,
        "preload_loss_n": loss_ax,
        "lateral_loss_n": loss_lat,
        "lateral_after_settling_n": max(f_lat - loss_lat, 0.0),
        "slip_capacity_n": slip_cap,
    }


def delta_limit(p, key="util_tightening", limit=1.0, mu=None):
    """Largest delta with the screw utilisation at or below the limit."""
    lo, hi = 0.0, 1.0
    if evaluate(p, 0.0, mu)[key] > limit:
        return 0.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if evaluate(p, mid, mu)[key] <= limit:
            lo = mid
        else:
            hi = mid
    return lo


def with_geometry(p, floor, insert_h=None):
    """Copy of p for another floor thickness under the insert."""
    q = dict(p)
    q["floor"] = floor
    if insert_h is not None:
        q["insert_h"] = insert_h
    derive(q)
    return q


def derive(p):
    """Lengths that follow from the geometry. Same rules as the FE model."""
    cone_depth = (p["cs_d"] - p["hole_d"]) / 2
    under_cone = p["insert_h"] - cone_depth             # insert below the cone
    p["clamp_len"] = p["floor"] + under_cone + cone_depth / 2
    # Bending length: from the effective clamp point in the thread to the
    # middle of the cone contact.
    p["l_bend"] = p["floor"] + under_cone + cone_depth / 2 + p["thread_clamp_depth"]
    p["torque_nmm"] = p["torque_nm"] * 1000.0
    return p
