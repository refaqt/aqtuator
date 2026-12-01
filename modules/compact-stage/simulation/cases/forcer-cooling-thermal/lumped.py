# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Simple heat network of the compact stage: coil, carriage, base, water.

A fast first check, before the full model (run_thermal.py). It runs in
seconds with plain Python and numpy, without FreeCAD. From the repository
root:

    python modules/compact-stage/simulation/cases/forcer-cooling-thermal/lumped.py
    python modules/compact-stage/simulation/cases/forcer-cooling-thermal/lumped.py --scenario pump-weak
    python modules/compact-stage/simulation/cases/forcer-cooling-thermal/lumped.py --check

Three nodes, each at one temperature:

- coil: the hottest point of the forcer. Copper loss 1.5 R(T) I^2 enters here.
- carriage: carriage-bottom, carriage-top, the guide blocks, the printed
  cooling block and the mounting face of the forcer.
- base: base, rails and magnet track.

Heat paths:

- coil -> carriage: R_cf (fitted, close to the data sheet 0.87 K/W);
- coil -> base: G_coil_base (fitted; the forcer bottom across the air gap to
  the magnet track);
- carriage -> water: Q = eps m c (T_carriage - T_in), eps = 1 - exp(-UA / m c),
  1/UA = 1/(h A wetted) + R_wall. No flow: no heat into the water;
- carriage -> base: G_cb (fitted; guide blocks and the air gap over the track);
- base -> table: the contact on the strips (h_table A_table, with a spreading
  resistance R_s in series, fitted) and the 0.5 mm air gap in the middle;
- carriage and base -> air: still-air convection that grows with
  (dT / dT_ref)^0.25, plus radiation.

The unknown values (R_cf, G_coil_base, R_wall, G_cb, R_s, the air film) are
fitted to two cases of the full model: its main case (water flows,
results/forcer-cooling-thermal/thermal.json) and a case with no flow
(fit_no_flow in scenarios.toml). Fitted to the cooled case alone, the network
put the heat on the wrong paths and was about 30 K too cool without water.
--check then compares the network with every case of the full model that
was not used for the fit.

