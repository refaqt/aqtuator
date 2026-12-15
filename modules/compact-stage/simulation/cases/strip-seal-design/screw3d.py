# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""The strip end at the eccentric preload bolt (NBK SLEC-M4-B), in 3D.

Since 2026-12-14 an eccentric bolt sets the strip pull. Its round head (7 mm, 0.4 mm off the
screw axis) stands in a slot of the strip and pushes the outer side of the slot towards the
strip end. See docs/decisions/2026-12-14_eccentric-bolt-for-strip-preload.md.

The model (CalculiX, Gmsh for the mesh):

- The strip end is a solid sheet (bricks through the thickness), the whole width that is
  modelled (no symmetry plane). It is meshed flat and then laid on the R15 ramp and the
  floor of the strip pocket, as the CAD has it: the 20 degree slope at the head is in the
  model. The strip starts without stress (the bending onto the ramp is left out).
- The slot is the one of the CAD: a stadium, (head diameter + 2 slot gaps) along the
  strip, 2 e across, with round ends; cut square to the sheet.
- The head is a rigid upright cylinder. The input bolt_turn places it: 0 degrees is
  mid-stroke (the offset points across the strip, the head meets the slot side where it
  turns into the round end), 90 degrees is the end of the stroke (the head meets the
  middle of the straight side, the strip e further out). Every node of the slot side
  near the head has a one-sided link (CalculiX GAPUNI) along the level normal of the
  cylinder: it can slide up, down and along the head, but not into it. No friction.
  Because the strip slopes, its lower corner touches first, and the push lifts the edge.
- The base holds the underside along its normal, both ways (as the old screw model did; one
  link per node that can lift off did not converge). The base is there outside the
  counterbore round the screw axis and before the cavity in the base (with the bulge round
  the screw). Over the counterbore, round the slot, the strip is free, so the slot edge
  can lift.
- Steel with yield, large deflection. One step loads the full pull, the next takes it off
  again (2 % stays). What stays is the permanent deformation.

Left out: friction, the end clamp on top (it is loose while the bolt is set), and the
stress of bending the strip onto the ramp (elastic for 0.15 to 0.25 mm at R15).

