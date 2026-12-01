# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Temperature and thermal deformation of the compact stage, motor at rated current.

Run it with the Python that comes with FreeCAD, from the repository root,
after build_geometry.py:

    freecadcmd modules/compact-stage/simulation/cases/forcer-cooling-thermal/run_thermal.py

It needs numpy, scipy and (for speed) pyamg in the FreeCAD Python. On Linux,
`bash setup-fem.sh` installs them.

Steps:

1. Mesh each body with Gmsh (meshing.py).
2. Sort every outer face of every body: wetted by the water, touching or
   facing another body across a thin gap, on the machine table, or open to
   the air.
3. Build the heat model (fem.py): conduction in each body, contact
   conductance at each joint, air across thin gaps, still-air convection and
   radiation, and the water film in the channel and the block passages.
4. Solve the steady state at the rated current. The water warms up along its
   path, and the copper loss rises with the coil temperature; both are
   solved by repeating the solve until nothing changes.
5. Repeat for each input that is not known (sweeps), and solve the warm-up
   from a cold start.
6. Solve the thermal growth of the whole stage at the steady temperature
   (linear elasticity, same mesh), and read the tilt of carriage-top, the
   change of the air gap, the shift of the read head and the load on the
   guide blocks.

Output:
- simulation/results/forcer-cooling-thermal/thermal.json (committed)
- simulation/results/forcer-cooling-thermal/exports/fields.npz (not committed):
  the meshes and the fields for the web page.