Inputs: case.toml (every value with its source) and scenarios.toml (what each
scenario changes). Output: results/forcer-cooling-thermal/scenarios/lumped.json.
"""

import argparse
import json
import math
import os
import sys
import tomllib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.dirname(os.path.dirname(HERE))
RESULTS = os.path.join(SIM, "results", "forcer-cooling-thermal")
sys.path.insert(0, HERE)
import hydraulics  # noqa: E402

SIGMA = 5.670e-8
LPM = 1e-3 / 60.0


def load_inputs():
    with open(os.path.join(HERE, "case.toml"), "rb") as f:
        cfg = tomllib.load(f)
    with open(os.path.join(HERE, "scenarios.toml"), "rb") as f:
        scn = tomllib.load(f)
    with open(os.path.join(RESULTS, "thermal.json")) as f:
        full = json.load(f)
    return cfg, scn, full


# ---------------------------------------------------------------------------
# Network
# ---------------------------------------------------------------------------

CARRIAGE = ("carriage_bottom", "carriage_top", "cooling_block", "block_1", "block_2", "block_3", "block_4")
BASE = ("base", "rail_1", "rail_2", "track")


class Network:
    def __init__(self, cfg, full):
        self.cfg = cfg
        fa = full["face_area_mm2"]
        self.A_air_c = sum(fa[b]["air"] for b in CARRIAGE) * 1e-6          # m2
        self.A_air_b = sum(fa[b]["air"] for b in BASE) * 1e-6
        self.A_table = fa["base"]["table"] * 1e-6
        self.A_table_gap = fa["base"]["table_gap"] * 1e-6
        self.A_wet = {k: v * 1e-6 for k, v in full["wetted_area_mm2"].items()}
        self.G_gap = cfg["air"]["k"] / (cfg["contact"]["table_gap"] * 1e-3) * self.A_table_gap
        lu = cfg["lumped"]
        mats = cfg["materials"]
        vol = lu["volume_mm3"]
        # heat capacities, J/K
        self.C_coil = cfg["motor"]["mass"] * cfg["motor"]["c_specific"]
        self.C_carr = sum(vol[b] * 1e-9 * mats[lu["material"][b]]["rho"] * mats[lu["material"][b]]["c"]
                          for b in CARRIAGE)
        self.C_base = sum(vol[b] * 1e-9 * mats[lu["material"][b]]["rho"] * mats[lu["material"][b]]["c"]
                          for b in BASE)
        self.dT_ref = 5.0       # K, reset by fit()
        self.fitted = {}

    # -- inputs of one case ---------------------------------------------------
    def case(self, flow, **kw):
        cfg = self.cfg
        c = {"flow": flow, "t_in": cfg["water"]["t_in"], "t_air": cfg["air"]["t_air"],
             "current": cfg["motor"]["current"], "table": cfg["contact"]["table"],
             "emissivity": cfg["air"]["emissivity_bare"], "h_scale": 1.0}
        c.update({k: v for k, v in kw.items() if v is not None})
        return c

    def UA(self, c):
        hc, _, _ = hydraulics.film(self.cfg, c["flow"], "channel")
        hp, _, _ = hydraulics.film(self.cfg, c["flow"], "passage")
        hA = c["h_scale"] * (hc * self.A_wet["channel"] + hp * self.A_wet["passage"])
        return 1.0 / (1.0 / hA + self.fitted.get("R_wall", 0.0))

    def water_heat(self, c, T_carr):
        mc = self.cfg["water"]["rho"] * c["flow"] * LPM * self.cfg["water"]["cp"]
        if mc <= 0:
            return 0.0
        eps = 1.0 - math.exp(-self.UA(c) / mc)
        return eps * mc * (T_carr - c["t_in"])

    def air_heat(self, A, T, c):
        dT = T - c["t_air"]
        if abs(dT) < 1e-9:
            return 0.0
        h_conv = self.fitted["h_conv_ref"] * (abs(dT) / self.dT_ref) ** 0.25
        tm = 0.5 * (T + c["t_air"]) + 273.15
        h_rad = c["emissivity"] * 4 * SIGMA * tm ** 3
        return (h_conv + h_rad) * A * dT

    def G_table(self, c):
        return self.G_gap + 1.0 / (1.0 / (c["table"] * self.A_table) + self.fitted["R_s"])

    def loss(self, c, T_coil):
        mo = self.cfg["motor"]
        r = mo["r_ll_25"] + (mo["r_ll_120"] - mo["r_ll_25"]) * (T_coil - 25.0) / 95.0
        return 1.5 * c["current"] ** 2 * r

    def flows(self, c, T, P):
        """Heat flows (W) at node temperatures T = [coil, carriage, base]."""
        Tc, Tk, Tb = T
        f = self.fitted
        q_cf = (Tc - Tk) / f["R_cf"]
        q_cb0 = f.get("G_coil_base", 0.0) * (Tc - Tb)
        q_w = self.water_heat(c, Tk)
        q_ka = self.air_heat(self.A_air_c, Tk, c)
        q_kb = f["G_cb"] * (Tk - Tb)
        q_ba = self.air_heat(self.A_air_b, Tb, c)
        q_bt = self.G_table(c) * (Tb - c["t_air"])
        return {"coil_to_carriage": q_cf, "coil_to_base": q_cb0, "water": q_w, "carriage_air": q_ka,
                "carriage_to_base": q_kb, "base_air": q_ba, "table": q_bt, "loss": P}

    def residual(self, c, T, P):
        q = self.flows(c, T, P)
        return np.array([P - q["coil_to_carriage"] - q["coil_to_base"],
                         q["coil_to_carriage"] - q["water"] - q["carriage_air"] - q["carriage_to_base"],
                         q["carriage_to_base"] + q["coil_to_base"] - q["base_air"] - q["table"]])

    def steady(self, c, P_fixed=None):
        T = np.array([c["t_air"] + 80.0, c["t_air"] + 5.0, c["t_air"] + 1.0])
        for _ in range(200):
            P = self.loss(c, T[0]) if P_fixed is None else P_fixed
            r = self.residual(c, T, P)
            J = np.zeros((3, 3))
            for j in range(3):
                d = np.zeros(3)
                d[j] = 1e-4
                Pj = self.loss(c, T[0] + d[0]) if P_fixed is None else P_fixed
                J[:, j] = (self.residual(c, T + d, Pj) - r) / 1e-4
            step = np.linalg.solve(J, -r)
            T = T + step
            if np.abs(step).max() < 1e-9:
                break
        P = self.loss(c, T[0]) if P_fixed is None else P_fixed
        return self.report(c, T, P)

    def report(self, c, T, P):
        q = self.flows(c, T, P)
        mc = self.cfg["water"]["rho"] * c["flow"] * LPM * self.cfg["water"]["cp"]
        return {"coil": float(T[0]), "carriage": float(T[1]), "base": float(T[2]), "P_loss_W": float(P),
                "water_out": float(c["t_in"] + (q["water"] / mc if mc > 0 else 0.0)),
                "heat_W": {k: float(v) for k, v in q.items()},
                "balance_W": float(P - q["water"] - q["carriage_air"] - q["base_air"] - q["table"])}

    def transient(self, c_start, c_run, t_end, trip_c=None, dt=1.0):
        """Warm-up: steady state of c_start, then c_run from t = 0 (implicit Euler)."""
        T = np.array([self.steady(c_start)[k] for k in ("coil", "carriage", "base")])
        Cap = np.array([self.C_coil, self.C_carr, self.C_base])
        t, on, t_trip = 0.0, True, None
        hist = [(0.0, *T, self.loss(c_run, T[0]))]
        peak = {"coil": T[0], "carriage": T[1], "base": T[2]}
        while t < t_end - 1e-9:
            P = self.loss(c_run, T[0]) if on else 0.0
            Tn = T.copy()
            for _ in range(20):                      # Newton on the implicit step
                r = Cap * (Tn - T) / dt - self.residual(c_run, Tn, P)
                J = np.diag(Cap / dt)
                for j in range(3):
                    d = np.zeros(3)
                    d[j] = 1e-4
                    J[:, j] -= (self.residual(c_run, Tn + d, P) - self.residual(c_run, Tn, P)) / 1e-4
                s = np.linalg.solve(J, -r)
                Tn += s
                if np.abs(s).max() < 1e-9:
                    break
            T = Tn
            t += dt
            if on and trip_c is not None and T[0] >= trip_c:
                on, t_trip = False, t
            for k, v in zip(("coil", "carriage", "base"), T):
                peak[k] = max(peak[k], float(v))
            if int(t) % 30 == 0:
                hist.append((t, *T, P))
        return {"t_trip_s": t_trip, "peak": peak,
                "history": {"t": [h[0] for h in hist], "coil": [h[1] for h in hist],
                            "carriage": [h[2] for h in hist], "base": [h[3] for h in hist],
                            "P": [h[4] for h in hist]}}

    def derate(self, c, trip_c):
        """Highest current with the coil at trip_c (coil temperature rises with I^2)."""
        lo, hi = 0.0, 4.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if self.steady(dict(c, current=mid))["coil"] > trip_c:
                hi = mid
            else:
                lo = mid
        return lo

    # -- fit to the full model ------------------------------------------------
    def fit(self, full, no_flow=None):
        """Set the unknown values from the full model.

        Two cases: the main case of the full model (water flows) and, when it
        exists, a full-model case with no flow (no_flow, a scenario result).
        The two cases send the heat along different paths, so together they
        fix both the coil-to-carriage and the coil-to-base path. With the main
        case alone, the coil-to-base path is set to zero; the network then
        fits the cooled cases but is far too cool without water."""
        vol = self.cfg["lumped"]["volume_mm3"]
        cases = [full["main"]] + ([no_flow] if no_flow else [])
        rows = []
        for m in cases:
            b = m["bodies"]

            def mean(names):
                return sum(b[n]["mean"] * vol[n] for n in names) / sum(vol[n] for n in names)
            bal = m["balance"]
            rows.append({"Tc": m["coil_max"], "Tk": mean(CARRIAGE), "Tb": mean(BASE), "P": m["P_loss_W"],
                         "ta": m["params"]["t_air"], "q_w": bal["water"], "q_air": bal["conv"] + bal["rad"],
                         "q_tab": bal["table"] + bal["table_gap"], "flow": m["params"]["flow"],
                         "t_in": m["params"]["t_in"]})
        f = self.fitted
        f["G_coil_base"] = 0.0
        self.dT_ref = 5.0
        # air: one film for both nodes, least squares over the cases
        A, y = [], []
        for r in rows:
            c = self.case(r["flow"], t_air=r["ta"])
            dk, db = r["Tk"] - r["ta"], r["Tb"] - r["ta"]
            h_rad = lambda T: c["emissivity"] * 4 * SIGMA * (0.5 * (T + r["ta"]) + 273.15) ** 3
            A.append(self.A_air_c * dk * (dk / self.dT_ref) ** 0.25 + self.A_air_b * db * (abs(db) / self.dT_ref) ** 0.25)
            y.append(r["q_air"] - h_rad(r["Tk"]) * self.A_air_c * dk - h_rad(r["Tb"]) * self.A_air_b * db)
        f["h_conv_ref"] = float(np.dot(A, y) / np.dot(A, A))
        for r in rows:
            r["q_ba"] = self.air_heat(self.A_air_b, r["Tb"], self.case(r["flow"], t_air=r["ta"]))
        # coil: P = (Tc - Tk) / R_cf + G_coil_base (Tc - Tb)
        if len(rows) >= 2:
            M = np.array([[r["Tc"] - r["Tk"], r["Tc"] - r["Tb"]] for r in rows])
            g, *_ = np.linalg.lstsq(M, np.array([r["P"] for r in rows]), rcond=None)
            if g[1] > 0 and g[0] > 0:
                f["R_cf"], f["G_coil_base"] = 1.0 / g[0], float(g[1])
            else:
                f["R_cf"] = float(np.mean([(r["Tc"] - r["Tk"]) / r["P"] for r in rows]))
        else:
            f["R_cf"] = (rows[0]["Tc"] - rows[0]["Tk"]) / rows[0]["P"]
        # carriage -> base: what the base gives off, less what comes straight from the coil
        num = sum((r["q_tab"] + r["q_ba"] - f["G_coil_base"] * (r["Tc"] - r["Tb"])) * (r["Tk"] - r["Tb"]) for r in rows)
        f["G_cb"] = num / sum((r["Tk"] - r["Tb"]) ** 2 for r in rows)
        # table: contact on the strips with a spreading resistance in series
        rs = []
        for r in rows:
            g_t = r["q_tab"] / (r["Tb"] - r["ta"])
            rs.append(1.0 / (g_t - self.G_gap) - 1.0 / (self.cfg["contact"]["table"] * self.A_table))
        f["R_s"] = max(0.0, float(np.mean(rs)))
        # water: effectiveness from the heat into the water (main case)
        r = rows[0]
        c = self.case(r["flow"], t_in=r["t_in"], t_air=r["ta"])
        mc = self.cfg["water"]["rho"] * c["flow"] * LPM * self.cfg["water"]["cp"]
        e = r["q_w"] / (mc * (r["Tk"] - c["t_in"]))
        ua = -mc * math.log(1.0 - e)
        f["R_wall"] = 0.0
        f["R_wall"] = max(0.0, 1.0 / ua - 1.0 / self.UA(c))
        f["fit_cases"] = ["main case of thermal.json"] + ([no_flow["name"]] if no_flow else [])
        f["T_fit"] = [{"coil": r["Tc"], "carriage": r["Tk"], "base": r["Tb"]} for r in rows]
        return f


# ---------------------------------------------------------------------------
# Check against the full model
# ---------------------------------------------------------------------------

SWEEP_KEYS = {"flow": None, "water in": "t_in", "air": "t_air", "current": "current"}


def sweep_case(net, s):
    """The network inputs of one case of the full model."""
    p = s["params"]
    kw = {k: p[k] for k in ("t_in", "t_air", "current", "table", "emissivity", "h_scale") if k in p}
    return net.case(p["flow"], **kw)


def check(net, full):
    out = []
    vol = net.cfg["lumped"]["volume_mm3"]

    def mean(b, names):
        return sum(b[n]["mean"] * vol[n] for n in names) / sum(vol[n] for n in names)
    # a two-node test against a hand formula: no water, no air, base on the table
    saved = dict(net.fitted)
    net.fitted.update({"R_cf": 1.0, "G_cb": 2.0, "G_coil_base": 0.0, "R_s": 0.0, "h_conv_ref": 0.0})
    c = net.case(0.0, emissivity=0.0)
    r = net.steady(c, P_fixed=10.0)
    g_t = net.G_table(c)
    hand = {"base": 20 + 10 / g_t, "carriage": 20 + 10 / g_t + 10 / 2.0, "coil": 20 + 10 / g_t + 5 + 10}
    err = max(abs(r[k] - hand[k]) for k in hand)
    net.fitted = saved
    print("hand formula test: largest error %.2e K %s" % (err, "OK" if err < 1e-6 else "FAIL"))
    print()
    print("%-38s %21s %21s %21s %15s" % ("case of the full model", "coil full / net", "carriage full / net",
                                          "base full / net", "water W f / n"))
    for s in [dict(full["main"], label="main case (used for the fit)")] + full["sweeps"]:
        if s.get("group") in ("contact",) and not s["label"].startswith("table"):
            continue                       # joints the network has no own value for
        c = sweep_case(net, s)
        r = net.steady(c)
        b = s["bodies"]
        row = {"label": s["label"], "coil": [s["coil_max"], r["coil"]],
               "carriage": [mean(b, CARRIAGE), r["carriage"]], "base": [mean(b, BASE), r["base"]],
               "water_W": [s["balance"]["water"], r["heat_W"]["water"]]}
        out.append(row)
        print("%-38s %9.1f / %9.1f %9.1f / %9.1f %9.1f / %9.1f %6.1f / %6.1f" % (
            s["label"][:38], *row["coil"], *row["carriage"], *row["base"], *row["water_W"]))
    worst = {k: max(abs(r[k][0] - r[k][1]) for r in out) for k in ("coil", "carriage", "base")}
    print("largest difference: coil %.1f K, carriage %.1f K, base %.1f K" % (
        worst["coil"], worst["carriage"], worst["base"]))
    return {"hand_formula_error_K": err, "cases": out, "largest_difference_K": worst}


# ---------------------------------------------------------------------------
# Scenarios
# ---------------------------------------------------------------------------

def scenario_case(net, scn, s, flow_main):
    d = dict(scn.get("defaults", {}))
    d.update(s)
    flow = d.get("flow_lpm", flow_main)
    kw = {k: d[k] for k in ("t_in", "t_air", "current", "table", "emissivity") if k in d}
    ignored = [k for k in ("balls", "forcer_face", "metal_bolted", "resin_block", "h_scale", "growth") if k in d]
    if ignored:
        print("note: %s: the network has no own value for %s; only the full model uses it"
              % (d["name"], ", ".join(ignored)))
    return net.case(flow, **kw), d


def run_scenario(net, scn, s, flow_main):
    c, d = scenario_case(net, scn, s, flow_main)
    kind = d.get("kind", "steady")
    out = {"name": d["name"], "description": d.get("description", ""), "kind": kind, "inputs": c}
    trip = d.get("trip_c")
    if kind == "steady":
        out.update(net.steady(c))
        out["over_trip_K"] = out["coil"] - trip if trip is not None else None
    elif kind == "pump-stops":
        start = dict(c, flow=flow_main)
        st = net.steady(start)
        if trip is not None and st["coil"] >= trip:
            print("note: %s: the start is already at %.1f C, at or over the trip point; the network is too coarse "
                  "this close to it. Use the full model." % (d["name"], st["coil"]))
        tr = net.transient(start, c, d.get("t_end_s", 7200.0), trip)
        out.update({"t_trip_s": tr["t_trip_s"], "peak": tr["peak"], "history": tr["history"],
                    "start": net.steady(start)})
    elif kind == "derate":
        i = net.derate(c, trip)
        out["current_max"] = i
        out["force_max_N"] = i * net.cfg["motor"]["force_constant"]
        out.update(net.steady(dict(c, current=i)))
    return out


def print_scenario(r):
    print("%s: %s" % (r["name"], r["description"]))
    if r["kind"] == "steady":
        print("  coil %.1f C, carriage %.1f C, base %.1f C, loss %.1f W; water %.1f W, table %.1f W, air %.1f W"
              % (r["coil"], r["carriage"], r["base"], r["P_loss_W"], r["heat_W"]["water"], r["heat_W"]["table"],
                 r["heat_W"]["carriage_air"] + r["heat_W"]["base_air"]))
    elif r["kind"] == "pump-stops":
        t = r["t_trip_s"]
        print("  start: coil %.1f C, carriage %.1f C; trip after %s; highest carriage %.1f C, base %.1f C"
              % (r["start"]["coil"], r["start"]["carriage"], "%.0f s" % t if t is not None else "never",
                 r["peak"]["carriage"], r["peak"]["base"]))
    else:
        print("  highest continuous current %.2f A (%.0f N); carriage %.1f C, base %.1f C"
              % (r["current_max"], r["force_max_N"], r["carriage"], r["base"]))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--scenario", action="append", help="run only this scenario (repeat for more)")
    ap.add_argument("--check", action="store_true", help="compare with every case of the full model")
    ap.add_argument("--out", default=os.path.join(RESULTS, "scenarios", "lumped.json"))
    a = ap.parse_args()
    cfg, scn, full = load_inputs()
    net = Network(cfg, full)
    nf = None
    name = scn.get("lumped", {}).get("fit_no_flow")
    if name:
        p = os.path.join(RESULTS, "scenarios", "thermal_%s.json" % name)
        if os.path.exists(p):
            with open(p) as f:
                nf = json.load(f)
        else:
            print("WARNING: no full-model result %s yet: fitted to the cooled main case only. "
                  "Without water this network is far too cool." % os.path.relpath(p))
    fitted = net.fit(full, nf)
    print("fitted to %s: R_cf %.3f K/W, coil to base %.2f W/K, carriage to base %.2f W/K, R_s %.3f K/W, "
          "R_wall %.3f K/W, air film %.2f W/(m2 K) at %.0f K"
          % (" and ".join(fitted["fit_cases"]), fitted["R_cf"], fitted["G_coil_base"], fitted["G_cb"], fitted["R_s"],
             fitted["R_wall"], fitted["h_conv_ref"], net.dT_ref))
    print("heat capacity: coil %.0f J/K, carriage %.0f J/K, base %.0f J/K" % (net.C_coil, net.C_carr, net.C_base))
    result = {"fitted": fitted, "capacity_J_per_K": {"coil": net.C_coil, "carriage": net.C_carr, "base": net.C_base}}
    if a.check:
        result["check"] = check(net, full)
        print()
    flow_main = full["flow_main"]
    result["scenarios"] = []
    for s in scn["scenario"]:
        if a.scenario and s["name"] not in a.scenario:
            continue
        r = run_scenario(net, scn, s, flow_main)
        print_scenario(r)
        result["scenarios"].append(r)
    # flow sweep: where does the stage get into trouble?
    base = scenario_case(net, scn, {"name": "sweep"}, flow_main)[0]
    result["flow_sweep"] = [dict(flow=q, **net.steady(dict(base, flow=q)))
                            for q in (0.0, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3, flow_main)]
    print("\nflow sweep at %.2f A: " % base["current"] + ", ".join(
        "%.3g l/min: coil %.0f C, carriage %.1f C" % (r["flow"], r["coil"], r["carriage"])
        for r in result["flow_sweep"]))
    if not a.scenario:
        os.makedirs(os.path.dirname(a.out), exist_ok=True)
        with open(a.out, "w") as f:
            json.dump(result, f, indent=1)
        print("wrote %s" % os.path.relpath(a.out))


if __name__ == "__main__":
    main()
