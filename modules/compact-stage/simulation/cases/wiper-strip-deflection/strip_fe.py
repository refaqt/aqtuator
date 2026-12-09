# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""3D model of the seal strip at one end of the compact-stage carriage (CalculiX).

What it models (half model, cut on the plane y = 105 mm, the middle of the stage):

- the strip as a shell (S4, thickness t), large deflection (NLGEOM);
- from the middle of the carriage (x = 105 mm behind the end face, symmetric
  along the travel) to `front` mm in front of the carriage;
- rigid bodies the strip touches (frictionless contact): top roller 1, roller 2,
  carriage-top (underside, slope, ceiling) and carriage-bottom (slope, flat top);
- the base and the magnet strip under the strip edge outside the open slot
  (y 193 to 197.8): springs in z, stiff downwards, and upwards at most the magnet
  pull (fading by 1 mm of lift);
- the pull as a force on the front end.

Steps:
1. the flat strip on the base takes the pull;
2. roller 2 and carriage-bottom rise 12.5 mm into their CAD places, so the flat
   strip is laid into the carriage path with the right bending; the strip edge in
   front of roller 1 is held on the base meanwhile;
3. the edge is let go gradually: the springs (base and magnets) then hold it as far
   as they can;
4. and on: small line loads at the wiper rows, one patch at a time (the strip response,
   for the fast coupling in couple.py), or
4'. the wiper loads found by couple.py, all at once, in one non-linear step
   (mode 'check': the check of the fast route).

