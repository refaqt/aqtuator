# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Fast 3D model of the seal strip in the carriage: a thin elastic sheet on a grid.

Why this file exists: the CalculiX shell model (strip_fe.py) needs about an hour for one
run. This solver needs about a minute, so the page and the optimiser can use it. It is
checked against CalculiX and against the side-view beam model (checks.py).

What it models (quarter model: half the width, and from the carriage middle to the strip
clamp in front; both cuts are symmetry planes):

- the strip as a thin sheet that bends, twists and stretches, with large deflection;
- rollers 1 and 2 as rigid cylinders that touch the strip only over their sleeve length
  (rollers 4 and 3 are their mirror images);
- optional: a third sleeve on the line of roller 1, in the middle of the width (geometry
  "roller_mid"), and the same on the line of roller 2 (geometry "roller2_mid", with a pocket in
  carriage-bottom). The model holds half of each, because the middle of the stage is a cut;
- optional: carriage-top and carriage-bottom faces, the base ledge and magnet strip under
  the strip edge, gravity;
- optional (geometry "edge_hold"): from the end clamp to edge_hold_to (the carriage end face since
  2026-12-15) the strip edge stays on the magnet strips of the base, up and down. The pull this
  needs is in the results ("hold"). Behind that line the magnets pull with magnet_pull;
- the pull as one force on the clamped end (the end stays straight), or as an even force
  (to compare with strip_fe.py).

Method: the sheet energy is written with finite differences on the grid nodes.
Stretching uses the exact (Green-Lagrange) strain, so slopes of 20 degrees are no
problem. Bending uses the curvature along the surface normal; the normal is taken from
the last iteration. Contact is a stiff one-sided spring (penalty). Each load step is
solved with Newton's method and a line search. Roller 2 and carriage-bottom start below
the flat strip and rise into place, as in strip_fe.py.

