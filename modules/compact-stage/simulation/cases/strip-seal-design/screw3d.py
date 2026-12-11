# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""The strip end at the countersunk preload screw, in 3D.

The strip end is a solid sheet (bricks through the thickness), half of it: the pull line
is a symmetry plane. The pull acts on the far end. There is no screw body and no contact
search (this set-up was asked for on 2026-12-11):

- Screw: every node of the hole wall, and of the top face near the hole, has a one-sided
  link (CalculiX GAPUNI) along the normal of the 90 degree cone of the ISO 10642 head.
  A node can slide along the cone face, but not into it. Its clearance is its distance to
  the cone, so the top corner of the hole edge touches first, and the model finds how far
  the contact spreads. No friction.
- Support: the bottom face is held in z where the base is under the strip: outside the
  countersink in the base, and before the edge of the base cavity (with the bulge round
  the screw). Elsewhere the strip is free.
- Steel with yield (0.2 % proof strength, tensile strength), large deflection. One step
  loads the full pull, the next step takes it off again (2 % stays, so the sheet keeps its
  place). What stays is the permanent deformation.

Left out: the 7 degree slope of the ramp (the sheet is flat), the end clamp on top of the
strip and the slots round its bosses, friction on the cone and on the base.

Coordinates (mm): origin at the centre of the hole on the bottom face of the sheet; x along
the pull (into the stage, away from the strip end); y across; z up, the sheet from 0 to t.
The screw axis is at x = -(hole radius - cone radius).
"""
import hashlib
import json
import math
import subprocess
from pathlib import Path

import numpy as np

import tools

HERE = Path(__file__).resolve().parent
VERSION = 1
L_MODEL, W_HALF = 30.0, 30.0         # mm of strip past the hole, and half the width modelled
EPS_AT_RM = 0.01                     # as screw_fe.py: an assumption, not confirmed
K_GAP = 2.0e6                        # N/mm per link: stiff against a node load of a few N
CROP = 9.0                           # mm round the hole sent to the page


def geometry(case):
    """[settings.screw3d] of case.toml with the CAD parameter names replaced by their values."""
    import design
    raw = dict(case["settings"]["screw3d"])
    names = [v for v in raw.values() if isinstance(v, str)]
    cad = design.cad_values(names)
    missing = [n for n in names if n not in cad]
    if missing:
        raise RuntimeError("CAD parameters not found for the 3D preload hole: " + ", ".join(missing))
    return {k: float(cad[v]) if isinstance(v, str) else float(v) for k, v in raw.items()}


def support_geometry(case, p):
    """Where the base carries the strip, in model coordinates: the countersink radius at
    the strip underside, its centre, and the cavity edge as a function of y.

    From the CAD parameters (cad/params/default.csv, as copied into case.toml):
    the countersink is 9.82 mm at the base top (log 2026-11-20); the strip underside lies
    lower by the strip thickness and the drop of the ramp at the screw, so the 90 degree
    countersink is smaller there. The cavity starts at ramp_x from the base end, and the
    bulge brings it preload_bulge_t closer round the screw (log 2026-11-24)."""
    s = geometry(case)
    rh, rc = p["hole_d"] / 2, p["cone_r"]
    xs = -(rh - rc)                                      # screw axis in model x
    drop = s["ramp_r"] - math.sqrt(s["ramp_r"] ** 2 - max(0.0, s["ramp_x"] - s["screw_x"]) ** 2)
    r_csk = s["csk_d_top"] / 2 - (p["t"] + drop)         # 90 degree cone: radius falls as fast as depth
    x_wall = xs + s["cavity_x"] - s["screw_x"]           # cavity edge away from the bulge
    x_flat = x_wall + s["bulge_t"]                       # cavity edge on the flat of the bulge
    yf, rb = s["bulge_flat"] / 2, s["bulge_r"]
    # convex arc (centre below the flat) then concave arc (centre in the wall), tangent
    cx1 = x_flat - rb
    cx2 = x_wall + rb
    dy = math.sqrt(max(0.0, (2 * rb) ** 2 - (cx2 - cx1) ** 2))
    y2 = yf + dy

    def cavity_x(y):
        y = np.abs(np.asarray(y, float))
        out = np.full(y.shape, x_wall)
        a = y <= yf
        out[a] = x_flat
        b = (y > yf) & (y <= yf + dy / 2)
        out[b] = cx1 + np.sqrt(np.maximum(rb ** 2 - (y[b] - yf) ** 2, 0.0))
        c = (y > yf + dy / 2) & (y < y2)
        out[c] = cx2 - np.sqrt(np.maximum(rb ** 2 - (y[c] - y2) ** 2, 0.0))
        return out
    x_end = xs - (s["screw_x"] - s["strip_end_x"])       # strip end
    return {"screw_x": xs, "r_csk": r_csk, "cavity_x": cavity_x, "x_end": x_end, "drop": drop,
            "outline": [[float(cavity_x(y)), float(y)] for y in np.linspace(0, W_HALF, 121)]}


def _mesh(work, rh, x_end, t, h0, grow, layers, xc):
    """Bricks of the half sheet: a quad mesh of the face (Gmsh), stacked in layers through
    the thickness here. (A sweep inside Gmsh ignored the size field.)"""
    geo = f"""