Coordinates (mm), as the base: x from the base end into the stage, y across from the
middle of the slot, z up from the floor of the strip pocket.
"""
import hashlib
import json
import math
import subprocess
from pathlib import Path

import numpy as np

import tools

HERE = Path(__file__).resolve().parent
VERSION = 2                          # 2: the eccentric bolt in a slot (1 was the countersunk screw)
S_FAR, W_HALF = 30.0, 30.0           # mm of strip past the outer slot side, and half the width modelled
EPS_AT_RM = 0.01                     # as screw_fe.py: an assumption, not confirmed
K_GAP = 2.0e6                        # N/mm per link: stiff against a node load of a few N
CROP = 9.0                           # mm round the contact sent to the page
REACH = 0.25                         # mm: slot side nodes closer than this to the head get a link


def geometry(case):
    """[settings.screw3d] of case.toml with the CAD parameter names replaced by their values."""
    import design
    raw = dict(case["settings"]["screw3d"])
    names = [v for v in raw.values() if isinstance(v, str)]
    cad = design.cad_values(names)
    missing = [n for n in names if n not in cad]
    if missing:
        raise RuntimeError("CAD parameters not found for the preload bolt model: " + ", ".join(missing))
    return {k: float(cad[v]) if isinstance(v, str) else float(v) for k, v in raw.items()}


def bolt_geometry(case, p):
    """Sizes of the strip end, the slot, the head and the base for the design inputs p.

    As the strip build script (cad/parts/sealing-strip/build_model.py, slot_a_out): at
    mid-stroke the outer slot side meets the head head_d / 2 outside the screw axis, on the
    centre line of the strip, which lies on the ramp there. The strip length from its end to
    that side (the bridge) follows from it; it stays the same when the bolt turns."""
    s = geometry(case)
    t, R, e = p["t"], p["head_d"] / 2, p["head_e"]
    Rc = s["ramp_r"] + t / 2                              # centre line of the strip on the ramp

    def phi(x):                                         # angle on the ramp of plan x (x < ramp_x)
        return math.asin(min(1.0, max(0.0, (s["ramp_x"] - x) / Rc)))
    x_c = s["screw_x"] - R
    bridge = Rc * (phi(s["strip_end_x"]) - phi(x_c))
    turn = math.radians(p["bolt_turn"])
    shift = e * math.sin(turn)                          # the strip goes this much further out
    return {**s, "t": t, "R": R, "e": e, "Rc": Rc, "w": p["head_d"] + 2 * p["slot_gap"],
            "bridge": bridge, "a_out": Rc * phi(x_c - shift), "yh": e * math.cos(turn),
            "shift": shift, "r_cbore": R + e + s["cbore_gap"], "turn_deg": p["bolt_turn"]}


def lay(g, s, y, zeta):
    """Flat sheet coordinates -> base coordinates. s: along the strip from the outer slot
    side into the stage; zeta: through the thickness from the centre line (-t/2 to t/2).
    Returns the points and the outward normal of the strip there."""
    s, y, zeta = (np.asarray(v, float) for v in (s, y, zeta))
    a = g["a_out"] - s                                  # arc length on the ramp, towards the strip end
    ph = np.where(a > 0, a / g["Rc"], 0.0)
    xc = np.where(a > 0, g["ramp_x"] - g["Rc"] * np.sin(ph), g["ramp_x"] - a)
    zc = np.where(a > 0, -g["ramp_r"] + g["Rc"] * np.cos(ph), g["t"] / 2)
    nx, nz = -np.sin(ph), np.cos(ph)
    P = np.stack([xc + zeta * nx, np.broadcast_to(y, xc.shape), zc + zeta * nz], -1)
    N = np.stack([nx, np.zeros_like(nx), nz], -1)
    return P, N


def base_z(g, x):
    """Height of the base top (the ramp, then the pocket floor) at plan x."""
    x = np.asarray(x, float)
    d = np.clip(g["ramp_x"] - x, 0.0, None)
    return -g["ramp_r"] + np.sqrt(np.maximum(g["ramp_r"] ** 2 - d ** 2, 0.0))


def cavity_x(g, y):
    """x where the base cavity starts, at y from the screw axis: the end wall, with the bulge
    round the screw (a flat, then a convex and a concave arc; log 2026-11-24)."""
    x_wall, x_flat = g["cavity_x"], g["cavity_x"] + g["bulge_t"]
    yf, rb = g["bulge_flat"] / 2, g["bulge_r"]
    cx1, cx2 = x_flat - rb, x_wall + rb
    dy = math.sqrt(max(0.0, (2 * rb) ** 2 - (cx2 - cx1) ** 2))
    y2 = yf + dy
    y = np.abs(np.asarray(y, float))
    out = np.full(y.shape, x_wall)
    out[y <= yf] = x_flat
    b = (y > yf) & (y <= yf + dy / 2)
    out[b] = cx1 + np.sqrt(np.maximum(rb ** 2 - (y[b] - yf) ** 2, 0.0))
    c = (y > yf + dy / 2) & (y < y2)
    out[c] = cx2 - np.sqrt(np.maximum(rb ** 2 - (y[c] - y2) ** 2, 0.0))
    return out


def _mesh(work, g, h0, grow, layers):
    """Bricks of the sheet: a quad mesh of the flat face (Gmsh), stacked in layers through the
    thickness here. (A sweep inside Gmsh ignored the size field.)"""
    w, e = g["w"], g["e"]
    geo = f"""
