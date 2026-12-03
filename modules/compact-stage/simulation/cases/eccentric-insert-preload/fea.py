# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Finite element model of one eccentric countersunk insert joint.

What it models (half model, cut on the plane y = 0 through the screw axis
and the eccentricity):

- the M4 screw (ISO 10642, 90 degree head) as a round bar of the stress
  diameter d_s, bonded to the guide block over the thread length;
- a piece of the QEH15SA block (steel, elastic) with its side face 4 mm from
  the screw axis;
- a piece of carriage-bottom (7075-T6) on the block top, with the reference
  shoulder against the block side;
- the insert in the counterbore of the carriage, bonded to it, with its 90
  degree countersink off the screw axis by e.

The screw is tightened with a CalculiX pre-tension section: first the head
is pulled down onto the cone (step 1, displacement), then the preload force
from the tightening torque is applied (step 2). The carriage already touches
the shoulder at the start, so the whole eccentricity e must be taken up by
the screw, the insert, the carriage and the block. This is the residual
eccentricity delta = e - s of the analytical model.

Coordinates: mm, screw axis on x = y = 0, block top z = 0, +x points from
the screw to the block side (the shoulder). Units: N, mm, MPa.

The module does not need FreeCAD. It needs the Gmsh and CalculiX programs
that come with FreeCAD (see find_tool).
"""
import math
import os
import re
import shutil
import subprocess
from pathlib import Path


# ---------------------------------------------------------------------------
# tools

def find_tool(name, env):
    """Gmsh or CalculiX: from an environment variable, the PATH, or FreeCAD."""
    if os.environ.get(env):
        return os.environ[env]
    found = shutil.which(name)
    if found:
        return found
    candidates = [Path("/opt/freecad/bin") / name,
                  Path("C:/Program Files/FreeCAD 1.1/bin") / (name + ".exe"),
                  Path("C:/Program Files/FreeCAD 1.0/bin") / (name + ".exe")]
    for c in candidates:
        if c.is_file():
            return str(c)
    raise RuntimeError(f"{name} not found: set {env} or put it on the PATH")


# ---------------------------------------------------------------------------
# geometry

def geo_text(g):
    """Gmsh (OpenCASCADE) script for the half model. g is a dict of sizes."""
    e = g["e"]
    t_f = g["floor"]                 # carriage floor under the insert
    h_i = g["insert_h"]
    z_top = t_f + h_i                # top of carriage and insert
    r_s = g["d_s"] / 2               # screw bar radius
    r_cs = g["cs_d"] / 2             # countersink top radius
    r_h = g["dk"] / 2                # head top radius
    lift = g["lift"]                 # head lift at the start
    z_head_top = z_top - (r_cs - r_h) + lift
    z_head_bot = z_head_top - (r_h - r_s)
    z_cut = g["z_cut"]
    m = g["engage"]
    W = g["half_w"]                  # half model width in y
    xs = g["side_x"]                 # block side face
    L = []
    a = L.append
    a('SetFactory("OpenCASCADE");')
    a("Geometry.OCCBoundsUseStl = 1;")
    # --- screw: thread part, free part, upper part, head
    a(f"Cylinder(1) = {{0,0,{-m},0,0,{m-0.5},{r_s}}};")             # bonded thread
    a(f"Cylinder(2) = {{0,0,-0.5,0,0,{z_cut+0.5},{r_s}}};")         # free, below the cut
    a(f"Cylinder(3) = {{0,0,{z_cut},0,0,{z_head_bot-z_cut},{r_s}}};")
    a(f"Cone(4) = {{0,0,{z_head_bot},0,0,{z_head_top-z_head_bot},{r_s},{r_h}}};")
    # --- block piece, with the tapped hole and a 0.5 mm chamfer zone
    a(f"Box(10) = {{-9,-{W},-10,{xs+9},{2*W},10}};")
    a(f"Cylinder(11) = {{0,0,{-m-0.5},0,0,{m+0.6},{r_s}}};")
    a(f"Cylinder(12) = {{0,0,-0.5,0,0,0.6,{r_s+0.35}}};")
    a("BooleanDifference(13) = { Volume{10}; Delete; }{ Volume{11,12}; Delete; };")
    # --- carriage piece: plate over the block plus the shoulder
    a(f"Box(20) = {{-9,-{W},0,{xs+6+9},{2*W},{z_top}}};")
    a(f"Box(21) = {{{xs},-{W},-5,6,{2*W},5}};")
    a("BooleanUnion(22) = { Volume{20}; Delete; }{ Volume{21}; Delete; };")
    a(f"Box(23) = {{{xs-0.7},-{W},-0.7,1.4,{2*W},1.4}};")          # corner relief
    a(f"Cylinder(24) = {{0,0,-1,0,0,{t_f+2},{g['hole_d']/2}}};")   # clearance hole
    a(f"Cylinder(25) = {{0,0,{t_f},0,0,{h_i+1},{g['insert_d']/2}}};")  # counterbore
    a("BooleanDifference(26) = { Volume{22}; Delete; }{ Volume{23,24,25}; Delete; };")
    # --- insert with the eccentric countersink and hole
    a(f"Cylinder(30) = {{0,0,{t_f},0,0,{h_i},{g['insert_d']/2}}};")
    cone_h = r_cs - g["hole_d"] / 2
    a(f"Cone(31) = {{{e},0,{z_top-cone_h},0,0,{cone_h+0.001},{g['hole_d']/2},{r_cs+0.001}}};")
    a(f"Cylinder(32) = {{{e},0,{t_f-1},0,0,{h_i+2},{g['hole_d']/2}}};")
    a("BooleanDifference(33) = { Volume{30}; Delete; }{ Volume{31,32}; Delete; };")
    # --- half model: keep y >= 0
    # Cut each part on its own: one Boolean on all parts would make them
    # conformal, so the carriage and the block would share nodes (glued).
    for k, v in enumerate((1, 2, 3, 4, 13, 26, 33)):
        a(f"Box({90 + k}) = {{-20,-{W+1},-20,40,{W+1},{z_top+20}}};")
        a(f"BooleanDifference{{ Volume{{{v}}}; Delete; }}{{ Volume{{{90 + k}}}; Delete; }}")
    # Bonded groups: screw parts with each other and the thread with the block;
    # insert with carriage. Contact faces stay as separate, coincident faces.
    a("BooleanFragments{ Volume{1,2,3,4,13}; Delete; }{}")
    a("BooleanFragments{ Volume{26,33}; Delete; }{}")
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------------------
# meshing: the volumes are found again by their bounding boxes in a second
# script, which also sets the mesh sizes and writes the mesh.

def mesh_script(g, vols):
    """vols: name -> list of volume tags, decided by classify()."""
    L = []
    a = L.append
    for name, tags in vols.items():
        a(f'Physical Volume("{name}") = {{{",".join(map(str, tags))}}};')
    fine = g["mesh_fine"]
    coarse = g["mesh_coarse"]
    a(f"Mesh.MeshSizeMax = {coarse};")
    a(f"Mesh.MeshSizeMin = {fine*0.5};")
    a("MeshSize{ PointsOf{ Volume{:}; } } = %g;" % coarse)
    fine_vols = vols["screw"] + vols["insert"]
    a("MeshSize{ PointsOf{ Volume{%s}; } } = %g;" % (",".join(map(str, fine_vols)), g["mesh_screw"]))
    # finer near the contact faces of the carriage and the block
    a(f"Field[1] = Box; Field[1].VIn = {g['mesh_screw']}; Field[1].VOut = {coarse};")
    a(f"Field[1].XMin = -4; Field[1].XMax = {g['side_x']+1}; Field[1].YMin = 0; "
      f"Field[1].YMax = 4; Field[1].ZMin = -6; Field[1].ZMax = {g['floor']+g['insert_h']};")
    a(f"Field[1].Thickness = 2;")
    a(f"Field[2] = Box; Field[2].VIn = {fine}; Field[2].VOut = {coarse};")
    a(f"Field[2].XMin = -5; Field[2].XMax = 5; Field[2].YMin = 0; Field[2].YMax = 5; "
      f"Field[2].ZMin = {g['floor']+g['insert_h']-3}; Field[2].ZMax = {g['floor']+g['insert_h']+1};")
    a("Field[3] = Min; Field[3].FieldsList = {1, 2};")
    a("Background Field = 3;")
    a("Mesh.MeshSizeExtendFromBoundary = 0;")
    a("Mesh.Algorithm3D = 1;")
    a("Mesh.ElementOrder = 2;")
    a("Mesh.SecondOrderLinear = 1;")
    a("Mesh.Optimize = 1;")
    a("Mesh.MshFileVersion = 2.2;")
    a("Mesh 3;")
    return "\n".join(L) + "\n"


def run(cmd, cwd, log):
    with open(log, "w") as f:
        p = subprocess.run(cmd, cwd=cwd, stdout=f, stderr=subprocess.STDOUT)
    return p.returncode


def build_mesh(g, work, gmsh):
    """Write the geometry, find each volume, mesh, return the parsed mesh."""
    work.mkdir(parents=True, exist_ok=True)
    geo = work / "model.geo"
    geo.write_text(geo_text(g))
    # 1) list the volumes with their bounding boxes
    probe = work / "probe.geo"
    probe.write_text(f'Merge "model.geo";\n'
                     'vs[] = Volume{:};\n'
                     'For i In {0:#vs[]-1}\n'
                     '  bb[] = BoundingBox Volume{vs[i]};\n'
                     '  Printf("VOL %g %g %g %g %g %g %g", vs[i], bb[0], bb[1], bb[2], bb[3], bb[4], bb[5]);\n'
                     'EndFor\n')
    out = subprocess.run([gmsh, "-0", "probe.geo"], cwd=work, capture_output=True, text=True)
    vols = {}
    for line in (out.stdout + out.stderr).splitlines():
        mm = re.search(r"VOL (\S+) (\S+) (\S+) (\S+) (\S+) (\S+) (\S+)", line)
        if mm:
            v = [float(x) for x in mm.groups()]
            vols[int(v[0])] = v[1:]
    if not vols:
        raise RuntimeError("Gmsh listed no volumes:\n" + out.stdout[-2000:] + out.stderr[-2000:])
    names = classify(g, vols)
    (work / "mesh.geo").write_text(f'Merge "model.geo";\n' + mesh_script(g, names))
    rc = run([gmsh, "-3", "mesh.geo", "-o", "mesh.msh", "-format", "msh22", "-nt", "4"],
             work, work / "gmsh.log")
    if rc != 0 or not (work / "mesh.msh").is_file():
        raise RuntimeError("Gmsh failed, see " + str(work / "gmsh.log"))
    return names


def classify(g, vols):
    """Name each volume by where it is. Fails if the count is not as expected."""
    z_top = g["floor"] + g["insert_h"]
    out = {"screw": [], "block": [], "carriage": [], "insert": []}
    r_ins = g["insert_d"] / 2
    for tag, (x0, y0, z0, x1, y1, z1) in vols.items():
        if x0 > -9.01 and x1 <= g["side_x"] + 1e-3 and z1 <= 1e-3 and z0 < -9.9:
            out["block"].append(tag)
        elif x0 < -8.99 and x1 > g["side_x"] + 5:
            out["carriage"].append(tag)
        elif abs(x0 + r_ins) < 1e-3 and abs(x1 - r_ins) < 1e-3 and z0 > g["floor"] - 1e-3:
            out["insert"].append(tag)
        elif x1 - x0 < g["dk"] + 0.01:
            out["screw"].append(tag)
    expect = {"screw": 4, "block": 1, "carriage": 1, "insert": 1}
    for k, n in expect.items():
        if len(out[k]) != n:
            raise RuntimeError(f"found {len(out[k])} {k} volumes, expected {n}: {vols}")
    return out


# ---------------------------------------------------------------------------
# mesh reading

GMSH_TO_CCX_TET10 = [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]
# Faces of a C3D10 by corner nodes (1-based in the CalculiX manual).
TET_FACES = {1: (0, 1, 2), 2: (0, 3, 1), 3: (1, 3, 2), 4: (2, 3, 0)}


def read_msh(path):
    nodes, elems = {}, []
    with open(path) as f:
        lines = iter(f.read().splitlines())
    for line in lines:
        if line == "$Nodes":
            n = int(next(lines))
            for _ in range(n):
                p = next(lines).split()
                nodes[int(p[0])] = (float(p[1]), float(p[2]), float(p[3]))
        elif line == "$Elements":
            n = int(next(lines))
            for _ in range(n):
                p = [int(x) for x in next(lines).split()]
                etype, ntags = p[1], p[2]
                if etype == 11:  # 10-node tetrahedron
                    phys = p[3]
                    conn = p[3 + ntags:]
                    elems.append((phys, [conn[i] for i in GMSH_TO_CCX_TET10]))
    return nodes, elems


# ---------------------------------------------------------------------------
# CalculiX deck

def face_sets(nodes, elems, part_ids, test):
    """Element faces of the given parts whose 3 corner nodes all pass test(x, y, z)."""
    out = []
    for eid, (phys, conn) in enumerate(elems, start=1):
        if phys not in part_ids:
            continue
        for fnum, corners in TET_FACES.items():
            if all(test(*nodes[conn[c]]) for c in corners):
                out.append((eid, fnum))
    return out


def write_deck(g, m, work, phys_ids):
    """phys_ids: name -> gmsh physical id. Returns facts needed for post."""
    nodes, elems = m
    tol = 1e-4
    xs = g["side_x"]
    z_top = g["floor"] + g["insert_h"]
    e = g["e"]
    r_cs = g["cs_d"] / 2
    hole_r = g["hole_d"] / 2
    S, B, C, I = (phys_ids[k] for k in ("screw", "block", "carriage", "insert"))
    lift = g["lift"]
    r_s = g["d_s"] / 2
    r_h = g["dk"] / 2
    z_head_top = z_top - (r_cs - r_h) + lift
    z_head_bot = z_head_top - (r_h - r_s)

    def on_head_cone(x, y, z):
        r = math.hypot(x, y)
        return (z_head_bot - tol <= z <= z_head_top + tol and
                abs((r - r_s) - (z - z_head_bot)) < 2e-3 and r > r_s + 0.05)

    def on_insert_cone(x, y, z):
        r = math.hypot(x - e, y)
        return (abs((r - hole_r) - (z - (z_top - (r_cs - hole_r)))) < 2e-3 and
                z > z_top - (r_cs - hole_r) + 1e-3)

    surf = {
        "HEAD": face_sets(nodes, elems, {S}, on_head_cone),
        "CONE": face_sets(nodes, elems, {I}, on_insert_cone),
        "CBOT": face_sets(nodes, elems, {C}, lambda x, y, z: abs(z) < tol and x < xs - 0.69),
        "BTOP": face_sets(nodes, elems, {B}, lambda x, y, z: abs(z) < tol),
        "CSH": face_sets(nodes, elems, {C}, lambda x, y, z: abs(x - xs) < tol and z < -0.69),
        "BSIDE": face_sets(nodes, elems, {B}, lambda x, y, z: abs(x - xs) < tol and z > -6),
        "PT": face_sets(nodes, elems, {S}, lambda x, y, z: abs(z - g["z_cut"]) < tol),
    }
    # The pre-tension surface: faces of the elements above the cut only.
    pt = []
    for eid, fnum in surf["PT"]:
        conn = elems[eid - 1][1]
        zc = sum(nodes[n][2] for n in conn[:4]) / 4
        if zc > g["z_cut"]:
            pt.append((eid, fnum))
    surf["PT"] = pt
    for k, v in surf.items():
        if not v:
            raise RuntimeError(f"surface {k} is empty: the geometry or the tolerance is wrong")

    # Cut the screw at z_cut: the elements above the cut get their own copy of
    # each node on the cut. Equations below tie the two faces together, with
    # the opening along z carried by one reference node (pt_node). A force on
    # that node is the screw force. This replaces *PRE-TENSION SECTION, which
    # gave a wrong section force with C3D10 elements in CalculiX 2.24 (tested
    # on a clamped bar: 7 MPa instead of 114 MPa).
    cut = sorted({n for phys, conn in elems if phys == S for n in conn
                  if abs(nodes[n][2] - g["z_cut"]) < tol})
    dup = {}
    top = max(nodes)
    for n in cut:
        top += 1
        dup[n] = top
        nodes[top] = nodes[n]
    for phys, conn in elems:
        if phys == S and sum(nodes[n][2] for n in conn[:4]) / 4 > g["z_cut"]:
            for i, n in enumerate(conn):
                if n in dup:
                    conn[i] = dup[n]

    sym = [n for n, (x, y, z) in nodes.items() if abs(y) < tol]
    fixed = [n for n, (x, y, z) in nodes.items() if abs(z + 10) < tol]
    # Weak springs hold the carriage before its contacts close: two carriage
    # nodes far apart, each with a spring along x and one along z.
    carriage_nodes = sorted({n for phys, conn in elems if phys == C for n in conn})
    far = [min(carriage_nodes, key=lambda n: (nodes[n][0] + 9) ** 2 + (nodes[n][2] - z_top) ** 2
               + nodes[n][1] ** 2),
           min(carriage_nodes, key=lambda n: (nodes[n][0] - xs - 6) ** 2 + (nodes[n][2] - z_top) ** 2
               + nodes[n][1] ** 2)]
    pt_node = max(nodes) + 1
    ground, springs = [], []
    gn = pt_node
    for n in far:
        x, y, z = nodes[n]
        for d in ((1, 0, 0), (0, 0, 1)):
            gn += 1
            ground.append((gn, (x + d[0], y, z + d[2])))
            springs.append((n, gn))
    head_node = min((n for phys, conn in elems if phys == S for n in conn),
                    key=lambda n: nodes[n][0] ** 2 + nodes[n][1] ** 2 + (nodes[n][2] - z_head_top) ** 2)

    L = []
    a = L.append
    a("*NODE")
    for n, (x, y, z) in nodes.items():
        a(f"{n},{x:.9g},{y:.9g},{z:.9g}")
    a(f"{pt_node},0,0,{g['z_cut']}")
    for n, (x, y, z) in ground:
        a(f"{n},{x:.9g},{y:.9g},{z:.9g}")
    for name, pid in phys_ids.items():
        a(f"*ELEMENT,TYPE=C3D10,ELSET={name.upper()}")
        for eid, (phys, conn) in enumerate(elems, start=1):
            if phys == pid:
                a(f"{eid}," + ",".join(map(str, conn)))
    a("*ELEMENT,TYPE=SPRINGA,ELSET=ESPRING")
    for i, (n1, n2) in enumerate(springs):
        a(f"{len(elems) + 1 + i},{n1},{n2}")
    for k, v in surf.items():
        a(f"*SURFACE,NAME={k},TYPE=ELEMENT")
        for eid, fnum in v:
            a(f"{eid},S{fnum}")
    a("*NSET,NSET=NSYM")
    a(chunk(sym))
    a("*NSET,NSET=NFIX")
    a(chunk(fixed))
    a("*NSET,NSET=NGROUND")
    a(chunk([n for n, _ in ground]))
    a("*NSET,NSET=NPTN")
    a(str(pt_node))
    a("*NSET,NSET=NHEAD")
    a(str(head_node))
    a("*SPRING,ELSET=ESPRING")
    a("")
    a(f"{g['spring_k']}")
    # Materials
    for name, mat in g["materials"].items():
        a(f"*MATERIAL,NAME={name}")
        a("*ELASTIC")
        a(f"{mat['E']},{mat['nu']}")
        if mat.get("plastic"):
            a("*PLASTIC")
            for s, eps in mat["plastic"]:
                a(f"{s},{eps}")
    a("*SOLID SECTION,ELSET=SCREW,MATERIAL=SCREW")
    a("*SOLID SECTION,ELSET=BLOCK,MATERIAL=BLOCK")
    a("*SOLID SECTION,ELSET=CARRIAGE,MATERIAL=CARRIAGE")
    a("*SOLID SECTION,ELSET=INSERT,MATERIAL=INSERT")
    # Cut constraint: same x and y on both faces (y is already fixed on the
    # symmetry plane), z opening = displacement 1 of pt_node.
    a("*EQUATION")
    sym_set = set(sym)
    for n, d in dup.items():
        a("3")
        a(f"{d},3,1.,{n},3,-1.,{pt_node},1,-1.")
        a("2")
        a(f"{d},1,1.,{n},1,-1.")
        if n not in sym_set:
            a("2")
            a(f"{d},2,1.,{n},2,-1.")
    # Contact
    k_pen = g["contact_stiffness"]
    for pair, (slave, master) in {"HC": ("HEAD", "CONE"), "TOP": ("CBOT", "BTOP"),
                                   "SH": ("CSH", "BSIDE")}.items():
        a(f"*SURFACE INTERACTION,NAME=I{pair}")
        a("*SURFACE BEHAVIOR,PRESSURE-OVERCLOSURE=LINEAR")
        a(f"{k_pen}")
        a("*FRICTION")
        a(f"{g['mu'][pair]},{g['stick_slope']}")
        a(f"*CONTACT PAIR,INTERACTION=I{pair},TYPE=SURFACE TO SURFACE")
        a(f"{slave},{master}")

    def bcs():
        a("*BOUNDARY")
        a("NSYM,2,2")
        a("NFIX,1,3")
        a("NGROUND,1,3")
        a(f"{pt_node},2,3")

    # Step 1: pull the head down by a set amount (displacement control), to
    # first contact and on to about the preload. Step 2: hold the preload
    # force itself (force control), now that every contact is closed.
    a("*STEP,INC=400")
    a("*STATIC")
    a("0.1,1.,1e-6,0.2")
    a("*CONTROLS,PARAMETERS=FIELD")
    a(f"{g['tol_force']},{g['tol_disp']}")
    bcs()
    a("*BOUNDARY")
    a(f"{pt_node},1,1,{-(lift - e + g['shortening'])}")
    # A small seating load presses the carriage onto the block top and
    # against the block side, so these contacts carry force from the first
    # increment. Step 2 removes it (*CLOAD,OP=NEW).
    a("*CLOAD")
    for n in far:
        a(f"{n},3,{-g['seat_fz'] / len(far)}")
        a(f"{n},1,{-g['seat_fx'] / len(far)}")
    outputs(a, pt_node)
    a("*END STEP")
    a("*STEP,INC=400")
    a("*STATIC")
    a("0.25,1.,1e-6,0.5")
    a("*BOUNDARY,OP=NEW")
    a("NSYM,2,2")
    a("NFIX,1,3")
    a("NGROUND,1,3")
    a(f"{pt_node},2,3")
    a("*CLOAD,OP=NEW")
    a(f"{pt_node},1,{-g['preload'] / 2}")      # half model: half the preload; minus = tension
    outputs(a, pt_node)
    a("*END STEP")
    (work / "joint.inp").write_text("\n".join(L) + "\n")
    return {"surf": surf, "pt_node": pt_node, "head_node": head_node, "n_nodes": len(nodes), "n_elems": len(elems),
            "surfaces": {k: len(v) for k, v in surf.items()}}


def outputs(a, pt_node):
    a("*NODE FILE")
    a("U")
    a("*EL FILE")
    a("S,PEEQ")
    a("*NODE PRINT,NSET=NPTN")
    a("U")
    a("*NODE PRINT,NSET=NHEAD")
    a("U")
    a("*CONTACT FILE")
    a("CDIS,CSTR")


def chunk(ids, n=12):
    ids = list(ids)
    return "\n".join(",".join(map(str, ids[i:i + n])) for i in range(0, len(ids), n))
