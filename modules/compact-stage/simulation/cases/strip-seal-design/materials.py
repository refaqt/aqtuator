# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Material cards for CalculiX, from the material entries in case.toml.

Kinds:
- "elastic": E (MPa), nu. Steel, brass, the strip.
- "rubber": a neo-Hooke solid. E from E (MPa) or from shore_a with the Gent
  formula, nu close to 0.5. NBR, PU.
- "felt": a Hyperfoam solid (N = 1, written as N = 2 with mu2 = 0), fitted to a compression table of nominal
  strain and nominal stress (kPa). Felt has almost no side bulge, so nu ~ 0.
"""
import math

import numpy as np


def gent_modulus(shore_a):
    """Young's modulus (MPa) from the Shore A hardness: A. N. Gent, Trans. Inst.
    Rubber Ind. 34 (1958). Valid for about 40 to 90 Shore A. An estimate only."""
    s = float(shore_a)
    return 0.0981 * (56.0 + 7.62336 * s) / (0.137505 * (254.0 - 2.54 * s))


def youngs(mat):
    if "E" in mat:
        return float(mat["E"])
    if "shore_a" in mat:
        return gent_modulus(mat["shore_a"])
    if mat.get("kind") == "felt":
        mu, _ = fit_hyperfoam(mat["strain"], mat["stress_kpa"])
        return 2.0 * mu
    raise ValueError(f"material {mat.get('name')}: give E, shore_a or a felt table")


def foam_stress(lam, mu, alpha):
    """Nominal stress (MPa) of Hyperfoam N = 1, beta = 0, in confined uniaxial
    compression: (2 mu / alpha) (lam^(alpha - 1) - 1 / lam). Negative in compression."""
    return 2.0 * mu / alpha * (lam ** (alpha - 1.0) - 1.0 / lam)


def fit_hyperfoam(strain, stress_kpa):
    """mu (MPa) and alpha for the felt table (compression strain > 0, stress > 0).
    Least squares on the stress, by a scan over alpha (mu is then linear)."""
    eps = np.asarray(strain, float)
    sig = -np.asarray(stress_kpa, float) / 1000.0
    lam = 1.0 - eps
    best = None
    for alpha in np.concatenate([np.linspace(-20.0, -0.1, 1991), np.linspace(0.1, 40.0, 3991)]):
        g = 2.0 / alpha * (lam ** (alpha - 1.0) - 1.0 / lam)
        mu = float(np.dot(g, sig) / np.dot(g, g)) if np.dot(g, g) > 0 else 0.0
        # the form 2 mu / alpha^2 (as Abaqus and CalculiX) needs mu > 0; alpha may be negative
        if mu <= 0:
            continue
        err = float(np.sum((mu * g - sig) ** 2))
        if best is None or err < best[0]:
            best = (err, mu, float(alpha))
    if best is None:
        raise ValueError("felt table: could not fit a Hyperfoam material")
    return best[1], best[2]


def card(name, mat, a):
    """Write *MATERIAL for mat with the writer a(line)."""
    kind = mat.get("kind", "elastic")
    a(f"*MATERIAL, NAME={name}")
    if kind == "elastic":
        a("*ELASTIC")
        a(f"{float(mat['E']):.6g}, {float(mat.get('nu', 0.3)):.6g}")
    elif kind == "rubber":
        E = youngs(mat)
        nu = float(mat.get("nu", 0.49))
        c10 = E / (4.0 * (1.0 + nu))
        K = E / (3.0 * (1.0 - 2.0 * nu))
        a("*HYPERELASTIC, NEO HOOKE")
        a(f"{c10:.6g}, {2.0 / K:.6g}")
    elif kind == "felt":
        mu, alpha = fit_hyperfoam(mat["strain"], mat["stress_kpa"])
        nu = float(mat.get("nu", 0.01))
        # The N = 1 law, written as N = 2 with a second term of zero (mu2 = 0): the same
        # material. CalculiX 2.22 and 2.23 for Windows (FreeCAD 1.1 and 26.3) stop on
        # *HYPERFOAM, N=1 at the first solve ("matrix found to be singular", even for one
        # cube element); N = 2 runs there and gives the exact N = 1 answer. CalculiX 2.24 on
        # Linux runs both, with the same curves.
        a("*HYPERFOAM, N=2")
        a(f"{mu:.6g}, {alpha:.6g}, 0.0, {alpha:.6g}, {nu:.6g}, {nu:.6g}")
    else:
        raise ValueError(f"material {name}: unknown kind '{kind}'")


def describe(mat):
    """One line for the report."""
    kind = mat.get("kind", "elastic")
    if kind == "felt":
        mu, alpha = fit_hyperfoam(mat["strain"], mat["stress_kpa"])
        return f"felt, Hyperfoam mu {mu * 1000:.1f} kPa, alpha {alpha:.2f} (small-strain E {2 * mu * 1000:.0f} kPa)"
    if kind == "rubber":
        src = f"{mat['shore_a']} Shore A (Gent)" if "shore_a" in mat and "E" not in mat else "E given"
        return f"rubber, neo-Hooke, E {youngs(mat):.2f} MPa from {src}"
    return f"elastic, E {float(mat['E']):.0f} MPa"


def check_gent():
    """Gent at 70 Shore A is about 5.5 MPa (Gent 1958, as used in the log of 2026-12-08)."""
    return math.isclose(gent_modulus(70), 5.52, rel_tol=0.02)