Coordinates: mm, N, MPa. X along the travel from the carriage end face, positive into
the carriage. s across, from the middle of the stage (s = 0) to the strip edge. Z up;
w = 0 is the flat strip (its middle plane at base_top_z - t/2).
"""
import json
import math
import os

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

G_ACC = 9.81e-3          # N per gram... here: m/s2 * 1e-3, with density in g/mm3 -> N/mm3
HERE = os.path.dirname(os.path.abspath(__file__))
_FACES = {}


# -- the carriage faces -----------------------------------------------------------
# One place for the shape of carriage-top and carriage-bottom, used by the solver (contact)
# and by design.py (the room to each face).

def top_surface(g, x):
    """Underside of carriage-top at x: flat to roller 1, then the slope, then the ceiling.
    The slope ends at top_slope_end_x with a step up to the ceiling (CAD of 2026-12-14).
    Returns the height and where the slope is."""
    tan = math.tan(math.radians(g["slope_deg"]))
    xk = g["roller1_x"]
    xe = g.get("top_slope_end_x", math.inf)
    zs = g["top_under_z"] + tan * (x - xk)
    on_slope = (x > xk) & (x < xe) & (zs < g["ceiling_z"])
    zt = np.where(x <= xk, g["top_under_z"], np.where(on_slope, zs, g["ceiling_z"]))
    return zt, on_slope


def bottom_surface(g, x, down=0.0):
    """Top of carriage-bottom at x: the slope, then the top face. down: how far it still
    sits below its place while it rises in (see Strip.solve). Returns the height and where
    the slope is."""
    tan = math.tan(math.radians(g["slope_deg"]))
    zb = np.minimum(g["bottom_flat_z"], g["bottom_slope_z0"] + tan * (x - g["bottom_slope_x0"])) - down
    return zb, zb < g["bottom_flat_z"] - down - 1e-12


def face_map(g):
    """The map of the CAD faces named by g["faces"] (cad_faces.json, made by cad_faces.py),
    or None: then every face counts as whole."""
    name = g.get("faces")
    if not name:
        return None
    path = name if os.path.isabs(name) else os.path.join(HERE, name)
    if path not in _FACES:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        m = {k: d[k] for k in ("x0", "dx", "nx", "y0", "dy", "ny")}
        for part in ("bottom", "top"):
            m[part] = np.array([[c == "1" for c in row] for row in d[part]], dtype=bool)
        _FACES[path] = m
    return _FACES[path]


def face_there(g, part, x, Y):
    """True where the face of part ("top" or "bottom") is there in the CAD at x (from the
    carriage end face) and Y (assembly), on the nearest point of the map. Outside the map,
    and without a map: True."""
    x, Y = np.broadcast_arrays(np.asarray(x, float), np.asarray(Y, float))
    out = np.ones(x.shape, dtype=bool)
    m = face_map(g)
    if m is None:
        return out
    i = np.rint((x - m["x0"]) / m["dx"]).astype(int)
    j = np.rint((Y - m["y0"]) / m["dy"]).astype(int)
    ok = (i >= 0) & (i < m["nx"]) & (j >= 0) & (j < m["ny"])
    out[ok] = m[part][j[ok], i[ok]]
    return out


def segments(spec):
    """Coordinates from a list of [a, b, h] pieces: from a to b, about h apart."""
    pts = []
    for a, b, h in spec:
        n = max(1, int(round((b - a) / h)))
        seg = np.linspace(a, b, n + 1)
        pts.extend(seg if not pts else seg[1:])
    return np.array(pts)


def default_grid(g, front, h=1.0, edge_h=None):
    """Grid lines: fine near the rollers (h along the travel), coarser elsewhere, and
    0.35 h in a band around each roller: the strip touches a roller only at grid nodes,
    so wide cells would let it cut through the round surface (1 mm cells on a 5 mm
    radius: 0.025 mm). The zones snap to whole millimetres, so a small move of a roller
    keeps the grid and a solved strip can start the next solve (warm start).

    Across the strip the lines are edge_h apart at the two ends of the roller sleeve and
    grow from there (by 30 % of the distance) to the normal spacing. The support of the
    strip ends at a sleeve end, so the bending there needs a fine grid (checks.py --edge)."""
    half = g["strip_y_max"] - g["y_mid"]
    r0 = g["roller_y"][0] - g["y_mid"]
    x1, x2, rr = g["roller1_x"], g["roller2_x"], g["roller_r"]
    xa = math.floor((x1 - 12.0) / 5.0) * 5.0
    xb = min(math.ceil((x2 + 12.0) / 5.0) * 5.0, g["x_mid"] - 5.0)
    band = lambda x: (max(xa, math.floor((x - rr - 1.0) / 2.0) * 2.0), min(xb, math.ceil((x + rr + 1.0) / 2.0) * 2.0))
    (a1, b1), (a2, b2) = band(x1), band(x2)
    spec = [[-front, -30.0, 6.0 * h], [-30.0, xa, 2.0 * h], [xa, a1, h], [a1, b1, 0.35 * h]]
    if a2 > b1:
        spec += [[b1, a2, h], [a2, b2, 0.35 * h]]
    else:
        spec[-1][1] = b2
    spec += [[b2, xb, h], [xb, g["x_mid"], 2.5 * h]]
    xs = segments([sp_ for sp_ in spec if sp_[1] > sp_[0] + 1e-9])
    ends = [g["roller_y"][0] - g["y_mid"], g["roller_y"][1] - g["y_mid"]]
    if g.get("roller_mid") or g.get("roller2_mid"):   # the end of a middle sleeve (roller 1 or 2)
        ends.append(0.5 * g["roller_mid_len"])
    he = min(1.2 * h, edge_h or 1.2 * h)

    def size(y):
        far = 5.0 * h if y < r0 - 14.0 else (2.0 * h if y < r0 - 4.0 else 1.2 * h)
        return min(far, he + 0.3 * min(abs(y - e) for e in ends))
    ys = [0.0]
    pins = [e for e in ends if 0.0 < e < half]
    if g.get("edge_hold") and g.get("magnet_y"):
        # a line on each edge of the magnet band, so a coarse grid also has nodes that are held
        pins += [m - g["y_mid"] for m in g["magnet_y"] if 0.0 < m - g["y_mid"] < half - 1e-6]
    pins = sorted(set(round(e, 6) for e in pins)) + [half]
    for pin in pins:                       # march to each sleeve end, so a line lies on it
        a = ys[-1]
        pts = [a]
        while pts[-1] < pin - 1e-9:
            pts.append(pts[-1] + size(pts[-1]))
        n = max(1, len(pts) - 1)
        if pts[-1] - pin > 0.5 * size(pin) and n > 1:
            n -= 1
        # stretch the marched points to end exactly on the pin
        raw = np.array(pts[:n + 1])
        raw = a + (raw - a) * (pin - a) / (raw[-1] - a)
        ys.extend(raw[1:].tolist())
    return xs, np.array(ys)


def _trib(c):
    """Tributary length of each grid line: half the cell on each side."""
    h = np.diff(c)
    t = np.zeros(len(c))
    t[:-1] += h / 2
    t[1:] += h / 2
    return t


class Strip:
    """The sheet, its supports and its solver. See solve()."""

    def __init__(self, cfg, xs=None, ys=None, h=1.0):
        self.cfg = cfg
        g, st = cfg["geometry"], cfg["strip"]
        self.g = g
        self.t = float(st["t"])
        self.E, self.nu = float(st["E"]), float(st["nu"])
        self.T = float(st["pull_n"])
        self.rho = float(st.get("rho", 7.9e-3))            # g/mm3
        o = cfg.get("options", {})
        self.opt = {"carriage": True, "base": True, "gravity": True, "front_mode": "clamp",
                    "back_flat": False, "front": 108.5, "kc": 200.0, "lift_start": 12.5,
                    **o}
        if xs is None:
            xs, ys = default_grid(g, self.opt["front"], h, self.opt.get("edge_h"))
        self.xs, self.ys = np.asarray(xs, float), np.asarray(ys, float)
        self.nx, self.ny = len(self.xs), len(self.ys)
        self.N = self.nx * self.ny
        self.X = np.repeat(self.xs, self.ny)
        self.S = np.tile(self.ys, self.nx)
        self.tx, self.ty = _trib(self.xs), _trib(self.ys)
        self.area = np.outer(self.tx, self.ty).ravel()
        self.C = self.E * self.t / (1 - self.nu ** 2)
        self.D = self.E * self.t ** 3 / (12 * (1 - self.nu ** 2))
        self.q = np.zeros(3 * self.N)
        # nodes held on the magnet strips (geometry "edge_hold"): the magnet band, from the end clamp
        # to edge_hold_to. design.py sets the carriage end face (decision 2026-12-15: the magnets
        # touch the strip in front of the carriage only); before, the front of the sleeves of
        # rollers 1. Never further: behind that line a hold carries the load of rollers 1
        Y0 = self.S + g["y_mid"]
        self.held = np.zeros(self.N, bool)
        if self.opt["base"] and g.get("edge_hold") and g.get("magnet_y"):
            self.held = (Y0 >= g["magnet_y"][0] - 1e-6) & (Y0 <= g["magnet_y"][1] + 1e-6) & (self.X <= g.get("edge_hold_to", g["roller1_x"] - g["roller_r"]) + 1e-9)
        self._topology()
        self._dofs()
        self.report = {}
        self.tick = None                # tick(share done or None): progress, and the place to stop

    # -- grid bookkeeping -------------------------------------------------------
    def nid(self, i, j):
        return i * self.ny + j

    def _topology(self):
        nx, ny = self.nx, self.ny
        I, J = np.meshgrid(np.arange(nx), np.arange(ny), indexing="ij")
        n = (I * ny + J)
        hx, hy = np.diff(self.xs), np.diff(self.ys)
        # edges along X and along s: node pairs, length, tributary area
        self.ex = np.stack([n[:-1, :].ravel(), n[1:, :].ravel()], 1)
        self.ex_h = np.repeat(hx, ny)
        self.ex_a = np.outer(hx, self.ty).ravel()
        self.ey = np.stack([n[:, :-1].ravel(), n[:, 1:].ravel()], 1)
        self.ey_h = np.tile(hy, nx)
        self.ey_a = np.outer(self.tx, hy).ravel()
        # cells: nodes (i,j) (i+1,j) (i,j+1) (i+1,j+1)
        self.cell = np.stack([n[:-1, :-1].ravel(), n[1:, :-1].ravel(), n[:-1, 1:].ravel(), n[1:, 1:].ravel()], 1)
        self.c_hx = np.repeat(hx, ny - 1)
        self.c_hy = np.tile(hy, nx - 1)
        self.c_a = self.c_hx * self.c_hy
        self.sx = np.array([-1.0, 1.0, -1.0, 1.0])
        self.sy = np.array([-1.0, -1.0, 1.0, 1.0])
        self._bending_stencils()

    def _bending_stencils(self):
        """Second-difference stencils as lists (row, node, coefficient, mirror sign per
        component). A neighbour beyond a symmetry plane is the mirror image of the
        inner neighbour: across the X plane u changes sign, across the s plane v does."""
        nx, ny, xs, ys = self.nx, self.ny, self.xs, self.ys
        rows_xx, rows_yy = [], []
        for i in range(1, nx):
            h1 = xs[i] - xs[i - 1]
            h2 = xs[i + 1] - xs[i] if i < nx - 1 else h1
            cm, c0, cp = 2 / (h1 * (h1 + h2)), -2 / (h1 * h2), 2 / (h2 * (h1 + h2))
            for j in range(ny):
                r = self.nid(i, j)
                ent = [(self.nid(i - 1, j), cm, (1, 1, 1)), (r, c0, (1, 1, 1))]
                ent.append((self.nid(i + 1, j), cp, (1, 1, 1)) if i < nx - 1 else
                           (self.nid(i - 1, j), cp, (-1, 1, 1)))
                rows_xx.append((r, ent))
        for j in range(0, ny - 1):
            h2 = ys[j + 1] - ys[j]
            h1 = ys[j] - ys[j - 1] if j > 0 else h2
            cm, c0, cp = 2 / (h1 * (h1 + h2)), -2 / (h1 * h2), 2 / (h2 * (h1 + h2))
            for i in range(nx):
                r = self.nid(i, j)
                ent = [(r, c0, (1, 1, 1)), (self.nid(i, j + 1), cp, (1, 1, 1))]
                ent.append((self.nid(i, j - 1), cm, (1, 1, 1)) if j > 0 else
                           (self.nid(i, j + 1), cm, (1, -1, 1)))
                rows_yy.append((r, ent))

        def pack(rows):
            R = np.array([r for r, ent in rows for _ in ent])
            Nn = np.array([e[0] for r, ent in rows for e in ent])
            Cc = np.array([e[1] for r, ent in rows for e in ent])
            Sg = np.array([e[2] for r, ent in rows for e in ent], float)
            return R, Nn, Cc, Sg
        self.sxx = pack(rows_xx)
        self.syy = pack(rows_yy)

    def _dofs(self):
        """Free unknowns. The clamp rows (first two X rows) do not move in v and w, and
        share one u (front_mode 'clamp') or keep their own u ('force'). Symmetry: u = 0
        on the carriage middle, v = 0 on the stage middle."""
        nx, ny, N = self.nx, self.ny, self.N
        m = -np.ones(3 * N, int)             # dof -> free index, -1 fixed
        fixed = np.zeros(3 * N, bool)
        n = np.arange(N).reshape(nx, ny)
        fixed[3 * n[:2, :].ravel() + 1] = True
        fixed[3 * n[:2, :].ravel() + 2] = True
        fixed[3 * n[-1, :] + 0] = True
        fixed[3 * n[:, 0] + 1] = True
        if self.opt["back_flat"]:
            fixed[3 * n[-1, :] + 2] = True
        tied = np.zeros(3 * N, bool)
        if self.opt["front_mode"] == "clamp":
            tied[3 * n[:2, :].ravel()] = True
        free = ~fixed & ~tied
        k = int(free.sum())
        m[free] = np.arange(k)
        if tied.any():
            m[tied] = k
            k += 1
        self.map, self.nfree = m, k
        rows = np.nonzero(m >= 0)[0]
        self.Tm = sp.csr_matrix((np.ones(len(rows)), (rows, m[rows])), shape=(3 * N, k))
        self.back_w = 3 * n[-1, :] + 2

    # -- energy pieces -------------------------------------------------------------
    def _pos(self, q):
        P = q.reshape(self.N, 3).copy()
        P[:, 0] += self.X
        P[:, 1] += self.S
        return P

    def _quad(self, nodes, eps, G, cmat, k, trip, grad):
        """Add 0.5 k eps^2 for a set of elements. nodes (ne, m); G (ne, m, 3) the
        derivative of eps to the node positions; cmat (ne, m, m) its second derivative
        (times the unit matrix). Returns the energy."""
        m = nodes.shape[1]
        f = (k * eps)[:, None, None] * G
        np.add.at(grad, (3 * nodes[:, :, None] + np.arange(3)).ravel(), f.ravel())
        dof = (3 * nodes[:, :, None] + np.arange(3)).reshape(len(nodes), 3 * m)
        Gf = G.reshape(len(nodes), 3 * m)
        H = k[:, None, None] * Gf[:, :, None] * Gf[:, None, :]
        geo = (k * eps)[:, None, None] * cmat
        idx = np.arange(3)
        for a in range(m):
            for b in range(m):
                H[:, 3 * a + idx, 3 * b + idx] += geo[:, a, b][:, None]
        trip.append((np.repeat(dof, 3 * m, axis=1).ravel(), np.tile(dof, (1, 3 * m)).ravel(), H.ravel()))
        return 0.5 * float(np.sum(k * eps * eps))

    def _membrane(self, P, trip, grad):
        C, nu = self.C, self.nu
        E = 0.0
        for e, h, a in ((self.ex, self.ex_h, self.ex_a), (self.ey, self.ey_h, self.ey_a)):
            av = (P[e[:, 1]] - P[e[:, 0]]) / h[:, None]
            eps = 0.5 * (np.einsum("ij,ij->i", av, av) - 1)
            G = np.stack([-av / h[:, None], av / h[:, None]], 1)
            cm = np.array([[1.0, -1.0], [-1.0, 1.0]])[None] / (h * h)[:, None, None]
            E += self._quad(e, eps, G, cm, C * (1 - nu) * a, trip, grad)
        c = self.cell
        Pc = P[c]                                           # (nc, 4, 3)
        ax = np.einsum("n,enk->ek", self.sx, Pc) / (2 * self.c_hx[:, None])
        ay = np.einsum("n,enk->ek", self.sy, Pc) / (2 * self.c_hy[:, None])
        gx = self.sx[None, :, None] / (2 * self.c_hx[:, None, None])
        gy = self.sy[None, :, None] / (2 * self.c_hy[:, None, None])
        cxx = np.outer(self.sx, self.sx)[None] / (4 * self.c_hx ** 2)[:, None, None]
        cyy = np.outer(self.sy, self.sy)[None] / (4 * self.c_hy ** 2)[:, None, None]
        cxy = (np.outer(self.sx, self.sy) + np.outer(self.sy, self.sx))[None] / (4 * self.c_hx * self.c_hy)[:, None, None]
        s = 0.5 * (np.einsum("ij,ij->i", ax, ax) - 1) + 0.5 * (np.einsum("ij,ij->i", ay, ay) - 1)
        E += self._quad(c, s, gx * ax[:, None, :] + gy * ay[:, None, :], cxx + cyy, C * nu * self.c_a, trip, grad)
        gam = np.einsum("ij,ij->i", ax, ay)
        E += self._quad(c, gam, gx * ay[:, None, :] + gy * ax[:, None, :], cxy, C * (1 - nu) / 2 * self.c_a, trip, grad)
        self._cell_strain = (ax, ay)
        return E

    def _normals(self, P):
        Pg = P.reshape(self.nx, self.ny, 3)
        ax = np.gradient(Pg, self.xs, axis=0, edge_order=1)
        ay = np.gradient(Pg, self.ys, axis=1, edge_order=1)
        n = np.cross(ax, ay)
        n /= np.linalg.norm(n, axis=2, keepdims=True)
        return n.reshape(self.N, 3)

    def _bend_ops(self, nrm):
        N = self.N

        def op(st):
            R, Nn, Cc, Sg = st
            val = Cc[:, None] * Sg * nrm[R]
            return sp.csr_matrix((val.ravel(), (np.repeat(R, 3), (3 * Nn[:, None] + np.arange(3)).ravel())),
                                 shape=(N, 3 * N))
        Bxx, Byy = op(self.sxx), op(self.syy)
        c = self.cell
        nc = nrm[c].mean(axis=1)
        nc /= np.linalg.norm(nc, axis=1, keepdims=True)
        sg = np.array([1.0, -1.0, -1.0, 1.0])
        val = (sg[None, :, None] / self.c_a[:, None, None]) * nc[:, None, :]
        rows = np.repeat(np.arange(len(c)), 12)
        cols = (3 * c[:, :, None] + np.arange(3)).ravel()
        Bxy = sp.csr_matrix((val.ravel(), (rows, cols)), shape=(len(c), 3 * N))
        return Bxx, Byy, Bxy

    def _bending(self, q, nrm):
        D, nu = self.D, self.nu
        Bxx, Byy, Bxy = self._bend_ops(nrm)
        W = sp.diags(self.area)
        # the free edge row has no curvature across; weigh the travel curvature there as a beam
        K = D * (Bxx.T @ W @ Bxx + Byy.T @ W @ Byy + nu * (Bxx.T @ W @ Byy + Byy.T @ W @ Bxx)) \
            + 2 * (1 - nu) * D * (Bxy.T @ sp.diags(self.c_a) @ Bxy)
        f = K @ q
        return 0.5 * float(q @ f), f, K, (Bxx, Byy, Bxy)

    # -- supports ---------------------------------------------------------------
    def _surfaces(self):
        g = self.g
        tan = math.tan(math.radians(g["slope_deg"]))
        return tan

    def _contact(self, P, lam, trip, grad):
        """One-sided penalty springs. lam (0 to 1): how far roller 2 and carriage-bottom
        have risen into place. Returns the energy and the force on each body (z up)."""
        g, o, t = self.g, self.opt, self.t
        kc = o["kc"]
        zm = g["base_top_z"] - t / 2                       # height of the flat middle plane
        x, s, z = P[:, 0], P[:, 1], P[:, 2] + zm
        down = (1 - lam) * o["lift_start"]
        E = 0.0
        forces, fvec = {}, {}
        Fz = np.zeros(self.N)

        def add(name, gap, nvec, mask, k_area, both=False):
            """gap >= 0 allowed; nvec (n, 3) points from the body to the strip. both: the
            spring also pulls back (gap > 0), so the strip stays on the body."""
            nonlocal E
            act = mask if both else mask & (gap <= 1e-12)   # touching counts: its stiffness steadies the first step
            idx = np.nonzero(act)[0]
            if len(idx) == 0:
                forces[name] = 0.0
                fvec[name] = [0.0, 0.0]
                return
            k = k_area[idx]
            gp = gap[idx]
            nv = nvec[idx]
            f = (k * gp)[:, None] * nv                      # dE/dP
            np.add.at(grad, (3 * idx[:, None] + np.arange(3)).ravel(), f.ravel())
            H = k[:, None, None] * nv[:, :, None] * nv[:, None, :]
            dof = 3 * idx[:, None] + np.arange(3)
            trip.append((np.repeat(dof, 3, axis=1).ravel(), np.tile(dof, (1, 3)).ravel(), H.ravel()))
            E += 0.5 * float(np.sum(k * gp * gp))
            forces[name] = float(np.sum(-f[:, 2]))          # force of the body on the strip, z
            fvec[name] = [float(np.sum(-f[:, 0])), float(np.sum(-f[:, 2]))]   # and its x and z parts
            Fz[idx] += -f[:, 2]

        Y0 = self.S + g["y_mid"]
        on_roller = (Y0 >= g["roller_y"][0] - 1e-9) & (Y0 <= g["roller_y"][1] + 1e-9)
        # a round edge of radius re at each sleeve end: the roller face falls away by up to re
        re = float(g.get("roller_edge_r", 0.0))
        e = np.minimum(Y0 - g["roller_y"][0], g["roller_y"][1] - Y0)
        fall = np.where(e < re, re - np.sqrt(np.maximum(re * re - (re - np.maximum(e, 0.0)) ** 2, 0.0)), 0.0) if re > 0 else 0.0
        R = g["roller_r"] + t / 2 - fall
        ka = kc * self.area
        for name, xc, zc in (("ROLL1", g["roller1_x"], g["roller1_axis_z"]),
                             ("ROLL2", g["roller2_x"], g["roller2_axis_z"] - down)):
            dx, dz = x - xc, z - zc
            d = np.hypot(dx, dz)
            nv = np.stack([dx / d, np.zeros_like(d), dz / d], 1)
            add(name, d - R, nv, on_roller, ka)
        mid = bool(g.get("roller_mid"))
        mid2 = bool(g.get("roller2_mid"))
        # the middle sleeve of roller 1 or 2: from the middle of the stage (the cut) to half its
        # length; a round edge only at that outer end. The one of roller 2 rises with roller 2.
        for name, on, xc, zc in (("ROLL1M", mid, g["roller1_x"], g["roller1_axis_z"]),
                                 ("ROLL2M", mid2, g["roller2_x"], g["roller2_axis_z"] - down)):
            if not on:
                continue
            hm = 0.5 * g["roller_mid_len"]
            on_mid = np.abs(self.S) <= hm + 1e-9
            em = hm - np.abs(self.S)
            fm = np.where(em < re, re - np.sqrt(np.maximum(re * re - (re - np.maximum(em, 0.0)) ** 2, 0.0)), 0.0) if re > 0 else 0.0
            dx, dz = x - xc, z - zc
            d = np.hypot(dx, dz)
            nv = np.stack([dx / d, np.zeros_like(d), dz / d], 1)
            add(name, d - (g["roller_r"] + t / 2 - fm), nv, on_mid, ka)
        if o["carriage"]:
            tan = math.tan(math.radians(g["slope_deg"]))
            cosa = 1 / math.hypot(1, tan)
            Y0 = self.S + g["y_mid"]
            # carriage-top underside: flat to roller 1, then the slope, then a step up to the ceiling
            zt, sl = top_surface(g, x)
            c = np.where(sl, cosa, 1.0)
            nv = np.stack([np.where(sl, tan, 0.0) * c, np.zeros(self.N), -c], 1)
            rp = (x > g["roller_pocket_x"][0]) & (x < g["roller_pocket_x"][1]) & \
                 (((Y0 > g["roller_pocket_y"][0]) & (Y0 < g["roller_pocket_y"][1])) |
                  (mid & (Y0 > g["roller_mid_pocket_y"][0]) & (Y0 < g["roller_mid_pocket_y"][1])))
            add("CTOP", (zt - (z + t / 2)) * c, nv, (x >= g["wiper_pocket_x"]) & ~rp & face_there(g, "top", x, Y0), ka)
            # carriage-bottom: slope, then the flat top; it rises with roller 2
            zb, sl = bottom_surface(g, x, down)
            c = np.where(sl, cosa, 1.0)
            nv = np.stack([-np.where(sl, tan, 0.0) * c, np.zeros(self.N), c], 1)
            bp = (x > g["bottom_pocket_x"][0]) & (x < g["bottom_pocket_x"][1]) & \
                 (((Y0 > g["bottom_pocket_y"][0]) & (Y0 < g["bottom_pocket_y"][1])) |
                  (mid2 & (Y0 > g["roller_mid_pocket_y"][0]) & (Y0 < g["roller_mid_pocket_y"][1])))
            add("CBOT", ((z - t / 2) - zb) * c, nv, (x >= g["carriage_bottom_x0"]) & (Y0 <= g["bottom_y_max"]) & ~bp &
                face_there(g, "bottom", x, Y0), ka)
        if o["base"]:
            ledge = self.S + g["y_mid"] >= g["slot_y"] - 1e-9
            nv = np.tile(np.array([0.0, 0.0, 1.0]), (self.N, 1))
            held = self.held
            add("BASE", P[:, 2], nv, ledge & ~held, ka)
            # the strip edge on the magnet strips, from the end clamp to edge_hold_to: it stays on
            # the base, up and down (decision 2026-12-15). The pull this needs is a result.
            add("HOLD", P[:, 2], nv, held, ka, both=True)
        self._Fz = Fz
        self._fvec = fvec
        return E, forces

    def _loads(self, q, grad):
        """Gravity, the magnet pull on the edge, and the pull on the clamp. Returns the
        potential energy of these loads."""
        o, g = self.opt, self.g
        w = q[2::3]
        E = 0.0
        if o["gravity"]:
            p = self.rho * G_ACC * self.t * self.area
            grad[2::3] += p
            E += float(p @ w)
        if o["base"] and g.get("magnet_pull", 0) > 0:
            Y0 = self.ys + g["y_mid"]
            lo = np.concatenate([[Y0[0]], 0.5 * (Y0[:-1] + Y0[1:])])
            hi = np.concatenate([0.5 * (Y0[:-1] + Y0[1:]), [Y0[-1]]])
            wy = np.clip(np.minimum(hi, g["magnet_y"][1]) - np.maximum(lo, g["magnet_y"][0]), 0, None)
            a = np.where(self.held, 0.0, np.outer(self.tx, wy).ravel())     # held nodes: the hold replaces the magnet
            # full pull up to 0.2 mm of lift, none beyond 1 mm
            fade = np.clip((1.0 - w) / 0.8, 0.0, 1.0)
            grad[2::3] += g["magnet_pull"] * a * fade
            wc = np.clip(w, 0.2, 1.0)
            pot = np.minimum(w, 0.2) + ((wc - wc * wc / 2) - 0.18) / 0.8
            E += float(np.sum(g["magnet_pull"] * a * pot))
        # pull: half the strip is in the model
        n0 = np.arange(self.ny)
        if o["front_mode"] == "clamp":
            grad[0] += self.T / 2                 # one shared unknown; the map sums the rows
            E += self.T / 2 * q[0]
        else:
            f = self.T / 2 * self.ty / self.ty.sum()
            grad[3 * n0] += f
            E += float(f @ q[3 * n0])
        return E

    # -- solve ----------------------------------------------------------------------
    def _assemble(self, q, lam, nrm, hess=True):
        P = self._pos(q)
        trip = []
        grad = np.zeros(3 * self.N)
        E = self._membrane(P, trip, grad)
        Eb, fb, Kb, _ = self._bending(q, nrm)
        E += Eb
        grad += fb
        Ec, forces = self._contact(P, lam, trip, grad)
        E += Ec + self._loads(q, grad)
        self._forces = forces
        if not hess:
            return E, grad, None
        r = np.concatenate([t[0] for t in trip])
        c = np.concatenate([t[1] for t in trip])
        v = np.concatenate([t[2] for t in trip])
        K = sp.csr_matrix((v, (r, c)), shape=(3 * self.N, 3 * self.N)) + Kb
        return E, grad, K

    def _energy(self, q, lam, nrm):
        return self._assemble(q, lam, nrm, hess=False)[:2]

    def _expand(self, d):
        return self.Tm @ d

    def equilibrium(self, lam, tol=1e-6, max_it=60, log=None):
        """Newton iterations at one position of roller 2. Returns True when converged."""
        q = self.q
        nrm = self._normals(self._pos(q))
        for it in range(max_it):
            if self.tick:
                self.tick(None)
            E, grad, K = self._assemble(q, lam, nrm)
            r = self.Tm.T @ grad
            rn = float(np.max(np.abs(r)))
            if log:
                log(f"    it {it}: energy {E:.6g}, largest residual {rn:.3e} N")
            if rn < tol * max(1.0, self.T):
                self.q = q
                return True
            Kr = (self.Tm.T @ K @ self.Tm).tocsc()
            mu = 0.0
            for _ in range(8):
                try:
                    d = spla.spsolve(Kr + mu * sp.identity(self.nfree, format="csc"), -r) if mu else spla.spsolve(Kr, -r)
                except RuntimeError:
                    d = None
                if d is not None and np.all(np.isfinite(d)) and float(d @ r) < 0:
                    break
                mu = max(1e-3, 10 * mu)
            else:
                return False
            dq = self._expand(d)
            # limit the step: no node moves more than 1 mm in one iteration
            a = min(1.0, 1.0 / max(1e-12, float(np.max(np.abs(dq)))))
            slope = a * float(d @ r)
            ok = False
            for _ in range(12):
                E2, g2 = self._energy(q + a * dq, lam, nrm)
                r2 = float(np.max(np.abs(self.Tm.T @ g2)))
                if E2 <= E + 1e-4 * slope * 1.0 or r2 < 0.5 * rn:
                    ok = True
                    break
                a *= 0.5
                slope *= 0.5
            if not ok:
                return False
            q = q + a * dq
            nrm = self._normals(self._pos(q))
        return False

    def solve(self, log=None, steps=25, start=None):
        """Pull the flat strip, then raise roller 2 (and carriage-bottom) into place in
        steps. A step that does not converge is halved. start: the displacements of a
        solved strip on the same grid with nearly the same inputs; then the rise is
        skipped when Newton converges from there."""
        if start is not None and start.shape == self.q.shape:
            self.q = start.copy()
            if self.equilibrium(1.0, max_it=40):
                self.lam = 1.0
                self.warm = True
                return self.results()
        self.warm = False
        self.q[:] = 0.0
        if not self.equilibrium(0.0, log=None):
            raise RuntimeError("the flat strip under the pull did not converge")
        lam, dl = 0.0, 1.0 / steps
        n_solve = 0
        while lam < 1.0 - 1e-12:
            keep = self.q.copy()
            nxt = min(1.0, lam + dl)
            if self.opt["back_flat"]:         # as strip_fe.py: the carriage middle rises with carriage-bottom
                self.q[self.back_w] = nxt * (self.g["bottom_flat_z"] + self.t / 2 - (self.g["base_top_z"] - self.t / 2))
            ok = self.equilibrium(nxt)
            n_solve += 1
            if ok:
                lam = nxt
                if self.tick:
                    self.tick(lam)
                if log:
                    log(f"  roller 2 at {lam:.3f} of its rise")
                dl = min(dl * 1.5, 2.0 / steps)
            else:
                self.q = keep
                dl /= 2
                if dl < 1e-4:
                    raise RuntimeError(f"the strip model stopped at {lam:.3f} of the rise of roller 2")
        self.lam = 1.0
        return self.results()

    # -- results --------------------------------------------------------------------
    def results(self):
        q = self.q
        P = self._pos(q)
        nrm = self._normals(P)
        E, grad, K = self._assemble(q, 1.0, nrm)
        Bxx, Byy, Bxy = self._bend_ops(nrm)
        kxx = (Bxx @ q).reshape(self.nx, self.ny)
        kyy = (Byy @ q).reshape(self.nx, self.ny)
        shape = (self.nx, self.ny)
        w = q[2::3].reshape(shape)
        # membrane force per width along the travel (N/mm) at the nodes, from the X edges
        av = (P[self.ex[:, 1]] - P[self.ex[:, 0]]) / self.ex_h[:, None]
        ex = 0.5 * (np.einsum("ij,ij->i", av, av) - 1).reshape(self.nx - 1, self.ny)
        av = (P[self.ey[:, 1]] - P[self.ey[:, 0]]) / self.ey_h[:, None]
        ey = 0.5 * (np.einsum("ij,ij->i", av, av) - 1).reshape(self.nx, self.ny - 1)
        exn = np.vstack([ex[:1], 0.5 * (ex[:-1] + ex[1:]), ex[-1:]])
        eyn = np.hstack([ey[:, :1], 0.5 * (ey[:, :-1] + ey[:, 1:]), ey[:, -1:]])
        nxx = self.C * (exn + self.nu * eyn)
        c = self.E / (1 - self.nu ** 2) * self.t / 2
        # bending stress on the top face along the travel: a bend that is hollow on top
        # (positive curvature) puts the top face in compression
        sb_x = -c * (kxx + self.nu * kyy)
        sb_y = -c * (kyy + self.nu * kxx)
        return {"xs": self.xs, "ys": self.ys, "u": q[0::3].reshape(shape), "v": q[1::3].reshape(shape), "w": w,
                "kxx": kxx, "kyy": kyy, "nxx": nxx, "sb_x": sb_x, "sb_y": sb_y,
                "forces": dict(self._forces), "fvec": dict(self._fvec), "fz": self._Fz.reshape(shape).copy(),
                # pull per area that holds the strip edge on the magnet strips (MPa, + : the magnets
                # must pull the strip down; - : the strip presses on the base)
                "hold": np.where(self.held, self.opt["kc"] * q[2::3], 0.0).reshape(shape),
                "end_travel": -float(q[0]), "energy": E,
                "residual": float(np.max(np.abs(self.Tm.T @ grad))), "K": K}

    def response(self, loads):
        """Small-change response at the solved state: the change of w for nodal forces
        (N, z up) given as {node index: force}. Uses the tangent stiffness, with the
        contacts as they are."""
        f = np.zeros(3 * self.N)
        for n, val in loads.items():
            f[3 * n + 2] += val
        nrm = self._normals(self._pos(self.q))
        _, _, K = self._assemble(self.q, 1.0, nrm)
        Kr = (self.Tm.T @ K @ self.Tm).tocsc()
        d = spla.spsolve(Kr, self.Tm.T @ f)
        return (self.Tm @ d)[2::3].reshape(self.nx, self.ny)