SetFactory("OpenCASCADE");
Rectangle(1) = {{{-g['bridge']}, {-W_HALF}, 0, {S_FAR + g['bridge']}, {2 * W_HALF}}};
Disk(2) = {{{w / 2}, {e}, 0, {w / 2}, {w / 2}}};
Disk(3) = {{{w / 2}, {-e}, 0, {w / 2}, {w / 2}}};
Rectangle(4) = {{0, {-e}, 0, {w}, {2 * e}}};
BooleanUnion(5) = {{ Surface{{2}}; Delete; }}{{ Surface{{3, 4}}; Delete; }};
BooleanDifference{{ Surface{{1}}; Delete; }}{{ Surface{{5}}; Delete; }}
Field[1] = MathEval; Field[1].F = "{2 * h0} + {2 * grow} * Sqrt(x^2 + (y - ({g['yh']}))^2) ^ 1.3";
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
    gf, m = Path(work) / "sheet3d.geo", Path(work) / "sheet3d.msh"
    gf.write_text(geo, encoding="utf-8")
    subprocess.run([tools.find_tool("gmsh", "GMSH"), str(gf), "-2", "-format", "msh2", "-o", str(m)],
                   check=True, capture_output=True)
    lines = m.read_text().splitlines()
    i = lines.index("$Nodes")
    n = int(lines[i + 1])
    ids, sy = {}, []
    for k in range(n):
        v = lines[i + 2 + k].split()
        ids[int(v[0])] = k
        sy.append((float(v[1]), float(v[2])))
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
    sy = np.array(sy)
    used = np.unique(np.array(quads))
    remap = -np.ones(len(sy), int)
    remap[used] = np.arange(len(used))
    sy, quads = sy[used], remap[np.array(quads)]
    # make every quad counter-clockwise in (s, y)
    a, b, c = (sy[quads[:, k]] for k in range(3))
    flip = ((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])) < 0
    quads[flip] = quads[flip][:, [0, 3, 2, 1]]
    m2 = len(sy)
    zetas = np.linspace(-g["t"] / 2, g["t"] / 2, layers + 1)
    S = np.concatenate([np.column_stack([sy, np.full(m2, z)]) for z in zetas])   # (s, y, zeta)
    hexes = np.concatenate([np.hstack([quads + k * m2, quads + (k + 1) * m2]) for k in range(layers)])
    return S, hexes


def on_slot(g, s, y, tol=1e-4):
    """Is a flat point (s, y) on the slot outline?"""
    w, e = g["w"], g["e"]
    yy = np.abs(y)
    straight = (yy <= e + tol) & ((np.abs(s) < tol) | (np.abs(s - w) < tol))
    arc = (yy > e - tol) & (np.abs(np.hypot(s - w / 2, yy - e) - w / 2) < tol)
    return straight | arc


def head_gap(P, xh, yh, R):
    """Clearance of points P (n, 3) to the upright head cylinder, and the level direction in
    which a point closes the gap (towards the head axis)."""
    dx, dy = P[:, 0] - xh, P[:, 1] - yh
    rho = np.hypot(dx, dy)
    d = np.stack([-dx / rho, -dy / rho, np.zeros(len(P))], 1)
    return rho - R, d


