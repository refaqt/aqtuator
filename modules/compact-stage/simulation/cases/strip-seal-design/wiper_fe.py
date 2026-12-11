# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""2D model of a wiper cross-section pressed on the strip (Gmsh and CalculiX).

Plane strain, 1 mm deep, large deflection. The strip is a rigid flat under the
wiper. Its top starts at v = 0, the lowest point of the free section.

Jobs:
- "static": the flat moves up to the largest press-in. No sliding.
- "slide+" / "slide-": a staircase. The flat moves up one level, then slides
  `slide` mm along +u (or -u) with friction, then up one more level, and so on to
  the largest press-in. The force at the end of each slide is the force while the
  carriage moves in that direction. (Pressing while sliding was tried first: the
  lip tip can then move faster than the flat, so the friction changes sign. The
  staircase avoids that.)

Result per job: the line force F (N per mm of wiper length) against the press-in,
the friction force, the contact width and centre, and the deformed shape at
each press-in in the table.
"""
import math
import subprocess
from pathlib import Path

import numpy as np

import materials
from tools import chunk, find_tool, read_dat, run_ccx, ccx_failed


def geo_text(sec, h):
    """Gmsh script: the outer region with the inserts as holes, and the inserts."""
    L = ["// wiper section, written by wiper_fe.py", f"h = {h};", "Mesh.RecombineAll = 1;",
         "Mesh.Algorithm = 8;", "Mesh.SubdivisionAlgorithm = 1;", "Mesh.ElementOrder = 1;",
         "Mesh.MshFileVersion = 2.2;"]
    p = 0
    loops = []
    for r in sec["regions"]:
        ids = []
        for (u, v) in r["points"]:
            p += 1
            L.append(f"Point({p}) = {{{u:.6f}, {v:.6f}, 0, h}};")
            ids.append(p)
        loops.append(ids)
    line = 0
    loop_ids = []
    for k, ids in enumerate(loops):
        lines = []
        for i in range(len(ids)):
            line += 1
            L.append(f"Line({line}) = {{{ids[i]}, {ids[(i + 1) % len(ids)]}}};")
            lines.append(line)
        L.append(f"Curve Loop({100 + k}) = {{{', '.join(map(str, lines))}}};")
        loop_ids.append(100 + k)
    holes = ", ".join(str(i) for i in loop_ids[1:])
    L.append(f"Plane Surface(1) = {{{loop_ids[0]}{', ' + holes if holes else ''}}};")
    for k in range(1, len(loop_ids)):
        L.append(f"Plane Surface({k + 1}) = {{{loop_ids[k]}}};")
    for k in range(len(loop_ids)):
        L.append(f"Physical Surface({k + 1}) = {{{k + 1}}};")
    L.append("Mesh 2;")
    return "\n".join(L) + "\n"


def read_msh(path):
    """Nodes {id: (u, v)} and quad8 elements [(region, [8 node ids])] of a Gmsh 2.2 file."""
    lines = Path(path).read_text().splitlines()
    nodes, elems = {}, []
    i = 0
    while i < len(lines):
        if lines[i] == "$Nodes":
            n = int(lines[i + 1])
            for k in range(n):
                f = lines[i + 2 + k].split()
                nodes[int(f[0])] = (float(f[1]), float(f[2]))
            i += n + 2
        elif lines[i] == "$Elements":
            n = int(lines[i + 1])
            for k in range(n):
                f = list(map(int, lines[i + 2 + k].split()))
                etype, ntag = f[1], f[2]
                if etype in (3, 2):      # 4-node quadrangle, 3-node triangle
                    elems.append((f[3], f[3 + ntag:]))
            i += n + 2
        else:
            i += 1
    return nodes, elems


def _on_segment(p, a, b, tol=1e-6):
    ax, ay = a
    bx, by = b
    px, py = p
    l2 = (bx - ax) ** 2 + (by - ay) ** 2
    t = ((px - ax) * (bx - ax) + (py - ay) * (by - ay)) / l2
    if t < -1e-9 or t > 1 + 1e-9:
        return False
    cx, cy = ax + t * (bx - ax), ay + t * (by - ay)
    return math.hypot(px - cx, py - cy) < tol


def _boundary_faces(elems):
    """Outer boundary of the mesh: element edges used once. Returns
    {edge key: (element index, face number 1..4, (corner, mid, corner))}."""
    count = {}
    info = {}
    for ie, (_, en) in enumerate(elems):
        n = len(en)
        corners = en
        for k in range(n):
            key = tuple(sorted((corners[k], corners[(k + 1) % n])))
            count[key] = count.get(key, 0) + 1
            info[key] = (ie, k + 1, (corners[k], corners[(k + 1) % n]))
    return {k: v for k, v in info.items() if count[k] == 1}


def build(sec, mats, body_key, job_kind, press_max, mu, work, h=0.5, slide=1.0, n_inc=30, n_levels=8):
    """Write the mesh and the CalculiX deck. Returns the model description."""
    if mats[body_key].get("kind") == "felt":
        # felt (plain C3D8, see below) at 0.25 mm stopped at the first increment
        # (tested); 0.5 mm works, and a felt block hardly bends, so it needs no finer mesh
        h = max(h, 0.5)
    work = Path(work)
    work.mkdir(parents=True, exist_ok=True)
    geo = work / "section.geo"
    msh = work / "section.msh"
    if not msh.exists():
        geo.write_text(geo_text(sec, h))
        gmsh = find_tool("gmsh", "GMSH")
        r = subprocess.run([gmsh, str(geo), "-2", "-o", str(msh), "-format", "msh2"],
                           capture_output=True, text=True)
        if r.returncode != 0 or not msh.exists():
            raise RuntimeError("Gmsh failed on the wiper section: " + (r.stdout + r.stderr)[-500:])
    nodes, elems = read_msh(msh)
    umin = min(u for u, _ in nodes.values())
    umax = max(u for u, _ in nodes.values())

    # A slice 1 mm deep: one layer of 3D elements (C3D8I or C3D8 for felt, C3D6), held at u_z = 0 on
    # both faces. This is plane strain; 3D contact in CalculiX is more robust than
    # its 2D elements, which it expands to 3D itself.
    lines = []
    a = lines.append
    a("** wiper section (plane strain slice), written by wiper_fe.py")
    nmax = max(nodes)
    off = nmax
    a("*NODE")
    for nid, (u, v) in sorted(nodes.items()):
        a(f"{nid}, {u:.6f}, {v:.6f}, 0.0")
        a(f"{nid + off}, {u:.6f}, {v:.6f}, 1.0")
    nid = 2 * nmax
    # rigid flat under the wiper, its top face at v = 0, wider than the slice
    # the staircase slides n_levels times, so the flat reaches that far on each side
    ext = 3.0 + slide * n_levels + press_max
    fu = np.linspace(umin - ext, umax + ext, int((umax - umin + 2 * ext) / 0.5) + 1)
    fz = [-0.5, 1.5]
    back, front = {}, {}
    for i, u in enumerate(fu):
        for k, z in enumerate(fz):
            nid += 1
            back[i, k] = nid
            a(f"{nid}, {u:.6f}, -1.0, {z}")
            nid += 1
            front[i, k] = nid
            a(f"{nid}, {u:.6f}, 0.0, {z}")
    ref, rot = nid + 1, nid + 2
    a(f"{ref}, {0.5 * (umin + umax):.6f}, -0.5, 0.5")
    a(f"{rot}, {0.5 * (umin + umax):.6f}, -0.5, 0.5")
    eid = 0
    by_region = {}
    for ie, (reg, en) in enumerate(elems):
        by_region.setdefault(reg, []).append((ie, en))
    region_sets = []
    for reg, els in sorted(by_region.items()):
        quads = [en for _, en in els if len(en) == 4]
        tris = [en for _, en in els if len(en) == 3]
        name = f"REG{reg}"
        region_sets.append((reg, name))
        key = sec["regions"][reg - 1]["material"]
        foam = mats.get(body_key if key == "body" else key, {}).get("kind") == "felt"
        if quads:
            # felt: plain C3D8. With C3D8I the sliding felt jobs diverged (tested);
            # felt hardly bends, so the incompatible modes add nothing there
            a(f"*ELEMENT, TYPE={'C3D8' if foam else 'C3D8I'}, ELSET={name}")
            for en in quads:
                eid += 1
                a(f"{eid}, " + ", ".join(map(str, list(en) + [n + off for n in en])))
        if tris:
            a(f"*ELEMENT, TYPE=C3D6, ELSET={name}")
            for en in tris:
                eid += 1
                a(f"{eid}, " + ", ".join(map(str, list(en) + [n + off for n in en])))
    flat_eids = []
    a("*ELEMENT, TYPE=C3D8, ELSET=FLAT")
    for i in range(len(fu) - 1):
        q = [(i, 0), (i, 1), (i + 1, 1), (i + 1, 0)]
        eid += 1
        flat_eids.append(eid)
        a(f"{eid}, " + ", ".join(str(back[c]) for c in q) + ", " + ", ".join(str(front[c]) for c in q))

    faces = _boundary_faces(elems)
    bnd = set(n for _, _, tri in faces.values() for n in tri)
    clamped = sorted(n for n in bnd if any(_on_segment(nodes[n], p0, p1) for p0, p1 in sec["clamped"]))
    if not clamped:
        raise RuntimeError("no mesh node lies on a clamped edge of the section")
    free = sorted(bnd - set(clamped))
    a("*NSET, NSET=NCLAMP")
    a(chunk(clamped + [n + off for n in clamped]))
    a("*NSET, NSET=NFREE")
    a(chunk(free + [n + off for n in free]))
    a("*NSET, NSET=NSLICE")
    a(chunk(sorted(nodes) + [n + off for n in sorted(nodes)]))
    a("*NSET, NSET=NALL")
    a(chunk(sorted(nodes)))
    a("*NSET, NSET=NREF")
    a(f"{ref}")
    # materials
    used = {}
    for reg, name in region_sets:
        key = sec["regions"][reg - 1]["material"]
        mkey = body_key if key == "body" else key
        if mkey not in mats:
            raise ValueError(f"material '{mkey}' is not in the material list")
        used[mkey] = mats[mkey]
        a(f"*SOLID SECTION, ELSET={name}, MATERIAL=M_{_safe(mkey)}")
    for mkey, mat in used.items():
        materials.card("M_" + _safe(mkey), mat, a)
    a("*MATERIAL, NAME=RIGID")
    a("*ELASTIC")
    a("210000, 0.3")
    a("*SOLID SECTION, ELSET=FLAT, MATERIAL=RIGID")
    a(f"*RIGID BODY, ELSET=FLAT, REF NODE={ref}, ROT NODE={rot}")
    # contact: every free boundary node of the wiper on the top face of the flat
    a("*SURFACE, NAME=SLAVE, TYPE=NODE")
    a("NFREE")
    a("*SURFACE, NAME=MASTER")
    for e in flat_eids:
        a(f"{e}, S2")
    a("*SURFACE INTERACTION, NAME=SI")
    E_body = materials.youngs(mats[body_key])
    # quasi-bilinear law: K, sigma_inf (small tension at large clearance, about 0.25 % of
    # the contact stress expected) and c0 (see strip_fe.py)
    a("*SURFACE BEHAVIOR, PRESSURE-OVERCLOSURE=LINEAR")
    # contact and stick stiffness scale with the wiper material: a fixed floor (tried
    # first) is hundreds of times stiffer than soft felt and stopped the felt jobs
    a(f"{200.0 * E_body:.6g}, {2.5e-3 * 0.1 * E_body:.6g}, 0.001")
    if mu > 0:
        # stick slope: 20 E for rubber (tested on the HEMW); 0.2 E for felt, where 20 E
        # and 2 E stopped the sliding jobs (tested). At 0.2 E the felt sticks for about
        # mu p / (0.2 E), some 0.25 mm, before it slides; each slide is 1 mm.
        felt = mats[body_key].get("kind") == "felt"
        a("*FRICTION")
        a(f"{mu}, {(0.2 if felt else 20.0) * E_body:.6g}")
    a("*CONTACT PAIR, INTERACTION=SI, TYPE=NODE TO SURFACE")
    a("SLAVE, MASTER")
    a("*BOUNDARY")
    a("NSLICE, 3, 3")
    a("NCLAMP, 1, 3")
    a(f"{rot}, 1, 3")
    a(f"{ref}, 3, 3")

    def step(du, dv, n, first=None):
        a("*STEP, NLGEOM, INC=1000")
        a("*STATIC")
        f0 = first or 1.0 / n
        a(f"{f0:.6g}, 1.0, 1e-7, {1.0 / n:.6g}")
        a("*BOUNDARY")
        a(f"{ref}, 1, 1, {du:.6g}")
        a(f"{ref}, 2, 2, {dv:.6g}")
        a("*NODE PRINT, NSET=NREF")
        a("RF, U")
        a("*NODE PRINT, NSET=NALL")
        a("U")
        a("*END STEP")

    if job_kind == "static":
        step(0.0, press_max, n_inc, first=0.2 / n_inc)
        slide_ends = []
    else:
        sgn = 1.0 if job_kind == "slide+" else -1.0
        levels = press_max * np.arange(1, n_levels + 1) / n_levels
        slide_ends = []
        for k, v in enumerate(levels):
            step(sgn * slide * k, v, 4, first=0.25 if k else 0.1)
            step(sgn * slide * (k + 1), v, 3, first=0.2)
            slide_ends.append(2.0 * (k + 1))          # total time at the end of this slide
    work.joinpath("wiper.inp").write_text("\n".join(lines) + "\n")
    return {"nodes": nodes, "elems": elems, "ref": ref, "free": free, "clamped": clamped,
            "slide_ends": slide_ends, "umin": umin, "umax": umax}


def _safe(key):
    return "".join(c if c.isalnum() else "_" for c in key).upper()


def solve(sec, mats, body_key, job_kind, press_max, mu, work, on_line=None, threads=None, on_time=None, **kw):
    """Build, run and read one job. Returns curves and shapes."""
    desc = build(sec, mats, body_key, job_kind, press_max, mu, work, **kw)
    if (Path(work) / "wiper.dat").exists():
        (Path(work) / "wiper.dat").unlink()
    # a diverging contact job can hang on one increment for hours: stop it after 4 min
    run_ccx("wiper", work, threads=threads, on_line=on_line, stall=240, on_time=on_time)
    dat = Path(work) / "wiper.dat"
    blocks = read_dat(dat) if dat.exists() else []
    reason = ccx_failed(work, "wiper")
    nodes = desc["nodes"]
    ref = desc["ref"]
    # pair the reference-node blocks (forces and displacements) with the all-node blocks
    rows = []
    shapes = []
    for b in blocks:
        if b["set"] == "NREF" and b["kind"] == "forces":
            rows.append({"time": b["time"], "rf": b["rows"][ref]})
        elif b["set"] == "NREF" and b["kind"] == "displacements":
            rows[-1]["u"] = b["rows"][ref]
        elif b["set"] == "NALL" and b["kind"] == "displacements":
            shapes.append(b["rows"])
    out = []
    for r, U in zip(rows, shapes):
        dv = r["u"][1]
        fu, fv = r["rf"][0], r["rf"][1]
        # contact: free nodes that sit on the flat (within 0.5 % of the press-in or 1 um)
        tol = max(1e-3, 0.005 * abs(dv))
        cu = [nodes[n][0] + U[n][0] for n in desc["free"] if nodes[n][1] + U[n][1] <= dv + tol]
        out.append({"press": dv, "slide": r["u"][0], "force": fv, "friction": fu,
                    "contact_u": [min(cu), max(cu)] if cu else None, "U": U,
                    "time": r["time"]})
    if not out:
        raise RuntimeError("CalculiX gave no result for the wiper section: "
                           + (reason or "no output in wiper.dat") + f" (see {Path(work) / 'wiper.log'})")
    return {"desc": desc, "points": out, "error": reason, "kind": job_kind}


def curve(result, kind):
    """Press-in, force and friction along the pressing phase (ascending press-in)."""
    pts = [p for p in result["points"]]
    if kind != "static":
        # the end of each slide of the staircase
        ends = result["desc"]["slide_ends"]
        pts = [p for p in pts if any(abs(p["time"] - e) < 1e-6 for e in ends)]
    pts = sorted(pts, key=lambda p: p["press"])
    return ([0.0] + [p["press"] for p in pts], [0.0] + [p["force"] for p in pts],
            [0.0] + [p["friction"] for p in pts], pts)