Coordinates: mm. X along the travel from the carriage end face, positive into
the carriage, negative in front of it. Y across the stage as in the assembly.
Z up as in the assembly (base top z = 40). Units: N, mm, MPa.
"""
import math
from pathlib import Path

import numpy as np

from tools import chunk


# ---------------------------------------------------------------------------
# geometry of the carriage, from the assembly STEP (see case.toml [settings.geometry])

def carriage(g):
    """Surfaces of the carriage halves and the rollers, in the carriage frame."""
    tan = math.tan(math.radians(g["slope_deg"]))
    return {
        "tan": tan,
        # carriage-top underside: flat to roller 1, then the slope, then the ceiling
        "top_z": lambda x: (g["top_under_z"] if x <= g["roller1_x"] else
                            min(g["ceiling_z"], g["top_under_z"] + tan * (x - g["roller1_x"]))),
        # carriage-bottom: slope from bottom_slope_x0 at bottom_slope_z0, then the flat top
        "bot_z": lambda x: min(g["bottom_flat_z"], g["bottom_slope_z0"] + tan * (x - g["bottom_slope_x0"])),
    }


def segments(spec):
    """Coordinates from a list of [a, b, h] pieces: from a to b, about h apart."""
    pts = []
    for a, b, h in spec:
        n = max(1, int(round((b - a) / h)))
        seg = np.linspace(a, b, n + 1)
        pts.extend(seg if not pts else seg[1:])
    return np.array(pts)


# ---------------------------------------------------------------------------
# deck

class Deck:
    def __init__(self):
        self.nodes = []          # (id, x, y, z)
        self.lines = []

    def node(self, x, y, z):
        nid = len(self.nodes) + 1
        self.nodes.append((nid, x, y, z))
        return nid

    def a(self, s):
        self.lines.append(s)


def brick_slab(deck, P, n, depth=3.0):
    """C3D8 elements behind a surface grid P[i][j] (points), n[i][j] (unit normal
    towards the strip). Face S2 of each element is the face towards the strip."""
    ni, nj = len(P), len(P[0])
    front = [[deck.node(*P[i][j]) for j in range(nj)] for i in range(ni)]
    back = [[deck.node(*(np.array(P[i][j]) - depth * np.array(n[i][j]))) for j in range(nj)] for i in range(ni)]
    els = []
    for i in range(ni - 1):
        for j in range(nj - 1):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            p = [np.array(P[a][b]) for a, b in q]
            nn = np.array(n[i][j])
            if np.dot(np.cross(p[1] - p[0], p[3] - p[0]), nn) < 0:
                q = [q[0], q[3], q[2], q[1]]
            els.append([back[a][b] for a, b in q] + [front[a][b] for a, b in q])
    return els


# The edge in front of roller 1 is held by stiff springs while the strip is laid in, then
# let go in step 3. The hold stiffness falls with a "temperature" that rises from 0 to 1
# over step 3, so CalculiX can cut the increment when it must. (A support or a spring
# set removed at once made CalculiX diverge: the reaction goes away in one go.)
HOLD_K = [(1000.0, 0.0), (100.0, 0.2), (10.0, 0.4), (1.0, 0.6), (0.1, 0.8), (0.0, 1.0)]   # N/mm per node, at T
T_LAY = 3.0                     # total time when the strip is laid in and the edge let go


def bed_table(cap):
    """Force (N) against lift (uz, mm) of one edge spring: the base under it and the magnet.
    The edge sits within a few hundredths of a mm of the base, so the curve must be
    smooth there (kinks at zero lift stalled Newton). Pressed down, the base stiffens
    gradually (0.25 N/mm at first, 72 N/mm past 0.2 mm). Lifted, the magnet pulls down
    with at most `cap`, reached at 0.05 mm, and lets go by 1 mm. Nodes outside the
    magnet strip get a token 0.5 mN, only to keep the curve smooth."""
    c = max(cap, 0.0005)
    return [(-60.0, -1.0), (-2.0, -0.2), (-0.3, -0.1), (-0.05, -0.05), (-0.005, -0.02), (0.0, 0.0),
            (0.6 * c, 0.02), (c, 0.05), (c, 0.3), (0.0, 1.0), (0.0, 100.0)]


def build(cfg, work, job, mode, wiper=None):
    """Write work/job.inp: the strip laid in (steps 1 to T_LAY), then for mode
    'response' unit line loads at the wiper rows, one patch per step, or for mode
    'check' the given wiper loads in one step. cfg: the strip, geometry and model
    settings. wiper: for 'check', {'loads': [(X0, y0, y1, q N/mm)]}: line loads along y
    at the node row nearest X0 (x before the lay). Returns the model description needed
    to read the results. (No restart files: CalculiX 2.24 crashed reading the restart of
    this model once it had the edge springs.)"""
    g = cfg["geometry"]
    m = cfg["model"]
    t = cfg["strip"]["t"]
    E, nu = cfg["strip"]["E"], cfg["strip"]["nu"]
    T = cfg["strip"]["pull_n"]
    surf = carriage(g)
    z_mid = g["base_top_z"] - t / 2
    ymid, yedge = g["y_mid"], g["strip_y_max"]

    xs = segments([[-m["front"], -40.0, m["h_far"]], [-40.0, -10.0, 2.0], [-10.0, 20.0, m["h_fine"]],
                   [20.0, 55.0, 1.0], [55.0, g["x_mid"], 2.5]])
    ys = segments([[ymid, 150.0, 3.0], [150.0, 160.0, 2.0], [160.0, g["slot_y"], m["h_y"]],
                   [g["slot_y"], yedge, 0.6]])
    # put grid lines on the roller ends and the slot edge
    d = Deck()
    nx, ny = len(xs), len(ys)
    sid = [[d.node(x, y, z_mid) for y in ys] for x in xs]
    strip_els = []
    for i in range(nx - 1):
        for j in range(ny - 1):
            strip_els.append((sid[i][j], sid[i + 1][j], sid[i + 1][j + 1], sid[i][j + 1]))

    # rigid bodies -------------------------------------------------------------
    # Each rigid surface starts c0 away from where the strip would touch it: the
    # exponential contact law already pushes with p0 at zero clearance.
    rig = {}
    gap = m["contact_c0"]

    def flat(name, x0, x1, y0, y1, zf, up, hx=2.0, hy=2.0, dz=0.0, kinks=()):
        """Rigid surface z = zf(x), plane pieces between the kinks. up=True: the strip
        lies on it. Keep the faces small (about 1 x 2 mm): CalculiX 2.24 crashed
        (segmentation fault, realloc error) with 3 x 4 mm and larger master faces."""
        cuts = [x0] + sorted(k for k in kinks if x0 < k < x1) + [x1]
        gx = segments([[cuts[i], cuts[i + 1], hx] for i in range(len(cuts) - 1)])
        gy = segments([[y0, y1, hy]])
        off = -gap if up else gap
        P = [[(x, y, zf(x) + dz + off) for y in gy] for x in gx]
        nrm = [[_normal_zx(zf, x, up) for _ in gy] for x in gx]
        return brick_slab(d, P, nrm)

    def cyl(name, xc, zc, r, y0, y1, centre_deg, half_deg, dz=0.0):
        """Rigid roller sleeve: a sector of the cylinder around the angle centre_deg
        (measured from +X towards +Z; -90 is the bottom)."""
        angs = np.radians(np.linspace(centre_deg - half_deg, centre_deg + half_deg, 31))
        gy = segments([[y0, y1, 6.0]])
        rg = r - gap          # the strip is outside the cylinder: a smaller one starts c0 away
        P = [[(xc + rg * math.cos(a), y, zc + dz + rg * math.sin(a)) for y in gy] for a in angs]
        nrm = [[(math.cos(a), 0.0, math.sin(a)) for _ in gy] for a in angs]
        return brick_slab(d, P, nrm)

    lift = g["lift_start"]
    xr1, xr2 = g["roller1_x"], g["roller2_x"]
    ry0, ry1 = g["roller_y"]
    rr = g["roller_r"]
    rig["ROLL1"] = cyl("ROLL1", xr1, g["roller1_axis_z"], rr, ry0, ry1, -90.0, 75.0)
    rig["ROLL2"] = cyl("ROLL2", xr2, g["roller2_axis_z"], rr, ry0, ry1, 90.0, 75.0, dz=-lift)
    # carriage-top underside: from the back wall of the wiper pocket, skipping the roller pocket
    top_parts = []
    x_pocket = g["wiper_pocket_x"]
    rp_x0, rp_x1 = g["roller_pocket_x"]
    rp_y0, rp_y1 = g["roller_pocket_y"]
    tan = surf["tan"]
    top_k = [g["roller1_x"], g["roller1_x"] + (g["ceiling_z"] - g["top_under_z"]) / tan]
    bot_k = [g["bottom_slope_x0"] + (g["bottom_flat_z"] - g["bottom_slope_z0"]) / tan]
    top_parts += flat("TOPA", x_pocket, g["x_mid"] + 2, ymid - 1, rp_y0, surf["top_z"], False, hx=1.0, hy=2.0, kinks=top_k)
    top_parts += flat("TOPB", x_pocket, rp_x0, rp_y0, yedge + 1, surf["top_z"], False, hx=1.0, hy=2.0, kinks=top_k)
    top_parts += flat("TOPC", rp_x1, g["x_mid"] + 2, rp_y0, yedge + 1, surf["top_z"], False, hx=1.0, hy=2.0, kinks=top_k)
    rig["CTOP"] = top_parts
    bx0 = g["carriage_bottom_x0"]
    bp_x0, bp_x1 = g["bottom_pocket_x"]
    bp_y0 = g["bottom_pocket_y"][0]
    bot_parts = []
    bot_parts += flat("BOTA", bx0, g["x_mid"] + 2, ymid - 1, bp_y0, surf["bot_z"], True, hx=1.0, hy=2.0, dz=-lift, kinks=bot_k)
    bot_parts += flat("BOTB", bx0, bp_x0, bp_y0, g["bottom_y_max"], surf["bot_z"], True, hx=1.0, hy=2.0, dz=-lift, kinks=bot_k)
    bot_parts += flat("BOTC", bp_x1, g["x_mid"] + 2, bp_y0, g["bottom_y_max"], surf["bot_z"], True, hx=1.0, hy=2.0, dz=-lift, kinks=bot_k)
    rig["CBOT"] = bot_parts

    n_struct = len(d.nodes)
    refs = {}
    for name in rig:
        refs[name] = (d.node(0.0, 0.0, 0.0), d.node(0.0, 0.0, 0.0))

    # write ------------------------------------------------------------------
    a = d.a
    a("** strip at the carriage end, written by strip_fe.py")
    a("*NODE")
    for nid, x, y, z in d.nodes:
        a(f"{nid}, {x:.6f}, {y:.6f}, {z:.6f}")
    eid = 0
    a("*ELEMENT, TYPE=S4, ELSET=STRIP")
    strip_eids = []
    for e in strip_els:
        eid += 1
        strip_eids.append(eid)
        a(f"{eid}, {e[0]}, {e[1]}, {e[2]}, {e[3]}")
    rig_eids = {}
    for name, els in rig.items():
        a(f"*ELEMENT, TYPE=C3D8, ELSET=R_{name}")
        rig_eids[name] = []
        for e in els:
            eid += 1
            rig_eids[name].append(eid)
            a(f"{eid}, " + ", ".join(map(str, e)))
    # The base and the magnet strips under the strip edge (outside the open slot): a
    # non-linear spring in z at each edge node. Pressed down, it is stiff (the base).
    # Lifted, it pulls down with the magnet pull of the node's area, fading to zero by
    # 1 mm of lift. (Contact with the floor under the small magnet pull made CalculiX
    # chatter, and holding the edge flat pulled it down far harder than magnets can.)
    # Only in front of roller 1: behind it the strip rises into the carriage, out of reach
    # of the magnets (springs there, at the base level, stopped CalculiX converging).
    groups = {}
    for i in range(nx):
        if xs[i] > g["roller1_x"] + 1e-9:
            continue
        lo_x, hi_x = _cell(xs, i)
        for j in range(ny):
            if ys[j] < g["slot_y"] - 1e-9:
                continue
            lo_y, hi_y = _cell(ys, j)
            area = (hi_x - lo_x) * max(0.0, min(hi_y, g["magnet_y"][1]) - max(lo_y, g["magnet_y"][0]))
            cap = round(g["magnet_pull"] * area, 5)
            groups.setdefault(cap, []).append(sid[i][j])
    spring_sets = []
    for k, (cap, nodes) in enumerate(sorted(groups.items())):
        a(f"*ELEMENT, TYPE=SPRING1, ELSET=BED{k}")
        for n in nodes:
            eid += 1
            a(f"{eid}, {n}")
        spring_sets.append((f"BED{k}", cap))
    edge = [n for nodes in groups.values() for n in nodes]
    a("*ELEMENT, TYPE=SPRING1, ELSET=HOLD")
    for n in edge:
        eid += 1
        a(f"{eid}, {n}")
    # node sets
    a("*NSET, NSET=NHOLD")
    a(chunk(edge))
    front = [sid[0][j] for j in range(ny)]
    back = [sid[nx - 1][j] for j in range(ny)]
    sym = [sid[i][0] for i in range(nx)]
    a("*NSET, NSET=NFRONT")
    a(chunk(front))
    a("*NSET, NSET=NBACK")
    a(chunk(back))
    a("*NSET, NSET=NSYM")
    a(chunk(sym))
    i_out = [i for i in range(nx) if g["out_x"][0] - 1e-9 <= xs[i] <= g["out_x"][1] + 1e-9]
    out_nodes = [sid[i][j] for i in i_out for j in range(ny)]
    a("*NSET, NSET=NOUT")
    a(chunk(out_nodes))
    a("*NSET, NSET=NREF")
    a(chunk([r for name in rig for r in (refs[name][0],)]))
    # material and sections
    a("*MATERIAL, NAME=STEEL")
    a("*ELASTIC")
    a(f"{E}, {nu}")
    a("*SHELL SECTION, ELSET=STRIP, MATERIAL=STEEL")
    a(f"{t}")
    for name, cap in spring_sets:
        a(f"*SPRING, ELSET={name}, NONLINEAR")
        a("3")
        for f, e in bed_table(cap):
            # CalculiX reads a number without a decimal point here as a degree of freedom
            a(f"{f:.6e}, {e:.6e}")
    # linear in the lift, its stiffness set by the temperature (CalculiX interpolates
    # a NONLINEAR table in temperature; the linear form with temperatures did not hold)
    a("*SPRING, ELSET=HOLD, NONLINEAR")
    a("3")
    for kk, T_ in HOLD_K:
        a(f"{-100.0 * kk:.6e}, -100.0, {T_:.3f}")
        a(f"{100.0 * kk:.6e}, 100.0, {T_:.3f}")
    a("*MATERIAL, NAME=RIGIDMAT")
    a("*ELASTIC")
    a("210000, 0.3")
    for name in rig:
        a(f"*SOLID SECTION, ELSET=R_{name}, MATERIAL=RIGIDMAT")
        a(f"*RIGID BODY, ELSET=R_{name}, REF NODE={refs[name][0]}, ROT NODE={refs[name][1]}")
    # surfaces and contact
    a("*SURFACE, NAME=S_TOP")
    for e in strip_eids:
        a(f"{e}, SPOS")
    a("*SURFACE, NAME=S_BOT")
    for e in strip_eids:
        a(f"{e}, SNEG")
    for name in rig:
        a(f"*SURFACE, NAME=M_{name}")
        for e in rig_eids[name]:
            a(f"{e}, S2")
    a("*SURFACE INTERACTION, NAME=SI")
    # EXPONENTIAL: no pressure beyond the clearance c0, p0 at zero clearance, then
    # stiffer. The LINEAR law of CalculiX keeps a small tension at a distance
    # (sigma_inf); over the large carriage faces this pulled the free strip about 9 N
    # up towards carriage-top, so it is not used here.
    a("*SURFACE BEHAVIOR, PRESSURE-OVERCLOSURE=EXPONENTIAL")
    a(f"{m['contact_c0']}, {m['contact_p0']}")
    for name in rig:
        slave = "S_TOP" if name in ("ROLL1", "CTOP") else "S_BOT"
        a("*CONTACT PAIR, INTERACTION=SI, TYPE=NODE TO SURFACE")
        a(f"{slave}, M_{name}")
    def base_bcs(lift_now, back_z=0.0):
        """The supports of the model. A line without a value sets the value to zero, so
        the lifted ones carry theirs (this matters after *BOUNDARY, OP=NEW)."""
        a("NSYM, 2, 2")
        a("NSYM, 4, 4")
        a("NSYM, 6, 6")
        a("NBACK, 1, 1")
        a(f"NBACK, 3, 3, {back_z:.6g}")
        a("NBACK, 5, 6")
        a("NFRONT, 3, 3")
        for name in rig:
            r, q = refs[name]
            a(f"{q}, 1, 3")
            if name in ("ROLL2", "CBOT"):
                a(f"{r}, 1, 2")
                a(f"{r}, 3, 3, {lift_now:.6g}")
            else:
                a(f"{r}, 1, 3")

    # the hold springs soften from total time 2 to 3 (step 3) and stay soft after
    a("*AMPLITUDE, NAME=LETGO, TIME=TOTAL TIME")
    a("0.0, 0.0, 2.0, 0.0, 3.0, 1.0")
    a("*NSET, NSET=NALLT, GENERATE")             # nodes are numbered 1 to N
    a(f"1, {len(d.nodes)}, 1")
    a("*INITIAL CONDITIONS, TYPE=TEMPERATURE")  # CalculiX wants one at every node
    a("NALLT, 0.0")
    a("*BOUNDARY")
    base_bcs(0.0)

    def pull_cload():
        fn = T / 2.0
        w = [_tributary(ys, j) for j in range(ny)]
        tot = sum(w)
        lines = [f"{front[j]}, 1, {-fn * w[j] / tot:.6g}" for j in range(ny)]
        return lines

    def outputs():
        a("*NODE PRINT, NSET=NOUT, FREQUENCY=0")
        a("U")
        a("*NODE PRINT, NSET=NREF, TOTALS=NO, FREQUENCY=0")
        a("RF")

    # more iterations before an increment is cut (contacts open and close in the
    # first increments of laying the strip in)
    controls = ["*CONTROLS, PARAMETERS=TIME INCREMENTATION", "8, 12, 9, 40, 10, 4, , 5"]

    # step 1: pull
    a("*STEP, NLGEOM, INC=200")
    a("*STATIC")
    a("0.5, 1.0, 1e-5, 0.5")
    a("*CLOAD")
    a("\n".join(pull_cload()))
    a("*END STEP")
    # step 2: lay the strip into the carriage
    a("*STEP, NLGEOM, INC=2000")
    a("*STATIC")
    a(f"{m['lay_inc0']}, 1.0, 1e-6, {m['lay_incmax']}")
    for ln in controls:
        a(ln)
    a("*BOUNDARY")
    for name in ("ROLL2", "CBOT"):
        a(f"{refs[name][0]}, 3, 3, {lift:.6g}")
    # the strip end in the middle of the carriage goes up with carriage-bottom and lies
    # on its flat top (symmetric along the travel: level there)
    back_z = g["bottom_flat_z"] - gap + t / 2 - z_mid
    a(f"NBACK, 3, 3, {back_z:.6g}")
    a("*END STEP")
    # step 3: let go of the edge (the hold springs soften to zero); the base and magnet
    # springs then hold it as far as they can
    a("*STEP, NLGEOM, INC=2000")
    a("*STATIC")
    a("0.02, 1.0, 1e-6, 0.1")
    for ln in controls:
        a(ln)
    a("*TEMPERATURE, AMPLITUDE=LETGO")
    a("NHOLD, 1.0")
    a("*NODE PRINT, NSET=NOUT")
    a("U")
    a("*NODE PRINT, NSET=NREF, TOTALS=NO")
    a("RF")
    a("*END STEP")

    # response step k (from 0) ends at total time T_LAY + 1 + k
    desc = {"xs": xs.tolist(), "ys": ys.tolist(), "sid": sid, "out_nodes": out_nodes,
            "refs": {k: v[0] for k, v in refs.items()}, "t": t, "z_mid": z_mid, "t_lay": T_LAY,
            "slot_y": g["slot_y"]}

    if mode == "lay":
        pass
    elif mode == "response":
        # small line loads, one patch at a time; OP=NEW removes the earlier loads,
        # so the pull is written again in each step
        patches = response_patches(cfg, xs, ys)
        desc["patches"] = patches
        for k, pt in enumerate(patches):
            a("*STEP, NLGEOM, INC=200")
            a("*STATIC")
            a("1.0, 1.0, 1e-5, 1.0")
            a("*CLOAD, OP=NEW")
            a("\n".join(pull_cload()))
            for (i, j, f) in pt["loads"]:
                a(f"{sid[i][j]}, 3, {f:.6g}")
            a("*NODE PRINT, NSET=NOUT")
            a("U")
            a("*NODE PRINT, NSET=NREF, TOTALS=NO")
            a("RF")
            a("*END STEP")
    elif mode == "check":
        a("*STEP, NLGEOM, INC=200")
        a("*STATIC")
        a("0.25, 1.0, 1e-5, 0.25")
        a("*CLOAD, OP=NEW")
        a("\n".join(pull_cload()))
        for (X, y0, y1, q) in wiper["loads"]:
            for (i, j, f) in _line_load(xs, ys, X, y0, y1, q):
                a(f"{sid[i][j]}, 3, {f:.6g}")
        a("*NODE PRINT, NSET=NOUT")
        a("U")
        a("*NODE PRINT, NSET=NREF, TOTALS=NO")
        a("RF")
        a("*END STEP")
    else:
        raise ValueError(mode)
    lines = d.lines
    Path(work).mkdir(parents=True, exist_ok=True)
    (Path(work) / (job + ".inp")).write_text("\n".join(lines) + "\n", encoding="utf-8")
    desc["n_nodes"] = len(d.nodes)
    desc["n_strip_els"] = len(strip_els)
    return desc


def response_patches(cfg, xs, ys):
    """Unit line-load patches for the strip response: rows in x at the wiper,
    patches of width dy across. Each patch carries q_unit N/mm along y, spread
    over the nodes of its row by their tributary width."""
    r = cfg["response"]
    q = r["q_unit"]
    patches = []
    edges = np.arange(cfg["geometry"]["y_mid"], cfg["geometry"]["slot_y"] + 1e-6, r["dy"])
    edges = np.append(edges, cfg["geometry"]["strip_y_max"]) if edges[-1] < cfg["geometry"]["strip_y_max"] - 0.5 else edges
    # The strip draws in when it is laid into the carriage, so a node row ends up about
    # draw_in further into the carriage. Each load row goes on the node row expected
    # near X; where it really is after the lay is read from the results (engine.py).
    for X in r["rows"]:
        for k in range(len(edges) - 1):
            y0, y1 = edges[k], edges[k + 1]
            loads = _line_load(xs, ys, X - r["draw_in"], y0, y1, q)
            patches.append({"x0": float(xs[loads[0][0]]), "y0": float(y0), "y1": float(y1), "q": q,
                            "loads": loads})
    return patches


def _line_load(xs, ys, X, y0, y1, q):
    """Nodal forces (down) for a line load q (N/mm) along y from y0 to y1 at the row
    nearest X, spread by the part of each node's cell inside the band."""
    i = int(np.argmin(np.abs(np.asarray(xs) - X)))
    loads = []
    for j in range(len(ys)):
        lo, hi = _cell(ys, j)
        ov = max(0.0, min(hi, y1) - max(lo, y0))
        if ov > 0:
            loads.append((i, j, -q * ov))
    return loads


def _cell(ys, j):
    lo = ys[0] if j == 0 else 0.5 * (ys[j - 1] + ys[j])
    hi = ys[-1] if j == len(ys) - 1 else 0.5 * (ys[j] + ys[j + 1])
    return lo, hi


def _tributary(ys, j):
    lo, hi = _cell(ys, j)
    return hi - lo


def _normal_zx(zf, x, up, h=1e-3):
    """Unit normal of the surface z = zf(x): upward if up, else downward."""
    s = (zf(x + h) - zf(x - h)) / (2 * h)
    n = np.array([-s, 0.0, 1.0]) / math.hypot(s, 1.0)
    return tuple(n if up else -n)