def build(work, g, mat, pull, plastic=True, h0=0.03, grow=0.06, layers=5):
    """Write work/screw3d.inp. Returns what is needed to read the results."""
    S, hexes = _mesh(work, g, h0, grow, layers)
    xyz, nrm = lay(g, S[:, 0], S[:, 1], S[:, 2])
    ns = len(xyz)
    wall = on_slot(g, S[:, 0], S[:, 1])
    outer = wall & (S[:, 0] < g["w"] / 2)
    # the head: upright cylinder at yh; at x where it just touches the outer slot side
    R, yh = g["R"], g["yh"]
    cand = outer & (np.abs(xyz[:, 1] - yh) < R)
    xh = float(np.max(xyz[cand, 0] + np.sqrt(R ** 2 - (xyz[cand, 1] - yh) ** 2)))
    clr, dirs = head_gap(xyz, xh, yh, R)
    links = np.nonzero(outer & (clr < REACH))[0]
    bot = np.abs(S[:, 2] + g["t"] / 2) < 1e-9
    top = np.abs(S[:, 2] - g["t"] / 2) < 1e-9
    plan_r = np.hypot(xyz[:, 0] - g["screw_x"], xyz[:, 1])
    on_base = bot & (plan_r > g["r_cbore"]) & (xyz[:, 0] < cavity_x(g, xyz[:, 1]))
    far = np.abs(S[:, 0] - S_FAR) < 1e-6
    k_y = int(np.nonzero(far)[0][np.argmin(np.abs(xyz[far, 1]) + np.abs(S[far, 2]))])
    L = []
    A = L.append
    A("** strip end at the eccentric preload bolt in 3D, written by screw3d.py")
    A("*NODE")
    for k, (x, y, z) in enumerate(xyz):
        A(f"{k + 1}, {x:.7f}, {y:.7f}, {z:.7f}")
    head, ground, master = ns + 1, ns + 2, ns + 3
    zmid = float(xyz[links, 2].mean()) if len(links) else 0.0
    A(f"{head}, {xh:.7f}, {yh:.7f}, {zmid:.7f}")
    A(f"{ground}, {g['screw_x']:.7f}, 0.0, -1.0")
    A(f"{master}, {g['ramp_x'] + S_FAR:.7f}, 0.0, {g['t'] / 2:.7f}")
    A("*ELEMENT, TYPE=C3D8I, ELSET=SHEET")
    for e_, hx in enumerate(hexes):
        A(f"{e_ + 1}, " + ", ".join(str(q + 1) for q in hx))
    ne = len(hexes)
    eid = ne

    def gap(k, other, c, d):
        nonlocal eid
        eid += 1
        A("*ELEMENT, TYPE=GAPUNI, ELSET=G%d" % eid)
        A(f"{eid}, {k + 1}, {other}")
        A("*GAP, ELSET=G%d" % eid)
        A(f"{max(c, 0.0):.7e}, {d[0]:.7f}, {d[1]:.7f}, {d[2]:.7f}, 0., {K_GAP:.3e}")
    for k in links:
        gap(k, head, clr[k], dirs[k])
    for name, mask in (("FAR", far), ("WALL", wall), ("TOP", top)):
        A(f"*NSET, NSET={name}")
        A(tools.chunk(np.nonzero(mask)[0] + 1))
    A("*NSET, NSET=MASTER")
    A(f"{master}")
    for n in np.nonzero(far)[0] + 1:
        A("*EQUATION")
        A("2")
        A(f"{n}, 1, 1.0, {master}, 1, -1.0")
    # the base holds the bottom face along its normal (both ways, as the old model did: one-sided
    # links on all these nodes did not converge). On the floor that is z; on the ramp a mix of x and z.
    on_floor = on_base & (np.abs(nrm[:, 2]) > 1 - 1e-9)
    for k in np.nonzero(on_base & ~on_floor & ~far)[0]:
        nx, nz = nrm[k, 0], nrm[k, 2]
        A("*EQUATION")
        A("2")
        A(f"{k + 1}, 3, {nz:.9f}, {k + 1}, 1, {nx:.9f}")
    A("*NSET, NSET=FLOOR")
    A(tools.chunk(np.nonzero(on_floor)[0] + 1))
    A("*MATERIAL, NAME=STRIP")
    A("*ELASTIC")
    A(f"{mat['E']}, {mat['nu']}")
    if plastic:
        A("*PLASTIC")
        A(f"{mat['Rp02']:.1f}, 0.0")
        A(f"{mat['Rm']:.1f}, {EPS_AT_RM}")
    A("*SOLID SECTION, ELSET=SHEET, MATERIAL=STRIP")
    A("*BOUNDARY")
    A(f"{head}, 1, 3")
    A(f"{ground}, 1, 3")
    A("FAR, 3, 3")                                      # the magnets hold the flat strip down
    A("FLOOR, 3, 3")
    A(f"{k_y + 1}, 2, 2")
    A(f"{master}, 2, 3")
    A("*AMPLITUDE, NAME=UNLOAD, TIME=TOTAL TIME")
    A("0.0, 1.0, 1.0, 1.0, 2.0, 0.02")

    def step(amp):
        A("*STEP, NLGEOM, INC=400")
        A("*STATIC")
        A("0.05, 1.0, 1e-5, 0.1")
        A("*CLOAD" + (", AMPLITUDE=UNLOAD" if amp else ""))
        A(f"{master}, 1, {pull:.6g}")
        # every 4th increment and always the last one of a step: a run that stops early still
        # has a recent state, and the file stays near 20 MB instead of 100 MB
        A("*NODE FILE, FREQUENCY=4")
        A("U")
        A("*EL FILE, FREQUENCY=4")
        A("S, PEEQ")
        A("*NODE PRINT, NSET=MASTER")
        A("U")
        A("*END STEP")
    step(False)
    step(True)
    (Path(work) / "screw3d.inp").write_text("\n".join(L) + "\n", encoding="utf-8")
    return {"xyz": xyz, "S": S, "hexes": hexes, "n_el": ne, "n_links": len(links), "links": links,
            "n_base": int(on_base.sum()), "base": np.nonzero(on_base)[0], "wall": np.nonzero(wall)[0],
            "xh": xh, "yh": yh, "zmid": zmid}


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


def solve(work, g, mat, pull, plastic=True, threads=None, on_time=None, **mesh):
    work = Path(work)
    work.mkdir(parents=True, exist_ok=True)
    desc = build(work, g, mat, pull, plastic=plastic, **mesh)
    tools.run_ccx("screw3d", work, threads=threads, stall=600, on_time=on_time)
    why = tools.ccx_failed(work, "screw3d")
    if why:
        reached = _load_reached(work)
        if plastic and reached is not None and 0.2 < reached < 1.0 and "increment size smaller" in why:
            # the steel at the slot yields through: still show the last load that converged
            res = read_result(work, desc, g, last=True)
            res.update({"collapse": True, "load_reached": reached})
            return res
        raise RuntimeError("CalculiX did not finish the 3D preload bolt model: " + why)
    return read_result(work, desc, g)


