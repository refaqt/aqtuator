# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Fatigue of the seal strip: rainflow counting, Goodman mean-stress correction and a
Basquin line. The same rules as legacy/strip-seal-designer/strip_model.js
(stressAndLife) and legacy/strip-seal-fatigue/strip_seal_fatigue.py, moved to Python.

One crossing is one pass of the carriage over one point of the strip: the point sees the
whole stress profile along the travel once.
"""
import math

# Strength data. Sources: see case.toml [settings.materials.*] and the legacy README
# of strip-seal-fatigue. sigma_w: reverse bending limit at 2e6 cycles, 50 % survival.
MATERIALS = {
    "301": {"Rm": 2050.0, "Rp02": 1975.0,
            # measured at 0.25 mm (775 MPa) and 0.50 mm (630 MPa); a power law between them
            "sigma_w": lambda t: 775.0 * (0.25 / t) ** 0.299, "measured_t": (0.25, 0.50)},
    "304": {"Rm": 1300.0, "Rp02": 760.0,
            # no maker publishes a limit for 304 strip: the low end of 0.32 to 0.48 Rm
            "sigma_w": lambda t: 0.32 * 1300.0, "measured_t": None},
}


def turning_points(series):
    pts = [series[0]]
    for v in series[1:]:
        if v != pts[-1]:
            pts.append(v)
    if len(pts) < 3:
        return pts
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        if (pts[i] - pts[i - 1]) * (pts[i + 1] - pts[i]) < 0:
            out.append(pts[i])
    out.append(pts[-1])
    return out


def rainflow(series):
    """Three-point rainflow, ASTM E1049. Returns (range, mean, count) tuples."""
    stack, cycles = [], []
    for p in turning_points(series):
        stack.append(p)
        while len(stack) >= 3:
            r_old = abs(stack[-2] - stack[-3])
            r_new = abs(stack[-1] - stack[-2])
            if r_new < r_old:
                break
            cycles.append((r_old, (stack[-3] + stack[-2]) / 2, 1.0))
            del stack[-3:-1]
    for i in range(len(stack) - 1):
        cycles.append((abs(stack[i + 1] - stack[i]), (stack[i] + stack[i + 1]) / 2, 0.5))
    return cycles


def cycles_to_failure(sar, sw, Rm):
    if sar <= sw:
        return math.inf
    s1 = 0.9 * Rm
    slope = math.log10(sw / s1) / math.log10(2e6 / 1e3)
    return 1e3 * (sar / s1) ** (1 / slope)


def pass_cycles(history):
    """The cycles of one pass: count 5 passes and 4 passes and take the difference, so the
    loose ends of the count cancel."""
    hist = turning_points([round(float(v), 1) for v in history])

    def count(r):
        out = {}
        for rng, mean, cnt in rainflow(hist * r):
            key = (round(rng / 2, 1), round(mean, 1))
            out[key] = out.get(key, 0.0) + cnt
        return out
    more, less = count(5), count(4)
    cyc = [(amp, mean, n - less.get((amp, mean), 0.0)) for (amp, mean), n in more.items()]
    return sorted([c for c in cyc if c[2] > 1e-9], reverse=True)


def assess(history, material, t):
    """Fatigue of one point for its stress history over one pass (MPa, the pull included).
    Returns the worst Goodman amplitude, the limit, the passes to failure (inf: no limit)."""
    m = MATERIALS[material]
    sw = m["sigma_w"](t)
    peak = max(abs(float(v)) for v in history)
    dmg, sar_max, main = 0.0, 0.0, (0.0, 0.0)
    for amp, mean, n in pass_cycles(history):
        if mean >= m["Rm"]:
            return {"sar": math.inf, "sigma_w": sw, "life": 0.0, "peak": peak, "amp": amp, "mean": mean}
        sar = amp / (1 - mean / m["Rm"]) if mean > 0 else amp
        if sar > sar_max:
            sar_max, main = sar, (amp, mean)
        nf = cycles_to_failure(sar, sw, m["Rm"])
        if nf != math.inf:
            dmg += n / nf
    life = 0.0 if peak >= m["Rp02"] else (math.inf if dmg == 0 else 1 / dmg)
    return {"sar": sar_max, "sigma_w": sw, "life": life, "peak": peak, "amp": main[0], "mean": main[1]}