"""

import functools
import json
import math
import os
import sys
import time
import tomllib

import numpy as np
import scipy.sparse as sp
from scipy.sparse.csgraph import dijkstra

print = functools.partial(print, flush=True)
CASE = "forcer-cooling-thermal"
SIGMA = 5.670e-8
T0 = time.time()


def module_root():
    here = globals().get("__file__")
    if here:
        return os.path.abspath(os.path.join(os.path.dirname(here), "..", "..", ".."))
    return os.path.join(os.getcwd(), "modules", "compact-stage")


ROOT = module_root()
sys.path.insert(0, os.path.join(ROOT, "simulation", "cases", CASE))
import fem          # noqa: E402
import hydraulics   # noqa: E402
import meshing      # noqa: E402


def log(msg):
    print("[%6.0f s] %s" % (time.time() - T0, msg))
    sys.stdout.flush()


def load():
    with open(os.path.join(ROOT, "simulation", "cases", CASE, "case.toml"), "rb") as f:
        cfg = tomllib.load(f)
    gdir = os.path.join(ROOT, "simulation", "results", CASE, "exports", "geom")
    path = os.path.join(gdir, "geometry.json")
    if not os.path.exists(path):
        raise SystemExit("ERROR: run build_geometry.py first")
    with open(path) as f:
        geom = json.load(f)
    return cfg, geom, gdir


# ---------------------------------------------------------------------------
# Model
# ---------------------------------------------------------------------------

class Model:
    def __init__(self, cfg, geom, gdir, scale=1.0):
        self.cfg = cfg
        self.geom = geom
        bodies = [b for b in geom["bodies"] if b["name"] != "water"]
        wb = [b for b in geom["bodies"] if b["name"] == "water"][0]
        cfg["_block_box"] = [b for b in bodies if b["name"] == "cooling_block"][0]["bbox"]
        cfg["_block_box"] = [cfg["_block_box"][i] for i in (0, 3, 1, 4, 2, 5)]
        pc = geom["pocket_ceiling"]
        cfg["_pocket_box"] = pc
        zc = pc[4]
        cfg["_channel_box"] = [wb["bbox"][0], wb["bbox"][3], wb["bbox"][1], wb["bbox"][1] + 32.0,
                               zc, zc + cfg["hydraulics"]["channel_d"]]
        self.removed_faces = {}
        self.names, self.mats, self.xyz, self.tets, self.offset = [], [], [], [], []
        n = 0
        for b in bodies + [wb]:
            sc = scale.get(b["name"], scale.get("_default", 1.0)) if isinstance(scale, dict) else scale
            msh, removed = meshing.mesh_body(b["name"], gdir, cfg, scale=sc, log=log)
            if removed:
                self.removed_faces[b["name"]] = removed
            xyz, tets = meshing.read_msh(msh)
            vol, _ = fem.geometry(xyz, tets)
            if (vol <= 0).any():
                raise SystemExit("ERROR: %s has inverted elements" % b["name"])
            err = abs(vol.sum() - b["volume"]) / b["volume"]
            log("mesh %-16s %8d nodes %8d elements, volume error %.2f %%" % (
                b["name"], len(xyz), len(tets), 100 * err))
            if err > (0.03 if b["name"] == "water" else 0.01):
                raise SystemExit("ERROR: the mesh of %s lost %.1f %% of its volume" % (b["name"], 100 * err))
            if b["name"] == "water":
                self.wxyz, self.wtets = xyz, tets
                continue
            self.names.append(b["name"])
            self.mats.append(b["material"])
            self.xyz.append(xyz)
            self.tets.append(tets)
            self.offset.append(n)
            n += len(xyz)
        self.n = n
        self.X = np.concatenate(self.xyz)
        self.index = {nm: i for i, nm in enumerate(self.names)}
        self.faces = [fem.boundary_faces(x, t) for x, t in zip(self.xyz, self.tets)]
        self.surf = [fem.Surface(x, f) for x, f in zip(self.xyz, self.faces)]
        self.wfaces = fem.boundary_faces(self.wxyz, self.wtets)
        self.wsurf = fem.Surface(self.wxyz, self.wfaces)
        self.vol = [fem.geometry(x, t)[0] for x, t in zip(self.xyz, self.tets)]
        self.classify()
        self.water_path()
        self.build()

    # -- face sorting -----------------------------------------------------
    def pair_kind(self, a, b):
        names = {self.names[a], self.names[b]}
        if names == {"carriage_bottom", "forcer"}:
            return "forcer_face"
        if names == {"carriage_bottom", "cooling_block"}:
            return "resin_block"
        if any(x.startswith("rail") for x in names) and any(x.startswith("block") for x in names):
            return "balls"
        return "metal_bolted"

    def classify(self):
        cfg = self.cfg
        gap_max = 1.0
        a = cfg["air"]
        ch = cfg["_channel_box"]
        self.fclass = []
        for i, f in enumerate(self.faces):
            m = len(f["area"])
            kind = np.array(["air"] * m, dtype=object)
            partner = np.full(m, -1)
            gap = np.zeros(m)
            c, nrm = f["centroid"], f["normal"]
            # water
            pw = self.wsurf.project(c)
            wet = (pw["dist"] < 0.15) & (np.einsum("ij,ij->i", nrm, pw["normal"]) < -0.5)
            # other solids
            best = np.full(m, np.inf)
            bb_i = self.X[self.offset[i]:self.offset[i] + len(self.xyz[i])]
            lo, hi = bb_i.min(axis=0) - gap_max, bb_i.max(axis=0) + gap_max
            for j in range(len(self.names)):
                if j == i:
                    continue
                xj = self.xyz[j]
                if (xj.max(axis=0) < lo).any() or (xj.min(axis=0) > hi).any():
                    continue
                near = np.all((c > xj.min(axis=0) - gap_max) & (c < xj.max(axis=0) + gap_max), axis=1)
                if not near.any():
                    continue
                idx = np.where(near)[0]
                pj = self.surf[j].project(c[idx])
                d = pj["signed"]
                ok = (d > -0.05) & (d < gap_max) & (np.einsum("ij,ij->i", nrm[idx], pj["normal"]) < -0.8) \
                    & (pj["dist"] < gap_max + 0.05)
                take = ok & (np.abs(d) < best[idx])
                best[idx[take]] = np.abs(d[take])
                partner[idx[take]] = j
                gap[idx[take]] = np.clip(d[take], 0, None)
            has = partner >= 0
            kind[has & (gap < 0.05)] = "contact"
            kind[has & (gap >= 0.05)] = "gap"
            kind[wet] = "water"
            partner[wet] = -1
            if self.names[i] == "base":
                down = nrm[:, 2] < -0.99
                kind[down & (c[:, 2] < 1e-3)] = "table"
                kind[down & (c[:, 2] > 1e-3) & (c[:, 2] < cfg["contact"]["table_gap"] + 0.01)] = "table_gap"
            zone = np.where((c[:, 2] < ch[5] + 0.01) & (c[:, 2] > ch[4] - 0.01), "channel", "passage")
            # open faces: still air, film by direction; faces under the
            # carriage inside the base walls count as a cavity
            cav = (c[:, 0] > 10) & (c[:, 0] < 430) & (c[:, 1] > 12) & (c[:, 1] < 198) & (c[:, 2] < 40 - 1e-6)
            h = np.where(nrm[:, 2] > 0.7, a["h_up"], np.where(nrm[:, 2] < -0.7, a["h_down"], a["h_side"]))
            h = np.where(cav, a["h_cavity"], h)
            self.fclass.append({"kind": kind, "partner": partner, "gap": gap, "zone": zone,
                                "h_conv": h, "cavity": cav})
            counts = {k: float(f["area"][kind == k].sum()) for k in
                      ("air", "contact", "gap", "water", "table", "table_gap")}
            log("faces %-16s " % self.names[i] + ", ".join("%s %.0f mm2" % (k, v) for k, v in counts.items() if v))

    # -- water path ---------------------------------------------------------
    def water_path(self):
        g = self.geom
        x, t = self.wxyz, self.wtets
        e = np.concatenate([t[:, [a, b]] for a, b in fem.EDGES + [(0, 4), (1, 4), (1, 5), (2, 5), (2, 6),
                                                                  (0, 6), (0, 7), (3, 7), (1, 8), (3, 8),
                                                                  (2, 9), (3, 9)]])
        w = np.linalg.norm(x[e[:, 0]] - x[e[:, 1]], axis=1)
        G = sp.coo_matrix((w, (e[:, 0], e[:, 1])), shape=(len(x), len(x))).tocsr()
        G = G.maximum(G.T)
        pin = np.array(g["fitting_in"])
        pout = np.array(g["fitting_out"])
        di = np.linalg.norm(x - pin, axis=1)
        do = np.linalg.norm(x - pout, axis=1)
        src = np.where(di < di.min() + 0.3)[0]
        dst = np.where(do < do.min() + 0.3)[0]
        s = dijkstra(G, indices=src, min_only=True)
        self.s_water = s
        self.s_total = float(s[dst].mean())
        # s of each wetted face, from the nearest water node
        from scipy.spatial import cKDTree
        tree = cKDTree(x)
        self.wet = []
        for i, f in enumerate(self.faces):
            k = self.fclass[i]["kind"] == "water"
            if not k.any():
                continue
            idx = np.where(k)[0]
            _, nn = tree.query(f["centroid"][idx])
            self.wet.append({"body": i, "faces": idx, "s": s[nn], "zone": self.fclass[i]["zone"][idx]})
        ch_area = sum(self.faces[w["body"]]["area"][w["faces"][w["zone"] == "channel"]].sum() for w in self.wet)
        pa_area = sum(self.faces[w["body"]]["area"][w["faces"][w["zone"] == "passage"]].sum() for w in self.wet)
        self.wet_area = {"channel": float(ch_area), "passage": float(pa_area)}
        log("water path %.0f mm long; wetted area channel %.0f mm2, passages and ports %.0f mm2"
            % (self.s_total, ch_area, pa_area))

    # -- matrices -----------------------------------------------------------
    def build(self):
        n = self.n
        self.K_body = []
        for i in range(len(self.names)):
            K, _ = fem.conduction(self.xyz[i], self.tets[i], np.ones(len(self.tets[i])), self.offset[i], n)
            self.K_body.append(K)
        # links between bodies (unit h = 1 W/(m2 K)), split by joint kind;
        # air gaps carry their own h = k_air / gap
        kinds = ["forcer_face", "resin_block", "balls", "metal_bolted", "air_gap"]
        self.K_link = {k: sp.csr_matrix((n, n)) for k in kinds}
        self.links = []
        k_air = self.cfg["air"]["k"]
        for i, f in enumerate(self.faces):
            fc = self.fclass[i]
            for j in range(len(self.names)):
                sel = (fc["partner"] == j) & np.isin(fc["kind"], ["contact", "gap"])
                if not sel.any():
                    continue
                tri = f["tri"][sel]
                area = f["area"][sel]
                for kind_name, mask in (("contact", fc["kind"][sel] == "contact"),
                                        ("gap", fc["kind"][sel] == "gap")):
                    if not mask.any():
                        continue
                    hface = np.ones(mask.sum()) if kind_name == "contact" else \
                        k_air / (fc["gap"][sel][mask] * 1e-3)
                    w = np.zeros(len(self.xyz[i]))
                    np.add.at(w, tri[mask], (area[mask] * hface)[:, None] * fem.TRI_LUMP[None])
                    nodes = np.where(w > 0)[0]
                    pj = self.surf[j].project(self.xyz[i][nodes])
                    cat = self.pair_kind(i, j) if kind_name == "contact" else "air_gap"
                    # half from each side, so the link is the same both ways
                    K = fem.link_scalar(nodes + self.offset[i], 0.5 * w[nodes] * 1e-6,
                                        pj["nodes"] + self.offset[j], fem.shape_tri(pj["lam"]), 1.0, n)
                    self.K_link[cat] = self.K_link[cat] + K
                    if kind_name == "contact":
                        self.links.append({"a": i, "b": j, "cat": cat, "nodes": nodes, "w": w[nodes],
                                           "mnodes": pj["nodes"], "shape": fem.shape_tri(pj["lam"]),
                                           "normal": pj["normal"]})
        # films: still air, radiation, table, water
        self.films = {}
        for cat in ("conv", "rad", "table", "table_gap", "water_channel", "water_passage"):
            self.films[cat] = []
        for i, f in enumerate(self.faces):
            fc = self.fclass[i]
            air = fc["kind"] == "air"
            self.films["conv"].append((i, np.where(air)[0], fc["h_conv"][air]))
            open_air = air & ~fc["cavity"]
            self.films["rad"].append((i, np.where(open_air)[0], np.ones(open_air.sum())))
            tb = fc["kind"] == "table"
            self.films["table"].append((i, np.where(tb)[0], np.ones(tb.sum())))
            tg = fc["kind"] == "table_gap"
            self.films["table_gap"].append((i, np.where(tg)[0],
                                            self.cfg["air"]["k"] / (f["centroid"][tg, 2] * 1e-3)))
        for w in self.wet:
            for zone in ("channel", "passage"):
                sel = w["zone"] == zone
                self.films["water_" + zone].append((w["body"], w["faces"][sel], np.ones(sel.sum())))
        self.K_film = {}
        for cat, items in self.films.items():
            K = sp.csr_matrix((n, n))
            for i, idx, h in items:
                if len(idx):
                    f = self.faces[i]
                    K = K + fem.film(f["tri"][idx], f["area"][idx], h * 1e-6, self.offset[i], n)
            self.K_film[cat] = K
        # heat source in the forcer
        fi = self.index["forcer"]
        self.V_forcer = float(self.vol[fi].sum())
        self.f_unit_source = fem.source(self.tets[fi], self.vol[fi], np.full(len(self.tets[fi]), 1.0 / self.V_forcer),
                                        self.offset[fi], n)
        # forcer mounting face nodes (touching carriage-bottom)
        f = self.faces[fi]
        sel = self.fclass[fi]["partner"] == self.index["carriage_bottom"]
        sel &= self.fclass[fi]["kind"] == "contact"
        self.forcer_face_nodes = np.unique(f["tri"][sel])
        self.forcer_face_area = float(f["area"][sel].sum())
        wet = self.fclass[fi]["kind"] == "water"
        self.forcer_wet_area = float(f["area"][wet].sum())
        log("matrices built: %d unknowns" % n)

    # -- forcer calibration --------------------------------------------------
    def calibrate_forcer(self, p):
        """Conductivity of the forcer block that gives the data sheet thermal
        resistance.

        The data sheet test holds the mounting face at one temperature. Here
        the whole top face of the forcer (dry and wetted parts) is held at one
        temperature, inside the full model: some heat also leaves through the
        bottom of the forcer, across the air gap to the magnet track, as it
        does in a real test on a motor that sits on its track. The
        conductivity is changed until the hottest point is rth * P above the
        face. Counting the air gap path this way makes the forcer block more
        resistive, so the coil comes out hotter: the safe side."""
        fi = self.index["forcer"]
        xf = self.xyz[fi]
        top = np.unique(self.faces[fi]["tri"][self.faces[fi]["normal"][:, 2] > 0.99])
        top = top[xf[top, 2] > xf[:, 2].max() - 1e-6]
        self.forcer_top_nodes = top
        fix = top + self.offset[fi]
        free = np.setdiff1d(np.arange(self.n), fix)
        q = dict(p, t_air=0.0, t_in=0.0)
        f = self.loads(q, lambda s: np.zeros(len(s)), 1.0)       # 1 W, all sinks at 0
        rth = self.cfg["motor"]["rth"]
        cache = os.path.join(ROOT, "simulation", "results", CASE, "exports", "calibration.json")
        key = {"nodes": self.n, "rth": rth, "contact": self.cfg["contact"], "air": self.cfg["air"]}
        if os.path.exists(cache):
            with open(cache) as fh:
                c = json.load(fh)
            if c.get("key") == json.loads(json.dumps(key)):
                self.k_forcer = c["k"]
                self.calibration = c["calibration"]
                log("forcer conductivity %.3f W/(m K) from the last calibration (same mesh and inputs)" % (c["k"] * 1000))
                return c["k"]
        k = 1.85e-3
        T = None
        hist = []
        for it in range(6):
            self.k_forcer = k
            K = self.matrix(p)
            solve = fem.solver(K[free][:, free].tocsr())
            T = solve(f[free], x0=T)
            Tf = np.zeros(self.n)
            Tf[free] = T
            r = float(self.body_T(Tf, fi).max())
            hist.append((k * 1000, r))
            log("forcer conductivity %.3f W/(m K): %.3f K/W" % (k * 1000, r))
            if abs(r / rth - 1) < 2e-3:
                break
            # r is close to a / k; step in log space
            k *= (r / rth) ** 1.05
        self.k_forcer = k
        self.calibration = {"k_W_per_mK": k * 1000, "rth_model": r, "steps": hist,
                            "face_area_mm2": float(self.faces[fi]["area"][
                                (self.faces[fi]["normal"][:, 2] > 0.99) &
                                (self.faces[fi]["centroid"][:, 2] > xf[:, 2].max() - 1e-6)].sum())}
        with open(cache, "w") as fh:
            json.dump({"key": key, "k": k, "calibration": self.calibration}, fh)
        return k

    # -- steady solve ----------------------------------------------------------
    def conductivities(self, p):
        mats = self.cfg["materials"]
        ks = []
        for nm, mat in zip(self.names, self.mats):
            if mat == "forcer":
                ks.append(self.k_forcer)
            elif mat == "al7075":
                ks.append(p.get("k_al", mats["al7075"]["k"]) / 1000)
            else:
                ks.append(mats[mat]["k"] / 1000)
        return ks

    def matrix(self, p):
        c = self.cfg["contact"]
        K = sum(k * Kb for k, Kb in zip(self.conductivities(p), self.K_body))
        K = K + p.get("forcer_face", c["forcer_face"]) * self.K_link["forcer_face"]
        K = K + p.get("resin_block", c["resin_block"]) * self.K_link["resin_block"]
        K = K + p.get("balls", c["balls"]) * self.K_link["balls"]
        K = K + p.get("metal_bolted", c["metal_bolted"]) * self.K_link["metal_bolted"]
        K = K + self.K_link["air_gap"]
        K = K + self.K_film["conv"] + self.h_rad(p) * self.K_film["rad"]
        K = K + p.get("table", c["table"]) * self.K_film["table"] + self.K_film["table_gap"]
        K = K + p["h_channel"] * self.K_film["water_channel"] + p["h_passage"] * self.K_film["water_passage"]
        return K.tocsr()

    def h_rad(self, p):
        eps = p.get("emissivity", self.cfg["air"]["emissivity_bare"])
        tm = p["t_air"] + 273.15 + 5.0
        return eps * 4 * SIGMA * tm ** 3

    def loads(self, p, Tw_of_s, P):
        n = self.n
        f = P * self.f_unit_source
        for cat, t_sink, scale in (("conv", p["t_air"], 1.0), ("rad", p["t_air"], self.h_rad(p)),
                                   ("table", p["t_air"], p.get("table", self.cfg["contact"]["table"])),
                                   ("table_gap", p["t_air"], 1.0)):
            for i, idx, h in self.films[cat]:
                if len(idx):
                    fc = self.faces[i]
                    f += fem.film_load(fc["tri"][idx], fc["area"][idx], h * scale * 1e-6,
                                       np.full(len(idx), t_sink), self.offset[i], n)
        for w in self.wet:
            fc = self.faces[w["body"]]
            for zone, h in (("channel", p["h_channel"]), ("passage", p["h_passage"])):
                sel = w["zone"] == zone
                if sel.any():
                    idx = w["faces"][sel]
                    f += fem.film_load(fc["tri"][idx], fc["area"][idx], np.full(len(idx), h * 1e-6),
                                       Tw_of_s(w["s"][sel]), self.offset[w["body"]], n)
        return f

    def water_heat(self, T, p, Tw_of_s):
        """Heat into the water from each wetted face, binned along the path."""
        nb = 400
        edges = np.linspace(0, self.s_total * 1.0001, nb + 1)
        q = np.zeros(nb)
        for w in self.wet:
            fc = self.faces[w["body"]]
            for zone, h in (("channel", p["h_channel"]), ("passage", p["h_passage"])):
                sel = w["zone"] == zone
                if not sel.any():
                    continue
                idx = w["faces"][sel]
                tri = fc["tri"][idx] + self.offset[w["body"]]
                tm = T[tri] @ fem.TRI_V
                qf = h * 1e-6 * fc["area"][idx] * (tm - Tw_of_s(w["s"][sel]))
                b = np.clip(np.searchsorted(edges, w["s"][sel]) - 1, 0, nb - 1)
                np.add.at(q, b, qf)
        return edges, q

    def water_temps(self, T, p, nb=400):
        """Water temperature along the path, from the wall temperatures T.

        The path is cut into nb pieces. In each piece the water leaves at
        tw_b = (m c tw_(b-1) + sum h A T_wall) / (m c + sum h A): the heat the
        water takes up equals the heat from the walls, with the water of the
        piece at its outlet temperature. This is stable for any flow. With no
        flow, the water of each piece sits at the mean temperature of its
        walls and takes no heat; it still carries heat from one wall of the
        piece to the other. Returns the piece edges and the water temperature
        of each piece (piecewise constant, len nb)."""
        edges = np.linspace(0, self.s_total * 1.0001, nb + 1)
        G = np.zeros(nb)
        GT = np.zeros(nb)
        for w in self.wet:
            fc = self.faces[w["body"]]
            for zone, h in (("channel", p["h_channel"]), ("passage", p["h_passage"])):
                sel = w["zone"] == zone
                if not sel.any():
                    continue
                idx = w["faces"][sel]
                tm = T[fc["tri"][idx] + self.offset[w["body"]]] @ fem.TRI_V
                g = h * 1e-6 * fc["area"][idx]
                b = np.clip(np.searchsorted(edges, w["s"][sel]) - 1, 0, nb - 1)
                np.add.at(G, b, g)
                np.add.at(GT, b, g * tm)
        mc = self.cfg["water"]["rho"] * p["flow"] / 60000.0 * self.cfg["water"]["cp"]   # W/K
        tw = np.zeros(nb)
        prev = p["t_in"]
        for b in range(nb):
            tw[b] = (mc * prev + GT[b]) / (mc + G[b]) if (mc + G[b]) > 0 else prev
            prev = tw[b]
        return edges, tw

    @staticmethod
    def water_fn(edges, tw):
        """Water temperature at path positions s (piecewise constant)."""
        e, v = edges.copy(), tw.copy()
        return lambda s: v[np.clip(np.searchsorted(e, s) - 1, 0, len(v) - 1)]

    def still_water(self, p, nb=400):
        """No flow: the still water of each piece of the path as one extra
        unknown, tied to its walls by the film (h A). Returns the augmented
        matrix [[K, -B], [-B^T, G]], the pieces that touch a wall, and B."""
        edges = np.linspace(0, self.s_total * 1.0001, nb + 1)
        rows, cols, vals = [], [], []
        for w in self.wet:
            fc = self.faces[w["body"]]
            for zone, h in (("channel", p["h_channel"]), ("passage", p["h_passage"])):
                sel = w["zone"] == zone
                if not sel.any():
                    continue
                idx = w["faces"][sel]
                b = np.clip(np.searchsorted(edges, w["s"][sel]) - 1, 0, nb - 1)
                tri = fc["tri"][idx] + self.offset[w["body"]]
                rows.append(tri.ravel())
                cols.append(np.repeat(b, tri.shape[1]))
                vals.append(((h * 1e-6 * fc["area"][idx])[:, None] * fem.TRI_V[None]).ravel())
        B = sp.coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
                          shape=(self.n, nb)).tocsr()
        G = np.asarray(B.sum(axis=0)).ravel()
        keep = np.where(G > 0)[0]
        B = B[:, keep]
        A = sp.bmat([[self.matrix(p), -B], [-B.T, sp.diags(G[keep])]]).tocsr()
        return A, edges, keep

    def still_tw(self, x, edges, keep, t_in):
        """Water temperature of every piece from the augmented solution."""
        nb = len(edges) - 1
        tw = np.full(nb, np.nan)
        tw[keep] = x[self.n:]
        last = t_in
        for b in range(nb):                       # pieces without a wall: as the piece before
            if np.isnan(tw[b]):
                tw[b] = last
            last = tw[b]
        return tw

    def steady_still(self, p, tol=1e-3):
        """Steady state with no flow: one linear solve per update of the
        copper loss (the loss rises with the coil temperature)."""
        mo = self.cfg["motor"]
        A, edges, keep = self.still_water(p)
        solve = fem.solver(A)
        cur = p.get("current", mo["current"])
        P = 1.5 * cur ** 2 * mo["r_ll_25"]
        fi = self.index["forcer"]
        zero = lambda s: np.zeros(len(s))
        x = None
        converged = False
        # With no flow the model is linear in the loss: coil = a + b P. The
        # loss is 1.5 I^2 (r25 + s (coil - 25)). Two solves give a and b, then
        # the loss follows directly; repeat until a solve confirms it.
        k = 1.5 * cur ** 2
        s_r = (mo["r_ll_120"] - mo["r_ll_25"]) / 95.0
        pts = []
        for it in range(6):
            x = solve(np.concatenate([self.loads(p, zero, P), np.zeros(len(keep))]), x0=x)
            t_coil = float(self.body_T(x[:self.n], fi).max())
            P_new = k * (mo["r_ll_25"] + s_r * (t_coil - 25.0))
            if os.environ.get("THERMAL_VERBOSE"):
                log("  still water, solve %d: loss %.2f W gives coil %.2f C" % (it + 1, P, t_coil))
            if abs(P_new - P) * mo["rth"] < tol:
                converged = True
                break
            pts.append((P, t_coil))
            if len(pts) >= 2:
                (P1, T1), (P2, T2) = pts[-2], pts[-1]
                bb = (T2 - T1) / (P2 - P1)
                aa = T1 - bb * P1
                P = k * (mo["r_ll_25"] + s_r * (aa - 25.0)) / (1.0 - k * s_r * bb)
            else:
                P = P_new
        x = solve(np.concatenate([self.loads(p, zero, P), np.zeros(len(keep))]), x0=x)
        T = x[:self.n]
        tw = self.still_tw(x, edges, keep, p["t_in"])
        return {"T": T, "P": P, "s": edges, "tw": np.concatenate([[p["t_in"]], tw]), "iterations": it + 1,
                "Tw": self.water_fn(edges, tw), "converged": converged}

    def steady(self, p, solve=None, T_init=None, tol=5e-2):
        """Steady state. The water temperatures and the copper loss are found by
        repeating the solve. At low or no flow a plain repeat moves the water
        only a little each time, so the repeats are combined by Anderson
        acceleration (the best mix of the last few repeats), which converges
        in a few repeats for this nearly linear problem."""
        if p["flow"] <= 0:
            return self.steady_still(p)
        cfg = self.cfg
        mo = cfg["motor"]
        if solve is None:
            solve = fem.solver(self.matrix(p))
        nb = 400
        edges = np.linspace(0, self.s_total * 1.0001, nb + 1)
        cur = p.get("current", mo["current"])
        fi = self.index["forcer"]
        rth = mo["rth"]
        T = T_init

        def g(x):
            """One repeat: water temperatures and loss in, new ones out.
            x = [tw (nb values, K), rth * P (K)]."""
            nonlocal T
            T = solve(self.loads(p, self.water_fn(edges, x[:nb]), x[nb] / rth), x0=T)
            _, tw_new = self.water_temps(T, p, nb)
            t_coil = self.body_T(T, fi).max()
            P_new = 1.5 * cur ** 2 * (mo["r_ll_25"] + (mo["r_ll_120"] - mo["r_ll_25"]) * (t_coil - 25.0) / 95.0)
            return np.concatenate([tw_new, [rth * P_new]])
        x = np.concatenate([np.full(nb, p["t_in"]), [rth * 1.5 * cur ** 2 * mo["r_ll_25"]]])
        X, G = [], []
        converged = False
        for it in range(40):
            gx = g(x)
            f = gx - x
            change = float(np.abs(f).max())
            if os.environ.get("THERMAL_VERBOSE"):
                log("  repeat %d: change %.3g K, loss %.2f W" % (it + 1, change, gx[nb] / rth))
            if change < tol and it > 1:
                x = gx
                converged = True
                break
            X.append(x.copy())
            G.append(gx.copy())
            X, G = X[-12:], G[-12:]
            if len(X) > 1:
                F = np.array([gg - xx for gg, xx in zip(G, X)])
                dF = (F[1:] - F[:-1]).T
                dG = (np.array(G[1:]) - np.array(G[:-1])).T
                gamma, *_ = np.linalg.lstsq(dF, f, rcond=None)
                x = gx - dG @ gamma
            else:
                x = gx
        if not converged:
            log("WARNING: steady state did not converge in %d repeats (last change %.3g K)" % (it + 1, change))
        tw, P = x[:nb], x[nb] / rth
        Tw = self.water_fn(edges, tw)
        T = solve(self.loads(p, Tw, P), x0=T)
        return {"T": T, "P": P, "s": edges, "tw": np.concatenate([[p["t_in"]], tw]), "iterations": it + 1,
                "Tw": Tw, "converged": converged}

    # -- results ------------------------------------------------------------
    def body_T(self, T, i):
        return T[self.offset[i]:self.offset[i] + len(self.xyz[i])]

    def summary(self, res, p):
        T = res["T"]
        out = {"P_loss_W": res["P"], "bodies": {}}
        for i, nm in enumerate(self.names):
            Tb = self.body_T(T, i)
            te = Tb[self.tets[i]] @ fem.TET_V
            out["bodies"][nm] = {"min": float(Tb.min()), "max": float(Tb.max()),
                                 "mean": float((te * self.vol[i]).sum() / self.vol[i].sum()),
                                 "max_at_mm": self.xyz[i][int(Tb.argmax())].round(2).tolist()}
        fi = self.index["forcer"]
        out["coil_max"] = out["bodies"]["forcer"]["max"]
        out["coil_mean"] = out["bodies"]["forcer"]["mean"]
        Tf = self.body_T(T, fi)
        # mounting face: the whole top face (dry and wetted), as in the data sheet
        out["forcer_face_mean"] = float(Tf[self.forcer_top_nodes].mean())
        out["forcer_face_max"] = float(Tf[self.forcer_top_nodes].max())
        out["forcer_dry_face_mean"] = float(Tf[self.forcer_face_nodes].mean())
        out["water_out"] = float(res["tw"][-1])
        out["water_rise"] = float(res["tw"][-1] - p["t_in"])
        out["coil_minus_water_in"] = out["coil_max"] - p["t_in"]
        out["iterations"] = res["iterations"]
        out["converged"] = res.get("converged", True)
        # heat balance
        bal = {}
        _, q = self.water_heat(T, p, res["Tw"])
        bal["water"] = float(q.sum())
        hr = self.h_rad(p)
        for cat, scale in (("conv", 1.0), ("rad", hr), ("table", p.get("table", self.cfg["contact"]["table"])),
                           ("table_gap", 1.0)):
            tot = 0.0
            for i, idx, h in self.films[cat]:
                if len(idx):
                    fc = self.faces[i]
                    tri = fc["tri"][idx] + self.offset[i]
                    tot += float((h * scale * 1e-6 * fc["area"][idx] * (T[tri] @ fem.TRI_V - p["t_air"])).sum())
            bal[cat] = tot
        bal["total_out"] = sum(bal.values())
        bal["source"] = res["P"]
        bal["error_pct"] = 100 * (bal["total_out"] - res["P"]) / res["P"]
        out["balance"] = bal
        # cooling block details
        bi = self.index["cooling_block"]
        Tb = self.body_T(T, bi)
        xb = self.xyz[bi]
        y_side = self.geom["placements"]["carriage_bottom001"][1] + 208.0
        out["cooling_block_head_max"] = float(Tb[xb[:, 1] > y_side].max()) if (xb[:, 1] > y_side).any() else None
        out["cooling_block_p99"] = float(np.percentile(Tb, 99))
        return out


# ---------------------------------------------------------------------------
# Thermal growth
# ---------------------------------------------------------------------------

def mechanics(model, T, t_ref, support="free", soft_forcer=False):
    cfg = model.cfg
    mats = cfg["materials"]
    n = model.n
    K = None
    f = np.zeros(3 * n)
    Eb = {}
    for i, (nm, mat) in enumerate(zip(model.names, model.mats)):
        mm = mats[mat]
        ne = len(model.tets[i])
        # variant: the forcer does not hold carriage-bottom (its screws let it slide)
        E = np.full(ne, mm["E"] * (1e-3 if (soft_forcer and mat == "forcer") else 1.0))
        nu = np.full(ne, mm["nu"])
        al = np.full(ne, mm["alpha"])
        Eb[i] = mm["E"]
        dT = model.body_T(T, i) - t_ref
        Ki, fi = fem.elasticity(model.xyz[i], model.tets[i], E, nu, al, dT, model.offset[i], n)
        K = Ki if K is None else K + Ki
        f += fi
    c = cfg["contact"]
    k_ball = c["ball_stiffness_n_per_um"] * 1000.0 / c["ball_contact_area"]     # N/mm3
    for L in model.links:
        a, b = L["a"], L["b"]
        if L["cat"] == "balls":
            k = k_ball
            normal_only = True
        else:
            k = c["tie_factor"] * min(Eb[a], Eb[b]) / 1.0
            normal_only = False
        K = K + fem.link_vector(L["nodes"] + model.offset[a], 0.5 * L["w"], L["mnodes"] + model.offset[b],
                                L["shape"], k, L["normal"], n, normal_only)
    # supports
    bi = model.index["base"]
    fc = model.faces[bi]
    sel = model.fclass[bi]["kind"] == "table"
    bottom = np.unique(fc["tri"][sel]) + model.offset[bi]
    fixed = list(3 * bottom + 2)
    xb = model.X[bottom]
    xm = 0.5 * (model.X[:, 0].min() + model.X[:, 0].max())
    a1 = bottom[np.argmin(np.abs(xb[:, 0] - xm) + np.abs(xb[:, 1] - xb[:, 1].min()))]
    a2 = bottom[np.argmin(np.abs(xb[:, 0] - xm) + np.abs(xb[:, 1] - xb[:, 1].max()))]
    if support == "free":
        fixed += [3 * a1, 3 * a1 + 1, 3 * a2]
    else:
        fixed += list(3 * bottom) + list(3 * bottom + 1)
    fixed = np.unique(np.array(fixed))
    free = np.setdiff1d(np.arange(3 * n), fixed)
    K = K.tocsr()
    Kf = K[free][:, free].tocsr()
    B = fem.rigid_modes(model.X)[free]
    solve = fem.solver(Kf, rigid=B)
    u = np.zeros(3 * n)
    u[free] = solve(f[free], tol=1e-9)
    return u.reshape(n, 3)


def mech_summary(model, u, T, t_ref):
    cfg = model.cfg
    out = {}
    X = model.X
    ci = model.index["carriage_top"]
    sl = slice(model.offset[ci], model.offset[ci] + len(model.xyz[ci]))
    xc = X[sl]
    top = xc[:, 2] > xc[:, 2].max() - 1e-6
    pts = xc[top]
    uz = u[sl][top, 2]
    A = np.c_[np.ones(len(pts)), pts[:, 0] - 220.0, pts[:, 1] - 105.0]
    coef, *_ = np.linalg.lstsq(A, uz, rcond=None)
    resid = uz - A @ coef
    out["top_lift_um"] = float(coef[0] * 1000)
    out["top_pitch_urad"] = float(coef[1] * 1e6)       # slope along x
    out["top_roll_urad"] = float(coef[2] * 1e6)        # slope along y
    out["top_flatness_um"] = float((resid.max() - resid.min()) * 1000)
    out["top_uz_min_um"] = float(uz.min() * 1000)
    out["top_uz_max_um"] = float(uz.max() * 1000)
    ux = u[sl][top, 0]
    uy = u[sl][top, 1]
    out["top_ux_mean_um"] = float(ux.mean() * 1000)
    out["top_uy_mean_um"] = float(uy.mean() * 1000)
    # centre of the top face
    ic = np.argmin(np.linalg.norm(pts[:, :2] - [220.0, 105.0], axis=1))
    out["top_centre_u_um"] = (u[sl][top][ic] * 1000).tolist()
    # air gap between forcer and track
    fi, ti = model.index["forcer"], model.index["track"]
    xf = model.xyz[fi]
    bottom = xf[:, 2] < xf[:, 2].min() + 1e-6
    nodes = np.where(bottom)[0]
    pj = model.surf[ti].project(xf[nodes])
    ut = (u[pj["nodes"] + model.offset[ti]] * fem.shape_tri(pj["lam"])[:, :, None]).sum(axis=1)
    duf = u[nodes + model.offset[fi]]
    dgap = (duf[:, 2] - ut[:, 2]) * 1000
    out["air_gap_change_um"] = {"mean": float(dgap.mean()), "min": float(dgap.min()), "max": float(dgap.max())}
    # read head against the scale
    g = cfg["geometry"]
    cb = model.index["carriage_bottom"]
    base = model.index["base"]

    def at(body, p):
        xb = model.xyz[body]
        k = np.argmin(np.linalg.norm(xb - np.array(p), axis=1))
        return u[k + model.offset[body]], xb[k]
    u_rh, x_rh = at(cb, g["read_head_mount"])
    u_sc, x_sc = at(base, g["scale_point"])
    out["read_head_ux_um"] = float(u_rh[0] * 1000)
    out["scale_ux_um"] = float(u_sc[0] * 1000)
    out["read_head_minus_scale_um"] = float((u_rh[0] - u_sc[0]) * 1000)
    out["table_centre_minus_read_head_ux_um"] = float((out["top_centre_u_um"][0] / 1000 - u_rh[0]) * 1000)
    # guide block loads from the ball springs
    c = cfg["contact"]
    k_ball = c["ball_stiffness_n_per_um"] * 1000.0 / c["ball_contact_area"]
    loads = {}
    for L in model.links:
        if L["cat"] != "balls":
            continue
        a, b = L["a"], L["b"]
        us = u[L["nodes"] + model.offset[a]]
        um = (u[L["mnodes"] + model.offset[b]] * L["shape"][:, :, None]).sum(axis=1)
        dn = np.einsum("ij,ij->i", us - um, L["normal"])
        F = 0.5 * k_ball * L["w"] * dn                            # N, along the master normal
        vec = F[:, None] * L["normal"]
        blk = model.names[a] if model.names[a].startswith("block") else model.names[b]
        sgn = 1.0 if model.names[a].startswith("block") else -1.0
        d = loads.setdefault(blk, {"Fy_pos": 0.0, "Fy_neg": 0.0, "Fz": 0.0, "abs_sum": 0.0})
        vy = sgn * vec[:, 1]
        d["Fy_pos"] += float(vy[vy > 0].sum())
        d["Fy_neg"] += float(vy[vy < 0].sum())
        d["Fz"] += float((sgn * vec[:, 2]).sum())
        d["abs_sum"] += float(np.abs(F).sum())
    out["block_loads_N"] = loads
    # stress in the cooling block
    mats = cfg["materials"]
    bi = model.index["cooling_block"]
    mm = mats["resin"]
    ne = len(model.tets[bi])
    s = fem.stress_centroid(model.xyz[bi], model.tets[bi], np.full(ne, mm["E"]), np.full(ne, mm["nu"]),
                            np.full(ne, mm["alpha"]), model.body_T(T, bi) - t_ref,
                            u[model.offset[bi]:model.offset[bi] + len(model.xyz[bi])])
    vm = fem.von_mises(s)
    out["cooling_block_vm_MPa"] = {"max": float(vm.max()), "p99": float(np.percentile(vm, 99)),
                                   "p95": float(np.percentile(vm, 95))}
    out["u_max_um"] = float(np.linalg.norm(u, axis=1).max() * 1000)
    return out


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def params(cfg, flow, **kw):
    hc, re_c, v_c = hydraulics.film(cfg, flow, "channel")
    hp, re_p, v_p = hydraulics.film(cfg, flow, "passage")
    p = {"flow": flow, "t_in": cfg["water"]["t_in"], "t_air": cfg["air"]["t_air"],
         "h_channel": hc, "h_passage": hp, "re_channel": re_c, "re_passage": re_p}
    p.update(kw)
    if "h_scale" in kw:
        p["h_channel"] *= kw["h_scale"]
        p["h_passage"] *= kw["h_scale"]
    return p


def main_flow(cfg):
    pumps = cfg["pump"]
    rec = [p for p in pumps if p.get("recommended")][0]
    op = hydraulics.operating_point(cfg, rec)
    return op["q_axes"][0], rec["name"], op


def transient(model, p, t_end=4 * 3600.0, T0=None, trip_c=None, plan=None):
    """Warm-up. From a cold start (all at the air temperature), or from the
    field T0 (for example the cooled steady state, when the pump stops at
    t = 0). With trip_c, the drive stops the motor (current 0) when the
    hottest coil point reaches trip_c; the solve goes on to show the heat
    that soaks into the parts after the stop."""
    cfg = model.cfg
    mats = cfg["materials"]
    n = model.n
    C = None
    for i, mat in enumerate(model.mats):
        if mat == "forcer":
            rc = cfg["motor"]["mass"] / (model.V_forcer * 1e-9) * cfg["motor"]["c_specific"] * 1e-9
        elif mat == "water":
            continue
        else:
            rc = mats[mat]["rho"] * mats[mat]["c"] * 1e-9
        Ci = fem.capacity(model.tets[i], model.vol[i], np.full(len(model.tets[i]), rc), model.offset[i], n)
        C = Ci if C is None else C + Ci
    K = model.matrix(p)
    mo = cfg["motor"]
    cur = p.get("current", mo["current"])
    if T0 is None:
        T = np.full(n, p["t_air"])
        T[:] = p["t_in"] if abs(p["t_in"] - p["t_air"]) < 1e-9 else p["t_air"]
    else:
        T = T0.copy()
    fi = model.index["forcer"]
    edges, tw = model.water_temps(T, p)
    still = p["flow"] <= 0
    if still:
        # no flow: the still water is part of the unknowns (no heat capacity)
        K, edges, keep = model.still_water(p)
        C = sp.block_diag([C, sp.csr_matrix((len(keep), len(keep)))]).tocsr()
        T = np.concatenate([T, tw[keep]])
        zero = lambda s: np.zeros(len(s))

    def loss(T):
        t_coil = model.body_T(T, fi).max()
        return 1.5 * cur ** 2 * (mo["r_ll_25"] + (mo["r_ll_120"] - mo["r_ll_25"]) * (t_coil - 25.0) / 95.0)
    P = loss(T) if T0 is not None else 1.5 * cur ** 2 * mo["r_ll_25"]
    if plan is None:
        plan = [(10.0, 6), (60.0, 9), (240.0, 12), (900.0, int((t_end - 3540.0) / 900.0))]
    t = 0.0
    hist = []
    on, t_trip = True, None

    def record():
        s = {"t": t, "P": P, "water_out": float(tw[-1])}
        for i, nm in enumerate(model.names):
            Tb = model.body_T(T, i)
            s[nm + "_max"] = float(Tb.max())
            s[nm + "_mean"] = float(Tb.mean())
        hist.append(s)
    record()
    for dt, steps in plan:
        A = (C / dt + K).tocsr()
        solve = fem.solver(A)
        for _ in range(steps):
            if still:
                b = C @ T / dt + np.concatenate([model.loads(p, zero, P), np.zeros(len(keep))])
            else:
                b = C @ T / dt + model.loads(p, model.water_fn(edges, tw), P)
            T = solve(b, x0=T)
            t += dt
            if still:
                tw = model.still_tw(T, edges, keep, p["t_in"])
            else:
                edges, tw = model.water_temps(T, p)
            if on and trip_c is not None and model.body_T(T, fi).max() >= trip_c:
                on, t_trip = False, t
                log("warm-up: the coil reached %.1f C after %.0f s: motor stopped" % (trip_c, t))
            P = loss(T) if on else 0.0
            record()
        log("warm-up: %.0f s, coil %.2f C" % (t, hist[-1]["forcer_max"]))
    if trip_c is not None:
        return {"history": hist, "t_trip_s": t_trip, "T_end": T[:n]}
    return hist


SCENARIO_KEYS = ("current", "t_in", "t_air", "table", "balls", "forcer_face", "metal_bolted", "resin_block",
                 "emissivity", "h_scale")


def scenario_growth(cfg, geom, gdir, model, T, t_ref):
    """Thermal growth of one scenario, on the coarser growth mesh (as main())."""
    mech = Model(cfg, geom, gdir, scale={"_default": cfg["mesh"]["mech_scale"], "cooling_block": 1.0,
                                         "water": 1.0})
    Tm = np.zeros(mech.n)
    for i, nm in enumerate(mech.names):
        j = model.index[nm]
        Tm[mech.offset[i]:mech.offset[i] + len(mech.xyz[i])] = fem.interp_tet(
            model.xyz[j], model.tets[j], model.body_T(T, j), mech.xyz[i])
    out = {}
    for label, soft in (("forcer_tied", False), ("forcer_slides", True)):
        u = mechanics(mech, Tm, t_ref, "free", soft_forcer=soft)
        out[label] = mech_summary(mech, u, Tm, t_ref)
        log("growth (%s): lift %.1f um, read head %.1f um, block stress %.2f MPa" % (
            label, out[label]["top_lift_um"], out[label]["read_head_minus_scale_um"],
            out[label]["cooling_block_vm_MPa"]["max"]))
    return out


def run_scenarios(names, model, cfg, geom, gdir, flow_main):
    """Run the scenarios of scenarios.toml named in THERMAL_SCENARIO.

    Writes simulation/results/forcer-cooling-thermal/scenarios/thermal_<name>.json."""
    with open(os.path.join(ROOT, "simulation", "cases", CASE, "scenarios.toml"), "rb") as f:
        scn = tomllib.load(f)
    by_name = {s["name"]: s for s in scn["scenario"]}
    unknown = [n for n in names if n not in by_name]
    if unknown:
        raise SystemExit("ERROR: no scenario %s in scenarios.toml (there are: %s)"
                         % (", ".join(unknown), ", ".join(by_name)))
    out_dir = os.path.join(ROOT, "simulation", "results", CASE, "scenarios")
    os.makedirs(out_dir, exist_ok=True)
    for name in names:
        d = dict(scn.get("defaults", {}))
        d.update(by_name[name])
        kind = d.get("kind", "steady")
        flow = d.get("flow_lpm", flow_main)
        kw = {k: d[k] for k in SCENARIO_KEYS if k in d}
        p = params(cfg, flow, **kw)
        trip = d.get("trip_c")
        log("scenario %s (%s): flow %.3f l/min, %s" % (name, kind, flow, kw))
        res = {"name": name, "description": d.get("description", ""), "kind": kind, "inputs": d, "params": p}
        out_json = os.path.join(out_dir, "thermal_%s.json" % name)
        if kind == "steady":
            r = model.steady(p)
            res.update(model.summary(r, p))
            res["over_trip_K"] = res["coil_max"] - trip if trip is not None else None
            # the temperature field, for the 3D view of the results page (not committed)
            np.savez_compressed(os.path.join(ROOT, "simulation", "results", CASE, "exports",
                                             "scenario_%s.npz" % name), T=r["T"])
            if d.get("growth") and not os.environ.get("THERMAL_NO_GROWTH"):
                res["growth"] = scenario_growth(cfg, geom, gdir, model, r["T"], cfg["air"]["t_air"])
            elif d.get("growth") and os.path.exists(out_json):
                # THERMAL_NO_GROWTH: keep the growth of the last full run
                with open(out_json) as fh:
                    old = json.load(fh)
                if "growth" in old:
                    res["growth"] = old["growth"]
        elif kind == "pump-stops":
            p0 = params(cfg, flow_main, **kw)
            r0 = model.steady(p0)
            res["start"] = model.summary(r0, p0)
            # 20 s steps to 5 min (the coil sensor trips in this time), 60 s to 20 min, then 300 s
            plan = [(20.0, 15), (60.0, 15), (300.0, max(0, int((d.get("t_end_s", 7200.0) - 1200.0) / 300.0)))]
            tr = transient(model, p, T0=r0["T"], trip_c=trip, plan=plan)
            res["t_trip_s"] = tr["t_trip_s"]
            res["history"] = tr["history"]
            res["peak"] = {k[:-4]: max(h[k] for h in tr["history"]) for k in tr["history"][0] if k.endswith("_max")}
        elif kind == "derate":
            # With the copper loss held fixed the model is linear: each
            # temperature is a + b P. Two solves give a and b for the coil.
            mo = cfg["motor"]
            c0 = []
            solve = fem.solver(model.matrix(p)) if p["flow"] > 0 else None   # no flow: steady() builds its own
            i0 = p.get("current", mo["current"])
            T = None
            for i_try in (i0, 0.8 * i0):
                r = model.steady(dict(p, current=i_try), solve=solve, T_init=T)
                T = r["T"]
                c0.append((r["P"], float(model.body_T(T, model.index["forcer"]).max())))
            (P1, T1), (P2, T2) = c0
            b = (T2 - T1) / (P2 - P1)
            P_max = P1 + (trip - T1) / b
            r_trip = mo["r_ll_25"] + (mo["r_ll_120"] - mo["r_ll_25"]) * (trip - 25.0) / 95.0
            i_max = math.sqrt(P_max / (1.5 * r_trip))
            p2 = params(cfg, flow, **dict(kw, current=i_max))
            r = model.steady(p2, solve=solve)
            res.update(model.summary(r, p2))
            res["current_max"] = i_max
            res["force_max_N"] = i_max * mo["force_constant"]
            log("derated: %.3f A (%.0f N), coil %.2f C" % (i_max, res["force_max_N"], res["coil_max"]))
        if "coil_max" in res:
            log("%s: coil %.2f C, carriage-bottom max %.2f C, cooling block max %.2f C, balance %.3f %%" % (
                name, res["coil_max"], res["bodies"]["carriage_bottom"]["max"],
                res["bodies"]["cooling_block"]["max"], res["balance"]["error_pct"]))
        with open(out_json, "w") as f:
            json.dump(res, f, indent=1)
        log("wrote scenarios/thermal_%s.json" % name)


def main():
    cfg, geom, gdir = load()
    scale = float(os.environ.get("THERMAL_MESH_SCALE", "1.0"))
    quick = os.environ.get("THERMAL_QUICK", "") == "1"
    out_dir = os.path.join(ROOT, "simulation", "results", CASE)
    # Mesh check: refine the parts where the temperature changes fast. The
    # other parts keep their mesh (carriage-top is hard to mesh finer).
    mscale = scale if scale == 1.0 else {"_default": 1.0, "carriage_bottom": scale, "forcer": scale,
                                         "cooling_block": scale, "water": scale, "base": scale}
    model = Model(cfg, geom, gdir, scale=mscale)
    flow, pump_name, op = main_flow(cfg)
    model.calibrate_forcer(params(cfg, flow))
    log("main flow %.3f l/min per axis (%s)" % (flow, pump_name))
    scen = os.environ.get("THERMAL_SCENARIO", "").strip()
    if scen:
        run_scenarios([s.strip() for s in scen.split(",") if s.strip()], model, cfg, geom, gdir, flow)
        return
    t_ref = cfg["air"]["t_air"]

    results = {"flow_main": flow, "pump_main": pump_name, "operating_point": op,
               "mesh": {nm: {"nodes": len(x), "elements": len(t)} for nm, x, t in
                        zip(model.names, model.xyz, model.tets)},
               "mesh_scale": scale, "removed_faces": model.removed_faces,
               "k_forcer": model.k_forcer * 1000, "calibration": model.calibration, "water_path_mm": model.s_total,
               "wetted_area_mm2": model.wet_area, "forcer_face_area_mm2": model.forcer_face_area,
               "forcer_wet_area_mm2": model.forcer_wet_area, "V_forcer_mm3": model.V_forcer}
    face_area = {}
    for i, nm in enumerate(model.names):
        fc = model.fclass[i]
        face_area[nm] = {k: float(model.faces[i]["area"][fc["kind"] == k].sum())
                         for k in ("air", "contact", "gap", "water", "table", "table_gap")}
    results["face_area_mm2"] = face_area

    p_main = params(cfg, flow)
    log("steady state, main case")
    main_res = model.steady(p_main)
    results["main"] = {"params": p_main, **model.summary(main_res, p_main),
                       "water_profile": {"s": main_res["s"][::8].tolist(), "T": main_res["tw"][::8].tolist()}}
    log("coil %.2f C, face %.2f C, water out %.2f C, loss %.1f W, balance %.3f %%" % (
        results["main"]["coil_max"], results["main"]["forcer_face_mean"], results["main"]["water_out"],
        main_res["P"], results["main"]["balance"]["error_pct"]))
    fields = {"T_main": main_res["T"]}

    if scale != 1.0 or quick:
        # mesh check: committed; quick test run: only in the ignored exports folder
        name = "thermal_mesh_s%g.json" % scale if scale != 1.0 else os.path.join("exports", "thermal_quick.json")
        with open(os.path.join(out_dir, name), "w") as f:
            json.dump(results, f, indent=1)
        if scale != 1.0:
            return

    log("thermal growth, main case: coarser mesh for the growth solve")
    mech_scale = {"_default": cfg["mesh"]["mech_scale"], "cooling_block": 1.0, "water": 1.0}
    mech = Model(cfg, geom, gdir, scale=mech_scale)
    # temperatures onto the growth mesh, inside the thermal elements of each part
    Tm = np.zeros(mech.n)
    for i, nm in enumerate(mech.names):
        j = model.index[nm]
        Tm[mech.offset[i]:mech.offset[i] + len(mech.xyz[i])] = fem.interp_tet(
            model.xyz[j], model.tets[j], model.body_T(main_res["T"], j), mech.xyz[i])
    results["mech_mesh"] = {nm: {"nodes": len(x), "elements": len(t)} for nm, x, t in
                            zip(mech.names, mech.xyz, mech.tets)}
    results["mech_removed_faces"] = mech.removed_faces

    def to_thermal(um):
        out = np.zeros((model.n, 3))
        for i, nm in enumerate(model.names):
            j = mech.index[nm]
            out[model.offset[i]:model.offset[i] + len(model.xyz[i])] = fem.interp_tet(
                mech.xyz[j], mech.tets[j], um[mech.offset[j]:mech.offset[j] + len(mech.xyz[j])], model.xyz[i])
        return out
    u = mechanics(mech, Tm, t_ref, "free")
    results["mech_main"] = mech_summary(mech, u, Tm, t_ref)
    fields["u_main"] = to_thermal(u)
    u2 = mechanics(mech, Tm, t_ref, "clamped")
    results["mech_clamped"] = mech_summary(mech, u2, Tm, t_ref)
    fields["u_clamped"] = to_thermal(u2)
    u3 = mechanics(mech, Tm, t_ref, "free", soft_forcer=True)
    results["mech_soft_forcer"] = mech_summary(mech, u3, Tm, t_ref)
    del mech, u, u2, u3
    log("carriage-top lift %.2f um, pitch %.1f urad, roll %.1f urad" % (
        results["mech_main"]["top_lift_um"], results["mech_main"]["top_pitch_urad"],
        results["mech_main"]["top_roll_urad"]))

    if not quick:
        c = cfg["contact"]
        jobs = [("transient", "warm-up", p_main)]
        for q in cfg["water"]["flows_sweep"]:
            jobs.append(("flow %.2f l/min" % q, "flow", params(cfg, q)))
        for tw in cfg["water"]["t_in_sweep"]:
            if tw != cfg["water"]["t_in"]:
                jobs.append(("water in %.0f C" % tw, "water in", params(cfg, flow, t_in=tw)))
        mo = cfg["motor"]
        for cur in cfg["motor"]["current_sweep"]:
            jobs.append(("current %.2f A (%.0f N)" % (cur, cur * mo["force_constant"]), "current",
                         params(cfg, flow, current=cur)))
        for ta in cfg["air"]["t_air_sweep"]:
            if ta != cfg["air"]["t_air"]:
                jobs.append(("air %.0f C" % ta, "air", params(cfg, flow, t_air=ta)))
        for key in ("forcer_face", "metal_bolted", "resin_block", "balls", "table"):
            lo, hi = c[key + "_range"]
            jobs.append(("%s low (%g W/m2K)" % (key, lo), "contact", params(cfg, flow, **{key: lo})))
            jobs.append(("%s high (%g W/m2K)" % (key, hi), "contact", params(cfg, flow, **{key: hi})))
        jobs.append(("anodised surfaces", "surface", params(cfg, flow, emissivity=cfg["air"]["emissivity_anodised"])))
        jobs.append(("water film x 0.5", "water film", params(cfg, flow, h_scale=0.5)))
        jobs.append(("water film x 2", "water film", params(cfg, flow, h_scale=2.0)))
        mats = cfg["materials"]
        jobs.append(("7075 k -10 %", "alloy", params(cfg, flow, k_al=0.9 * mats["al7075"]["k"])))
        for pump in cfg["pump"]:
            opp = hydraulics.operating_point(cfg, pump)
            jobs.append(("pump: %s" % pump["name"], "pump", params(cfg, opp["q_axes"][0])))

        def do(job):
            label, group, p = job
            if label == "transient":
                return {"transient": transient(model, p)}
            r = model.steady(p, T_init=main_res["T"])
            s = model.summary(r, p)
            log("sweep %-34s coil %.2f C, block max %.2f C" % (label, s["coil_max"],
                                                               s["bodies"]["cooling_block"]["max"]))
            return {"label": label, "group": group,
                    "params": {k: v for k, v in p.items() if not callable(v)}, **s}

        # Run the cases in a few forked processes at the same time. Each one
        # writes its results to a file; the parent collects them in order.
        n_proc = int(os.environ.get("THERMAL_PROCS", "3"))
        tmp = os.path.join(out_dir, "exports", "jobs")
        os.makedirs(tmp, exist_ok=True)
        pids = []
        for w in range(n_proc):
            pid = os.fork()
            if pid == 0:
                try:
                    for k in range(w, len(jobs), n_proc):
                        out = do(jobs[k])
                        with open(os.path.join(tmp, "job_%03d.json" % k), "w") as fh:
                            json.dump(out, fh)
                finally:
                    os._exit(0)
            pids.append(pid)
        for pid in pids:
            os.waitpid(pid, 0)
        sweeps = []
        for k, job in enumerate(jobs):
            path = os.path.join(tmp, "job_%03d.json" % k)
            if not os.path.exists(path):
                raise SystemExit("ERROR: case '%s' did not finish" % job[0])
            with open(path) as fh:
                out = json.load(fh)
            if "transient" in out:
                results["transient"] = out["transient"]
            else:
                sweeps.append(out)
        results["sweeps"] = sweeps

    np.savez_compressed(os.path.join(out_dir, "exports", "fields.npz"),
                        names=np.array(model.names), offsets=np.array(model.offset),
                        X=model.X, **{"tets_%d" % i: t for i, t in enumerate(model.tets)},
                        **{"tri_%d" % i: f["tri"] for i, f in enumerate(model.faces)},
                        **{"kind_%d" % i: model.fclass[i]["kind"].astype(str) for i in range(len(model.names))},
                        wxyz=model.wxyz, wtri=model.wfaces["tri"], s_water=model.s_water,
                        **fields)
    name = os.path.join("exports", "thermal_quick.json") if quick else "thermal.json"
    with open(os.path.join(out_dir, name), "w") as f:
        json.dump(results, f, indent=1)
    log("Done: %s" % os.path.join(out_dir, name))


if not os.environ.get("THERMAL_NO_MAIN"):
    main()