def _vm(s):
    sxx, syy, szz, sxy, syz, szx = (s[:, k] for k in range(6))
    return np.sqrt(0.5 * ((sxx - syy) ** 2 + (syy - szz) ** 2 + (szz - sxx) ** 2) + 3 * (sxy ** 2 + syz ** 2 + szx ** 2))


def read_result(work, desc, g, last=False):
    """The numbers and the view. last: the run stopped early; use its last converged load
    for 'under load' and leave 'after unloading' the same."""
    xyz, S = desc["xyz"], desc["S"]
    n = len(xyz)
    blocks = read_frd(Path(work) / "screw3d.frd")

    def field(name, time_, cols):
        c = [b for b in blocks if b["name"] == name and b["time"] is not None and
             (time_ is None or abs(b["time"] - time_) < 1e-6)]
        if not c:
            raise RuntimeError(f"no {name} at time {time_} in the 3D preload bolt results")
        out = np.zeros((n, cols))
        for k, v in c[-1]["values"].items():
            if k <= n:
                out[k - 1] = v[:cols]
        return out
    t1, t2 = (None, None) if last else (1.0, 2.0)
    U1, U2 = field("DISP", t1, 3), field("DISP", t2, 3)
    vm1 = _vm(field("STRESS", t1, 6))
    has_pe = any(b["name"] == "PE" for b in blocks)
    pe2 = field("PE", t2, 1)[:, 0] if has_pe else np.zeros(n)
    # the contact point: the lowest corner of the slot side where the head touches
    links = desc["links"]
    clr, dirs = head_gap(xyz[links], desc["xh"], desc["yh"], g["R"])
    k_c = links[int(np.argmin(clr))]
    # the same point of the slot side on the top face, and the inner slot side opposite
    wall = desc["wall"]
    same = wall[(np.abs(S[wall, 1] - S[k_c, 1]) < 1e-6) & (np.abs(S[wall, 0] - S[k_c, 0]) < 1e-6)]
    k_top = same[np.argmax(S[same, 2])] if len(same) else k_c
    inner = wall[S[wall, 0] > g["w"] / 2]
    k_in = inner[np.argmin(np.hypot(S[inner, 0] - g["w"], S[inner, 1] - S[k_c, 1]) + np.abs(S[inner, 2] - S[k_c, 2]))]
    pull_dir = np.array([1.0, 0.0, 0.0])
    grow = lambda U: float((U[k_in] - U[k_c]) @ pull_dir)
    shut = clr - np.einsum("ij,ij->i", U1[links], dirs) < 2e-4          # links closed under load
    touch = links[shut]
    res = {
        "von_mises_peak": float(vm1.max()),
        "von_mises_peak_at": [float(v) for v in xyz[int(np.argmax(vm1))]],
        "plastic_strain_peak": float(pe2.max()),
        "plastic_strain_peak_at": [float(v) for v in xyz[int(np.argmax(pe2))]],
        "hole_growth_loaded_um": 1000 * grow(U1),
        "permanent_um": 1000 * grow(U2),
        "edge_up_loaded_um": 1000 * float(U1[k_top, 2]),
        "edge_up_permanent_um": 1000 * float(U2[k_top, 2]),
        "contact_length_mm": float(np.ptp(xyz[touch, 1])) if len(touch) > 1 else 0.0,
        "n_links_closed": int(len(touch)),
        "n_elements": desc["n_el"], "n_links": desc["n_links"], "n_base_nodes": desc["n_base"],
    }
    res["view"] = view_data(desc, U1, U2, vm1, pe2, g)
    return res