SetFactory("OpenCASCADE");
Rectangle(1) = {{{x_end}, 0, 0, {L_MODEL - x_end}, {W_HALF}}};
Disk(2) = {{0, 0, 0, {rh}, {rh}}};
BooleanDifference{{ Surface{{1}}; Delete; }}{{ Surface{{2}}; Delete; }}
Field[1] = MathEval; Field[1].F = "{2 * h0} + {2 * grow} * Sqrt((x + ({-xc}))^2 + y^2) ^ 1.3";
Background Field = 1;
Mesh.CharacteristicLengthMax = 6;
Mesh.CharacteristicLengthExtendFromBoundary = 0;
Mesh.CharacteristicLengthFromPoints = 0;
Mesh.CharacteristicLengthFromCurvature = 0;
Mesh.Algorithm = 8;
Mesh.RecombineAll = 1;
Mesh.SubdivisionAlgorithm = 1;
Mesh.ElementOrder = 1;
"""
    g, m = Path(work) / "sheet3d.geo", Path(work) / "sheet3d.msh"
    g.write_text(geo, encoding="utf-8")
    subprocess.run([tools.find_tool("gmsh", "GMSH"), str(g), "-2", "-format", "msh2", "-o", str(m)],
                   check=True, capture_output=True)
    lines = m.read_text().splitlines()
    i = lines.index("$Nodes")
    n = int(lines[i + 1])
    ids, xy = {}, []
    for k in range(n):
        v = lines[i + 2 + k].split()
        ids[int(v[0])] = k
        xy.append((float(v[1]), float(v[2])))
    j = lines.index("$Elements")
    quads, other = [], 0
    for line in lines[j + 2: j + 2 + int(lines[j + 1])]:
        v = line.split()
        if v[1] == "3":
            quads.append([ids[int(q)] for q in v[-4:]])
        elif v[1] == "2":
            other += 1
    if other:
        raise RuntimeError(f"the sheet mesh has {other} triangles")
    xy = np.array(xy)
    used = np.unique(np.array(quads))
    remap = -np.ones(len(xy), int)
    remap[used] = np.arange(len(used))
    xy, quads = xy[used], remap[np.array(quads)]
    m2 = len(xy)
    zs = np.linspace(0.0, t, layers + 1)
    xyz = np.concatenate([np.column_stack([xy, np.full(m2, z)]) for z in zs])
    hexes = np.concatenate([np.hstack([quads + k * m2, quads + (k + 1) * m2]) for k in range(layers)])
    return xyz, hexes


def cone_gap(P, xs, rc, t):
    """Clearance of points P (n, 3) to the cone face along its normal, and the direction
    in which a point closes the gap (towards the screw axis and up). The cone surface:
    radius rc at z = t, growing 1 mm per mm upwards (90 degree head)."""
    dx, dy = P[:, 0] - xs, P[:, 1]
    rho = np.hypot(dx, dy)
    er = np.stack([dx / rho, dy / rho], 1)
    clr = (rho - rc - (P[:, 2] - t)) / math.sqrt(2)
    d = np.stack([-er[:, 0], -er[:, 1], np.ones(len(P))], 1) / math.sqrt(2)
    return clr, d


def build(work, p, mat, pull, sup, plastic=True, h0=0.03, grow=0.06, layers=5, reach=0.25):
    """Write work/screw3d.inp. Returns what is needed to read the results."""
    t, rh, rc = p["t"], p["hole_d"] / 2, p["cone_r"]
    if rc >= rh:
        raise ValueError("the screw cone is larger than the hole")
    xs = sup["screw_x"]
    xyz, hexes = _mesh(work, rh, sup["x_end"], t, h0, grow, layers, -rh)
    # nodes 0-3 bottom, 4-7 top; make the bottom face counter-clockwise
    a, b, c = (xyz[hexes[:, k]] for k in range(3))
    flip = ((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])) < 0
    hexes[flip] = hexes[flip][:, [0, 3, 2, 1, 4, 7, 6, 5]]
    ns = len(xyz)
    L = []
    A = L.append
    A("** strip end at the preload screw in 3D, written by screw3d.py")
    A("*NODE")
    for k, (x, y, z) in enumerate(xyz):
        A(f"{k + 1}, {x:.7f}, {y:.7f}, {z:.7f}")
    fixed = ns + 1                       # the screw: one fixed node for every link
    master = ns + 2                      # the pull: the far face moves as one in x
    A(f"{fixed}, {xs:.7f}, 0.0, {t:.7f}")
    A(f"{master}, {L_MODEL:.7f}, 0.0, {t / 2:.7f}")
    A("*ELEMENT, TYPE=C3D8I, ELSET=SHEET")
    for e, hx in enumerate(hexes):
        A(f"{e + 1}, " + ", ".join(str(q + 1) for q in hx))
    ne = len(hexes)
    r_hole = np.hypot(xyz[:, 0], xyz[:, 1])
    on_wall = np.abs(r_hole - rh) < 1e-4
    top = np.abs(xyz[:, 2] - t) < 1e-7
    bot = np.abs(xyz[:, 2]) < 1e-7
    clr, dirs = cone_gap(xyz, xs, rc, t)
    # links: hole wall and top face, on the screw side, where the cone can come within reach
    near = (on_wall | top) & (xyz[:, 0] < 0) & (clr < reach) & (clr > -1e-6)
    gap_nodes = np.nonzero(near)[0]
    eid = ne
    for k in gap_nodes:
        eid += 1
        A("*ELEMENT, TYPE=GAPUNI, ELSET=G%d" % eid)
        A(f"{eid}, {k + 1}, {fixed}")
        A("*GAP, ELSET=G%d" % eid)
        A(f"{max(clr[k], 0.0):.7e}, {dirs[k, 0]:.7f}, {dirs[k, 1]:.7f}, {dirs[k, 2]:.7f}, 0., {K_GAP:.3e}")
    # support: bottom face over solid base
    d_csk = np.hypot(xyz[:, 0] - xs, xyz[:, 1])
    on_base = bot & (d_csk > sup["r_csk"]) & (xyz[:, 0] < sup["cavity_x"](xyz[:, 1]))
    far = np.abs(xyz[:, 0] - L_MODEL) < 1e-6
    sym = np.abs(xyz[:, 1]) < 1e-9
    for name, mask in (("BASE", on_base), ("FAR", far), ("SYM", sym), ("WALL", on_wall), ("TOP", top)):
        A(f"*NSET, NSET={name}")
        A(tools.chunk(np.nonzero(mask)[0] + 1))
    A("*NSET, NSET=MASTER")
    A(f"{master}")
    for n in np.nonzero(far)[0] + 1:
        A("*EQUATION")
        A("2")
        A(f"{n}, 1, 1.0, {master}, 1, -1.0")
    A("*MATERIAL, NAME=STRIP")
    A("*ELASTIC")
    A(f"{mat['E']}, {mat['nu']}")
    if plastic:
        A("*PLASTIC")
        A(f"{mat['Rp02']:.1f}, 0.0")
        A(f"{mat['Rm']:.1f}, {EPS_AT_RM}")
    A("*SOLID SECTION, ELSET=SHEET, MATERIAL=STRIP")
    A("*BOUNDARY")
    A(f"{fixed}, 1, 3")
    A("BASE, 3, 3")
    A("SYM, 2, 2")
    A(f"{master}, 2, 3")
    A("*AMPLITUDE, NAME=UNLOAD, TIME=TOTAL TIME")
    A("0.0, 1.0, 1.0, 1.0, 2.0, 0.02")
    half = pull / 2

    def step(amp):
        A("*STEP, NLGEOM, INC=400")
        A("*STATIC")
        A("0.05, 1.0, 1e-5, 0.1")
        A("*CLOAD" + (", AMPLITUDE=UNLOAD" if amp else ""))
        A(f"{master}, 1, {half:.6g}")
        A("*NODE FILE")
        A("U")
        A("*EL FILE")
        A("S, PEEQ")
        A("*NODE PRINT, NSET=WALL")
        A("U")
        A("*NODE PRINT, NSET=MASTER")
        A("U")
        A("*EL PRINT, ELSET=SHEET")
        A("PEEQ")
        A("*END STEP")
    step(False)
    step(True)
    (Path(work) / "screw3d.inp").write_text("\n".join(L) + "\n", encoding="utf-8")
    return {"xyz": xyz, "hexes": hexes, "n_el": ne, "n_gap": len(gap_nodes), "gap_nodes": gap_nodes,
            "base": np.nonzero(on_base)[0], "wall": np.nonzero(on_wall)[0]}


def read_frd(path):
    """Nodal results of a CalculiX .frd file (ASCII): a list of blocks
    {name, time, values: {node: [..]}} in file order."""
    blocks, cur, time_ = [], None, None
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith("    1PSTEP") or line.startswith("  100CL"):
                if line.startswith("  100CL"):
                    time_ = float(line[12:24])
                continue
            if line.startswith(" -4"):
                cur = {"name": line.split()[1], "time": time_, "values": {}}
                blocks.append(cur)
                continue
            if cur is None:
                continue
            if line.startswith(" -1"):
                node = int(line[3:13])
                txt = line[13:].rstrip("\n")
                cur["values"][node] = [float(txt[i:i + 12]) for i in range(0, len(txt) - 11, 12)]
            elif line.startswith(" -3"):
                cur = None
    return blocks


def _load_reached(work):
    last = None
    sta = Path(work) / "screw3d.sta"
    if not sta.exists():
        return None
    for ln in sta.read_text(encoding="utf-8", errors="replace").splitlines():
        f = ln.split()
        if len(f) >= 7 and f[0] == "1" and f[1].isdigit():
            last = float(f[5])
    return last


def solve(work, p, mat, pull, sup, plastic=True, threads=None, on_time=None, **mesh):
    work = Path(work)
    work.mkdir(parents=True, exist_ok=True)
    desc = build(work, p, mat, pull, sup, plastic=plastic, **mesh)
    tools.run_ccx("screw3d", work, threads=threads, stall=600, on_time=on_time)
    why = tools.ccx_failed(work, "screw3d")
    if why:
        reached = _load_reached(work)
        if plastic and reached is not None and 0.2 < reached < 1.0 and "increment size smaller" in why:
            return {"collapse": True, "load_reached": reached, "n_elements": desc["n_el"]}
        raise RuntimeError("CalculiX did not finish the 3D preload hole model: " + why)
    return read_result(work, desc, p, sup)


def _vm(s):
    sxx, syy, szz, sxy, syz, szx = (s[:, k] for k in range(6))
    return np.sqrt(0.5 * ((sxx - syy) ** 2 + (syy - szz) ** 2 + (szz - sxx) ** 2) + 3 * (sxy ** 2 + syz ** 2 + szx ** 2))


def read_result(work, desc, p, sup):
    xyz = desc["xyz"]
    n = len(xyz)
    blocks = read_frd(Path(work) / "screw3d.frd")

    def field(name, time_, cols):
        c = [b for b in blocks if b["name"] == name and b["time"] is not None and abs(b["time"] - time_) < 1e-6]
        if not c:
            raise RuntimeError(f"no {name} at time {time_} in the 3D preload hole results")
        out = np.zeros((n, cols))
        for k, v in c[-1]["values"].items():
            if k <= n:
                out[k - 1] = v[:cols]
        return out
    U1, U2 = field("DISP", 1.0, 3), field("DISP", 2.0, 3)
    S1 = field("STRESS", 1.0, 6)
    vm1 = _vm(S1)
    has_pe = any(b["name"] == "PE" for b in blocks)
    pe2 = field("PE", 2.0, 1)[:, 0] if has_pe else np.zeros(n)
    rh = p["hole_d"] / 2
    # hole growth along the pull: far point of the hole wall against the contact point, mid-thickness
    t = p["t"]
    wall = desc["wall"]
    mid = wall[np.argsort(np.abs(xyz[wall, 2] - t / 2))]
    zmid = xyz[mid[0], 2]
    ring = wall[np.abs(xyz[wall, 2] - zmid) < 1e-7]
    k_c = ring[np.argmin(xyz[ring, 0])]
    k_f = ring[np.argmax(xyz[ring, 0])]
    grow = lambda U: float(U[k_f, 0] - U[k_c, 0])
    # top corner at the contact point: how far it went down, and the flat it was pressed to
    corner = wall[np.abs(xyz[wall, 2] - t) < 1e-7]
    k_top = corner[np.argmin(xyz[corner, 0])]
    gaps = desc["gap_nodes"]
    clr, dirs = cone_gap(xyz[gaps], sup["screw_x"], p["cone_r"], t)
    shut1 = clr - np.einsum("ij,ij->i", U1[gaps], dirs) < 2e-4      # links closed under load (within 0.2 um)
    touch = gaps[shut1]
    ang = np.degrees(np.arctan2(xyz[touch, 1], -xyz[touch, 0])) if len(touch) else np.zeros(0)
    res = {
        "von_mises_peak": float(vm1.max()),
        "von_mises_peak_at": [float(v) for v in xyz[int(np.argmax(vm1))]],
        "plastic_strain_peak": float(pe2.max()),
        "plastic_strain_peak_at": [float(v) for v in xyz[int(np.argmax(pe2))]],
        "hole_growth_loaded_um": 1000 * grow(U1),
        "permanent_um": 1000 * grow(U2),
        "corner_down_loaded_um": -1000 * float(U1[k_top, 2]),
        "corner_down_permanent_um": -1000 * float(U2[k_top, 2]),
        "corner_back_permanent_um": -1000 * float(U2[k_top, 0]),
        "contact_angle_deg": float(ang.max()) if len(ang) else 0.0,
        "contact_depth_mm": float(t - xyz[touch, 2].min()) if len(touch) else 0.0,
        "n_links_closed": int(len(touch)),
        "n_elements": desc["n_el"], "n_links": desc["n_gap"],
    }
    res["view"] = view_data(desc, U1, U2, vm1, pe2, sup, p)
    return res


def view_data(desc, U1, U2, vm1, pe2, sup, p):
    """Outer faces of the bricks near the hole, for the 3D view of the page (half model;
    the page mirrors it about y = 0)."""
    xyz, hexes = desc["xyz"], desc["hexes"]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    seen = {}
    for hx in hexes:
        for f in faces:
            q = tuple(hx[list(f)])
            key = tuple(sorted(q))
            if key in seen:
                seen[key] = None
            else:
                seen[key] = q
    quads = np.array([q for q in seen.values() if q is not None])
    cen = xyz[quads].mean(axis=1)
    keep = (np.abs(cen[:, 0] - sup["screw_x"]) < CROP) & (cen[:, 1] < CROP) & (np.abs(cen[:, 1]) > 1e-9)
    quads = quads[keep]
    used = np.unique(quads)
    idx = -np.ones(len(xyz), int)
    idx[used] = np.arange(len(used))
    r = lambda a, k=5: np.round(np.asarray(a), k).tolist()
    return {"xyz": r(xyz[used]), "quads": idx[quads].tolist(),
            "u_load": r(U1[used], 6), "u_unload": r(U2[used], 6),
            "vm": r(vm1[used], 0), "peeq": r(pe2[used], 6),
            "screw": {"x": sup["screw_x"], "r": p["cone_r"], "t": p["t"]},
            "support": {"r_csk": sup["r_csk"], "outline": [q for q in sup["outline"] if q[1] <= CROP]},
            "hole_r": p["hole_d"] / 2}


def evaluate(p, case, work=None, log=None, progress=None):
    """The 3D preload hole for the design inputs p. Cached by its inputs in work/."""
    import life
    S = case["settings"]
    m = S["materials"][p["material"]]
    strength = life.MATERIALS[p["material"]]
    mat = {"E": float(m["E"]), "nu": float(m.get("nu", 0.3)), "Rp02": strength["Rp02"], "Rm": strength["Rm"]}
    sup = support_geometry(case, p)
    req = {"v": VERSION, "t": p["t"], "hole_d": p["hole_d"], "cone_r": p["cone_r"], "pull": p["pull"],
           "mat": mat, "geo": geometry(case), "ccx": tools.tool_version("ccx", "CCX"),
           "gmsh": tools.tool_version("gmsh", "GMSH")}
    work = Path(work or (HERE.parent.parent / "results" / HERE.name / "work"))
    d = work / ("screw3d-" + hashlib.sha1(json.dumps(req, sort_keys=True).encode()).hexdigest()[:12])
    f = d / "result.json"
    if f.exists():
        if log:
            log("preload hole in 3D: from the cache")
        if progress:
            progress.cached("screw3d")
        return json.loads(f.read_text(encoding="utf-8"))
    if progress:
        progress.start("screw3d", "load and unload")
    res = solve(d, p, mat, p["pull"], sup,
                on_time=(lambda t: progress.set(t / 2, key="screw3d")) if progress else None)
    if res.get("collapse"):
        res.update({"permanent": True, "plastic_strain_peak": EPS_AT_RM, "view": None})
    else:
        res.update({"collapse": False, "load_reached": 1.0,
                    "permanent": bool(res["plastic_strain_peak"] > 0.002)})
    res.update({"pull": p["pull"], "yield_strength": mat["Rp02"], "plastic_strain_limit": 0.002,
                "support_r_csk": sup["r_csk"], "ramp_drop": sup["drop"],
                "notes": ["3D solid sheet. The screw cone is a one-sided slide condition on the nodes, without friction.",
                          "The base under the strip holds the bottom face in z outside the countersink and before the cavity.",
                          "Left out: the 7 degree slope of the ramp, the end clamp on top, the slots round the clamp bosses.",
                          f"Plastic strain at the tensile strength taken as {EPS_AT_RM:.0%}: not confirmed."]})
    d.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(res), encoding="utf-8")
    return res
