# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""The wiper against the strip, from the strip response and the wiper curve.

The strip response (strip_fe.py, mode 'response') holds, for the strip laid in
the carriage:
- z0: the strip top height before the wiper, at every node near the carriage end;
- for each load patch k (a row in x, a band in y): the push-down field g_k for a
  line load of 1 N/mm on that patch.

The wiper section model (wiper_fe.py) gives the line force F(c) for a press-in c,
and where along x the wiper touches.

For each band k across the width, the wiper force per mm p_k must equal
F(c_k), with c_k = (strip top under the wiper, with the push-down of all bands)
- (wiper bottom). This is solved with a damped Newton method. The strip
response is linear in the loads (checked against the full run with springs,
strip_fe.py mode 'full').
"""
import numpy as np


def interp_curve(c, cs, fs):
    """Force per mm for press-in c (0 below contact, linear beyond the table end)."""
    cs = np.asarray(cs, float)
    fs = np.asarray(fs, float)
    c = np.asarray(c, float)
    f = np.interp(c, cs, fs)
    slope = (fs[-1] - fs[-2]) / (cs[-1] - cs[-2])
    f = np.where(c > cs[-1], fs[-1] + slope * (c - cs[-1]), f)
    return np.where(c <= 0.0, 0.0, f)


def slope_curve(c, cs, fs, h=1e-4):
    return (interp_curve(c + h, cs, fs) - interp_curve(c - h, cs, fs)) / (2 * h)


def row_weights(rows, x0, x1):
    """Share of a contact from x0 to x1 that each load row carries: each row
    stands for the band halfway to its neighbours."""
    rows = np.asarray(rows, float)
    edges = np.concatenate([[-np.inf], 0.5 * (rows[1:] + rows[:-1]), [np.inf]])
    if x1 - x0 < 1e-9:
        w = np.zeros(len(rows))
        w[int(np.argmin(abs(rows - x0)))] = 1.0
        return w
    w = np.array([max(0.0, min(x1, edges[i + 1]) - max(x0, edges[i])) for i in range(len(rows))])
    return w / w.sum()


def solve(resp, curve_c, curve_f, press, x_contact, tol=1e-7, iters=100):
    """Wiper force per band and the push-down.

    resp: {'rows': [X], 'bands': [(y0, y1)], 'z0': array (n_rows, n_bands) strip top
           under each row and band before the wiper, 'G': array (n_rows, n_bands,
           n_rows, n_bands) push-down (negative = down) at (row, band) for 1 N/mm on (row, band)}
    curve_c, curve_f: wiper line force against press-in (mm, N/mm).
    press: how far the free wiper bottom reaches below z 40 (mm).
    x_contact: (x0, x1), where the wiper touches along x, in the carriage frame.
    """
    rows = resp["rows"]
    wr = row_weights(rows, *x_contact)
    z0 = np.asarray(resp["z0"])
    G = np.asarray(resp["G"])
    nb = z0.shape[1]
    # band-to-band influence for a wiper that loads its rows with weights wr and is
    # pressed by the weighted strip height under the same rows
    A = np.einsum("r,rbsk,s->bk", wr, G, wr)
    zb = wr @ z0
    base = zb - (40.0 - press)          # press-in on the strip before it moves
    p = interp_curve(base, curve_c, curve_f)
    for _ in range(iters):
        c = base + A @ p
        r = p - interp_curve(c, curve_c, curve_f)
        if np.max(np.abs(r)) < tol:
            break
        J = np.eye(nb) - slope_curve(c, curve_c, curve_f)[:, None] * A
        dp = np.linalg.solve(J, -r)
        # keep the force from going below zero
        step = 1.0
        while np.any(p + step * dp < -1e-12) and step > 1e-3:
            step *= 0.5
        p = np.maximum(p + step * dp, 0.0)
    else:
        raise RuntimeError("the wiper and the strip did not converge")
    c = base + A @ p
    return {"p": p, "press_local": c, "press_before": base, "row_weights": wr,
            "push_bands": A @ p}


def field(resp_fields, wr, p):
    """Push-down field (all output nodes) for band forces p and row weights wr.
    resp_fields: array (n_rows, n_bands, ...), the field for 1 N/mm on each patch."""
    return np.einsum("r,rb...,b->...", wr, np.asarray(resp_fields), p)