def view_data(desc, U1, U2, vm1, pe2, g):
    """Outer faces of the bricks near the head, the head and the base edges, for the 3D view
    of the page."""
    xyz, hexes = desc["xyz"], desc["hexes"]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    seen = {}
    for hx in hexes:
        for f in faces:
            q = tuple(hx[list(f)])
            key = tuple(sorted(q))
            seen[key] = None if key in seen else q
    quads = np.array([q for q in seen.values() if q is not None])
    cen = xyz[quads].mean(axis=1)
    keep = (np.abs(cen[:, 0] - desc["xh"]) < CROP) & (np.abs(cen[:, 1] - desc["yh"]) < CROP)
    quads = quads[keep]
    used = np.unique(quads)
    idx = -np.ones(len(xyz), int)
    idx[used] = np.arange(len(used))
    r = lambda a, k=4: np.round(np.asarray(a), k).tolist()
    # base edges at the base top: the counterbore circle and the cavity edge
    a = np.linspace(0, 2 * np.pi, 97)
    cx, cy = g["screw_x"] + g["r_cbore"] * np.cos(a), g["r_cbore"] * np.sin(a)
    ys = np.linspace(-CROP, CROP, 73)
    vx = cavity_x(g, ys)
    head_h = g.get("head_h", 3.0)
    return {"xyz": r(xyz[used]), "quads": idx[quads].tolist(),
            "u_load": r(U1[used], 5), "u_unload": r(U2[used], 5),
            "vm": r(vm1[used], 0), "peeq": r(pe2[used], 6),
            "head": {"x": desc["xh"], "y": desc["yh"], "r": g["R"], "z0": desc["zmid"] - head_h / 2,
                     "z1": desc["zmid"] + head_h / 2, "axis_x": g["screw_x"]},
            "support": {"cbore": r(np.column_stack([cx, cy, base_z(g, cx) - 0.01]), 3),
                        "cavity": r(np.column_stack([vx, ys, base_z(g, vx) - 0.01]), 3)},
            "target": [desc["xh"] - g["R"], desc["yh"], desc["zmid"]]}


def evaluate(p, case, work=None, log=None, progress=None):
    """The 3D preload bolt model for the design inputs p. Cached by its inputs in work/."""
    import life
    S = case["settings"]
    m = S["materials"][p["material"]]
    strength = life.MATERIALS[p["material"]]
    mat = {"E": float(m["E"]), "nu": float(m.get("nu", 0.3)), "Rp02": strength["Rp02"], "Rm": strength["Rm"]}
    g = bolt_geometry(case, p)
    req = {"v": VERSION, "pull": p["pull"], "mat": mat, "geo": g,
           "ccx": tools.tool_version("ccx", "CCX"), "gmsh": tools.tool_version("gmsh", "GMSH")}
    work = Path(work or (HERE.parent.parent / "results" / HERE.name / "work"))
    d = work / ("screw3d-" + hashlib.sha1(json.dumps(req, sort_keys=True).encode()).hexdigest()[:12])
    f = d / "result.json"
    if f.exists():
        if log:
            log("preload bolt in 3D: from the cache")
        if progress:
            progress.cached("screw3d")
        return json.loads(f.read_text(encoding="utf-8"))
    if progress:
        progress.start("screw3d", "load and unload")
    res = solve(d, g, mat, p["pull"],
                on_time=(lambda t: progress.set(t / 2, key="screw3d")) if progress else None)
    if res.get("collapse"):
        res.update({"permanent": True, "plastic_strain_peak": max(res["plastic_strain_peak"], EPS_AT_RM)})
    else:
        res.update({"collapse": False, "load_reached": 1.0,
                    "permanent": bool(res["plastic_strain_peak"] > 0.002)})
    res.update({"pull": p["pull"], "yield_strength": mat["Rp02"], "plastic_strain_limit": 0.002,
                "bolt_turn": p["bolt_turn"], "head_d": p["head_d"], "head_e": p["head_e"],
                "slot_w": g["w"], "cbore_r": g["r_cbore"], "bridge": g["bridge"],
                "notes": ["3D solid sheet on the ramp. The head is a rigid upright cylinder; the slot side slides on it "
                          "without friction.",
                          "The base holds the underside along its normal (it cannot lift off there), outside the "
                          "counterbore and before the cavity. Over the counterbore, round the slot, the strip is free.",
                          "Left out: friction, the end clamp (loose while the bolt is set), the stress of bending the "
                          "strip onto the ramp.",
                          f"Plastic strain at the tensile strength taken as {EPS_AT_RM:.0%}: not confirmed."]})
    if res["collapse"]:
        res["notes"].insert(0, f"The model carried {res['load_reached']:.0%} of the pull and then found no balance: "
                               "the steel at the slot yields through. The view shows the last load that converged.")
    d.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(res), encoding="utf-8")
    return res
