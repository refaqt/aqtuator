# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""The strip end at the eccentric preload bolt (NBK SLEC-M4-B), as a flat sheet: does the
slot deform for good?

The round head of the bolt stands in a slot of the strip and pushes the outer side of the
slot towards the strip end; so it pulls the strip tight. The whole pull of one strip end
goes through this one contact. The model loads the contact to the pull and takes the load
off again. What stays behind is the permanent deformation.

Model (CalculiX, Gmsh for the mesh): the strip end as a flat sheet in plane stress, the
whole width modelled. The slot is the stadium of the CAD; the head is a steel disk of the
head radius, placed by the input bolt_turn (as screw3d.py). Steel with yield: the strip
follows its 0.2 % proof strength and tensile strength. Contact without friction.

What the model leaves out, and says so in its results: the 20 degree slope of the strip at
the head (the 3D model screw3d.py has it), and the base under the strip.

Check: the peak pressure of the elastic model against the Hertz formula for a cylinder on
a flat edge (checks.py runs it). It holds for the middle of the straight side (bolt_turn 90).
"""
import hashlib
import json
import math
import re
import subprocess
from pathlib import Path

import numpy as np

import tools

HERE = Path(__file__).resolve().parent
VERSION = 4                            # 4: the eccentric bolt in a slot (3 was the countersunk screw)

# The bolt: steel, kept elastic. NBK gives no modulus; 210 000 MPa as EN 1993-1-1 3.2.6.
E_SCREW, NU_SCREW = 210000.0, 0.3
# Plastic strain where the strip reaches its tensile strength. The Alleima 11R51 sheet gives
# Rp0.2 and Rm, not this strain: 1 % is an assumption (not confirmed). It changes the
# result little, because Rm is only 4 % above Rp0.2.
EPS_AT_RM = 0.01
L_MODEL, W_MODEL = 30.0, 60.0          # mm of strip modelled past the slot side, and across
K_HOLD = 5.0                           # N/mm: the soft spring that holds the head before contact


def hertz(pull, t, r_head, E1, nu1, E2=E_SCREW, nu2=NU_SCREW):
    """Peak pressure (MPa) and half contact width (mm) of a cylinder on a flat edge (Hertz
    line contact), the load spread over the thickness."""
    Es = 1 / ((1 - nu1 ** 2) / E1 + (1 - nu2 ** 2) / E2)
    q = pull / t
    return math.sqrt(q * Es / (math.pi * r_head)), math.sqrt(4 * q * r_head / (math.pi * Es))


def _mesh(work, g, h_fine, grow):
    """Triangles of the sheet in flat coordinates: s along the strip from the outer slot side
    into the stage, y across from the middle of the slot. The head touches at (0, yh)."""
    w, e = g["w"], g["e"]
    geo = f"""
SetFactory("OpenCASCADE");
Rectangle(1) = {{{-g['bridge']}, {-W_MODEL / 2}, 0, {L_MODEL + g['bridge']}, {W_MODEL}}};
Disk(2) = {{{w / 2}, {e}, 0, {w / 2}, {w / 2}}};
Disk(3) = {{{w / 2}, {-e}, 0, {w / 2}, {w / 2}}};
Rectangle(4) = {{0, {-e}, 0, {w}, {2 * e}}};
BooleanUnion(5) = {{ Surface{{2}}; Delete; }}{{ Surface{{3, 4}}; Delete; }};
BooleanDifference{{ Surface{{1}}; Delete; }}{{ Surface{{5}}; Delete; }}
Field[2] = MathEval; Field[2].F = "{h_fine} + {grow} * Sqrt(x^2 + (y - ({g['yh']}))^2) ^ 1.3";
Background Field = 2;
Mesh.CharacteristicLengthMax = 3;
Mesh.CharacteristicLengthExtendFromBoundary = 0;
Mesh.CharacteristicLengthFromPoints = 0;
Mesh.CharacteristicLengthFromCurvature = 0;
Mesh.ElementOrder = 1;
"""
    gf, m = Path(work) / "sheet.geo", Path(work) / "sheet.msh"
    gf.write_text(geo, encoding="utf-8")
    subprocess.run([tools.find_tool("gmsh", "GMSH"), str(gf), "-2", "-format", "msh2", "-o", str(m)],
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
    tris = []
    for line in lines[j + 2: j + 2 + int(lines[j + 1])]:
        v = line.split()
        if v[1] == "2":
            tris.append([ids[int(q)] for q in v[-3:]])
    xy = np.array(xy)
    used = np.unique(np.array(tris))
    remap = -np.ones(len(xy), int)
    remap[used] = np.arange(len(used))
    return xy[used], remap[np.array(tris)]


def build(work, g, mat, pull, plastic=True, h_fine=0.008, grow=0.05):
    """Write work/screw.inp. Returns what is needed to read the results."""
    import screw3d
    xy, tris = _mesh(work, g, h_fine, grow)
    # orient the triangles counter-clockwise
    a, b, c = xy[tris[:, 0]], xy[tris[:, 1]], xy[tris[:, 2]]
    flip = ((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])) < 0
    tris[flip] = tris[flip][:, [0, 2, 1]]
    ns = len(xy)
    R, yh = g["R"], g["yh"]
    L = []
    A = L.append
    A("** strip end at the eccentric preload bolt, written by screw_fe.py")
    A("*NODE")
    for k, (x, y) in enumerate(xy):
        A(f"{k + 1}, {x:.7f}, {y:.7f}")
    # the head: a disk of radius R that touches the outer slot side at (0, yh); polar grid,
    # finer towards the contact (angle 0 points to -s)
    xc = R
    nr, nth = 14, 240
    rr = R * (1 - (1 - np.linspace(0, 1, nr + 1)) * 0.6)            # from 0.4 R to R
    u = np.linspace(-1, 1, nth + 1)
    th = math.pi * np.sign(u) * np.abs(u) ** 1.8
    pin = {}
    for i in range(nr + 1):
        for k in range(nth):                                       # th = -pi and pi are the same
            nid = ns + 1 + i * nth + k
            pin[(i, k)] = nid
            A(f"{nid}, {xc - rr[i] * math.cos(th[k]):.7f}, {yh + rr[i] * math.sin(th[k]):.7f}")
    master = ns + 1 + (nr + 1) * nth
    ground = master + 1
    A(f"{master}, {xc:.7f}, {yh:.7f}")
    A(f"{ground}, {xc + 1:.7f}, {yh:.7f}")
    A("*ELEMENT, TYPE=CPS3, ELSET=SHEET")
    for e_, tr in enumerate(tris):
        A(f"{e_ + 1}, {tr[0] + 1}, {tr[1] + 1}, {tr[2] + 1}")
    ne = len(tris)
    A("*ELEMENT, TYPE=CPS4, ELSET=PIN")
    outer = []
    eid = ne
    for i in range(nr):
        for k in range(nth):
            k2 = (k + 1) % nth
            eid += 1
            # counter-clockwise node order (the angle itself runs clockwise); face S3 is the outer edge
            A(f"{eid}, {pin[(i, k)]}, {pin[(i, k2)]}, {pin[(i + 1, k2)]}, {pin[(i + 1, k)]}")
            if i == nr - 1:
                outer.append(eid)
    slot = screw3d.on_slot(g, xy[:, 0], xy[:, 1])
    ring = [k + 1 for k in range(ns) if slot[k]]
    hole = [n for n in ring if xy[n - 1][0] < g["w"] / 2]          # the side the head can touch
    far = [k + 1 for k in range(ns) if abs(xy[k][0] - L_MODEL) < 1e-6]
    k_y = min(far, key=lambda n: abs(xy[n - 1][1]))
    core = [pin[(0, k)] for k in range(nth)]
    for name, nodes in (("HOLE", hole), ("SLOT", ring), ("FAR", far), ("CORE", core)):
        A(f"*NSET, NSET={name}")
        A(tools.chunk(nodes))
    A("*NSET, NSET=MASTER")
    A(f"{master}")
    for n in core:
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
    A("*MATERIAL, NAME=SCREW")
    A("*ELASTIC")
    A(f"{E_SCREW}, {NU_SCREW}")
    A("*SOLID SECTION, ELSET=SHEET, MATERIAL=STRIP")
    A(f"{g['t']}")
    A("*SOLID SECTION, ELSET=PIN, MATERIAL=SCREW")
    A(f"{g['t']}")
    A("*SURFACE, NAME=S_HOLE, TYPE=NODE")
    A("HOLE")
    A("*SURFACE, NAME=M_PIN")
    for e_ in outer:
        A(f"{e_}, S3")
    A("*SURFACE INTERACTION, NAME=SI")
    A("*SURFACE BEHAVIOR, PRESSURE-OVERCLOSURE=LINEAR")
    A("5.0e7")
    # The round head meets the straight side in one point, so at the start no slave node lies on
    # it and the contact would not hold the head. ADJUST puts the nodes closer than 0.02 um on
    # the head (|y| < 0.012 mm). A larger value makes a kink in the side and a false pressure peak.
    A("*CONTACT PAIR, INTERACTION=SI, TYPE=NODE TO SURFACE, ADJUST=0.00002")
    A("S_HOLE, M_PIN")
    # The head touches the straight side in one point, so at the start no contact holds it. A
    # soft spring to the ground does, until the contact closes; it takes K_HOLD * (a few um).
    if K_HOLD:
        A(f"*ELEMENT, TYPE=SPRINGA, ELSET=HOLD")
        A(f"{eid + 1}, {master}, {ground}")
        A("*SPRING, ELSET=HOLD")
        A("")
        A(f"{K_HOLD}")
    A("*BOUNDARY")
    A(f"{ground}, 1, 3")
    if K_HOLD:
        A(f"{master}, 3, 3")                                    # the spring is a 3D element
    A("FAR, 1, 1")
    A(f"{k_y}, 2, 2")
    A("CORE, 2, 2")
    A(f"{master}, 2, 2")
    A("*AMPLITUDE, NAME=UNLOAD, TIME=TOTAL TIME")
    A("0.0, 1.0, 1.0, 1.0, 2.0, 0.02")

    def step(amp):
        A("*STEP, NLGEOM, INC=400")
        A("*STATIC")
        A("0.05, 1.0, 1e-5, 0.1")
        A("*CLOAD" + (", AMPLITUDE=UNLOAD" if amp else ""))
        A(f"{master}, 1, {-pull:.6g}")
        A("*NODE PRINT, NSET=SLOT")
        A("U")
        A("*EL PRINT, ELSET=SHEET")
        A("S, PEEQ")
        A("*NODE PRINT, NSET=MASTER")
        A("U")
        A("*END STEP")
    step(False)
    step(True)
    (Path(work) / "screw.inp").write_text("\n".join(L) + "\n", encoding="utf-8")
    return {"xy": xy, "tris": tris, "hole": hole, "ring": ring, "n_el": ne, "g": g}


_ELS = ("stresses", "equivalent plastic strain")


def _read(work, desc):
    """Results at the end of the load step (time 1) and after unloading (time 2)."""
    text = (Path(work) / "screw.dat").read_text(encoding="utf-8", errors="replace").splitlines()
    head = re.compile(r"\s*(.+?)\s*\(.*?\)\s*for set\s+(\S+)\s+and time\s+(\S+)", re.I)
    blocks, cur = [], None
    for line in text:
        m = head.match(line)
        if m:
            cur = {"kind": m.group(1).lower(), "set": m.group(2).upper(), "time": float(m.group(3)), "rows": []}
            blocks.append(cur)
            continue
        parts = line.split()
        if cur is None or not parts:
            continue
        try:
            cur["rows"].append([float(v) for v in parts])
        except ValueError:
            cur = None

    def last(kind, sset, time):
        c = [b for b in blocks if b["kind"].startswith(kind) and b["set"] == sset and abs(b["time"] - time) < 1e-6]
        if not c:
            raise RuntimeError(f"no '{kind}' for {sset} at time {time} in the screw results")
        return np.array(c[-1]["rows"])
    out = {}
    for tag, time in (("load", 1.0), ("unload", 2.0)):
        U = last("displacements", "SLOT", time)
        S = last("stresses", "SHEET", time)
        P = last("equivalent plastic strain", "SHEET", time) if any(
            b["kind"].startswith("equivalent") for b in blocks) else None
        out[tag] = {"U": {int(r[0]): r[1:3] for r in U}, "S": S, "peeq": P}
    return out


def _load_reached(work):
    """Share of the pull that the load step carried (step 1 of the .sta file), or None."""
    last = None
    for ln in (Path(work) / "screw.sta").read_text(encoding="utf-8", errors="replace").splitlines():
        f = ln.split()
        if len(f) >= 7 and f[0] == "1" and f[1].isdigit():
            last = float(f[5])
    return last


def solve(work, g, mat, pull, plastic=True, threads=2, on_time=None, **mesh):
    """Load and unload the slot side. g is screw3d.bolt_geometry for the design inputs."""
    import screw3d
    work = Path(work)
    work.mkdir(parents=True, exist_ok=True)
    desc = build(work, g, mat, pull, plastic=plastic, **mesh)
    tools.run_ccx("screw", work, threads=threads, stall=240, on_time=on_time)
    why = tools.ccx_failed(work, "screw")
    if why:
        reached = _load_reached(work)
        if plastic and reached is not None and 0.2 < reached < 1.0 and "increment size smaller" in why:
            # The model carried a part of the pull and then found no balance any more: the
            # steel at the slot yields through. That is a result, not a failed run.
            return {"collapse": True, "load_reached": reached, "n_elements": desc["n_el"]}
        raise RuntimeError("CalculiX did not finish the preload bolt sheet model: " + why)
    r = _read(work, desc)
    xy = desc["xy"]
    S = r["load"]["S"]
    # columns: element, integration point, sxx, syy, szz, sxy, sxz, syz
    sxx, syy, szz, sxy, sxz, syz = S[:, 2:8].T
    # all six parts: the plane stress elements of CalculiX do not give szz = 0 exactly
    vm = np.sqrt(0.5 * ((sxx - syy) ** 2 + (syy - szz) ** 2 + (szz - sxx) ** 2) + 3 * (sxy ** 2 + sxz ** 2 + syz ** 2))
    # contact pressure: the stress along the line from the head centre, in the elements on the
    # slot edge
    tri = desc["tris"][S[:, 0].astype(int) - 1]
    on = screw3d.on_slot(g, xy[:, 0], xy[:, 1])
    on_edge = on[tri].sum(axis=1) >= 2
    cen = xy[tri].mean(axis=1) - np.array([g["R"], g["yh"]])
    d = np.hypot(*cen.T)
    c, sn = cen[:, 0] / d, cen[:, 1] / d
    srr = sxx * c * c + syy * sn * sn + 2 * sxy * sn * c
    pmin = np.where(on_edge, srr, 0.0)
    # the slot gets longer: the far side (s = w) against the contact point (s = 0), on the line
    # through the head centre
    def near(s0):
        return min(desc["ring"], key=lambda n: (xy[n - 1][0] - s0) ** 2 + (xy[n - 1][1] - g["yh"]) ** 2)
    k_contact, k_far = near(0.0), near(g["w"])

    def grow(tag):
        return float(r[tag]["U"][k_far][0] - r[tag]["U"][k_contact][0])
    peeq = r["unload"]["peeq"]
    res = {"pressure_peak": float(-pmin.min()), "von_mises_peak": float(vm.max()),
           "hole_growth_loaded_um": 1000 * grow("load"),
           "permanent_um": 1000 * grow("unload") if plastic else 0.0,
           "plastic_strain_peak": float(peeq[:, 2].max()) if peeq is not None else 0.0,
           "n_elements": desc["n_el"]}
    if peeq is not None:
        # size of the zone with more than 0.2 % plastic strain: its elements, by their area
        el = peeq[peeq[:, 2] > 0.002][:, 0].astype(int)
        tri = desc["tris"][np.unique(el) - 1] if len(el) else np.zeros((0, 3), int)
        a, b, c = (xy[tri[:, k]] for k in range(3)) if len(tri) else (np.zeros((0, 2)),) * 3
        res["plastic_zone_mm2"] = float(0.5 * np.abs((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) -
                                                     (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])).sum())
    return res


def evaluate(p, case, work=None, log=None, progress=None):
    """The slot side at the preload bolt for the design inputs p. Cached by its inputs in work/."""
    import life
    import screw3d
    S = case["settings"]
    m = S["materials"][p["material"]]
    strength = life.MATERIALS[p["material"]]
    mat = {"E": float(m["E"]), "nu": float(m.get("nu", 0.3)), "Rp02": strength["Rp02"], "Rm": strength["Rm"]}
    g = screw3d.bolt_geometry(case, p)
    req = {"v": VERSION, "t": p["t"], "R": g["R"], "e": g["e"], "w": g["w"], "yh": round(g["yh"], 9),
           "bridge": round(g["bridge"], 9), "pull": p["pull"], "mat": mat, "ccx": tools.tool_version("ccx", "CCX")}
    work = Path(work or (HERE.parent.parent / "results" / HERE.name / "work"))
    d = work / ("screw-" + hashlib.sha1(json.dumps(req, sort_keys=True).encode()).hexdigest()[:12])
    f = d / "result.json"
    if f.exists():
        if progress:
            progress.cached("screw")
        return json.loads(f.read_text(encoding="utf-8"))
    if progress:
        progress.start("screw", "load and unload")
    res = solve(d, g, mat, p["pull"], on_time=(lambda t: progress.set(t / 2, key="screw")) if progress else None)
    p0, b = hertz(p["pull"], p["t"], g["R"], mat["E"], mat["nu"])
    if res.get("collapse"):
        # no numbers at the full pull; the strain is at least the end of the material curve
        res.update({"pressure_peak": None, "von_mises_peak": None, "hole_growth_loaded_um": None,
                    "permanent_um": None, "plastic_strain_peak": EPS_AT_RM, "plastic_zone_mm2": None})
    else:
        res.update({"collapse": False, "load_reached": 1.0})
    res.update({
        "pull": p["pull"], "bolt_turn": p["bolt_turn"], "head_d": p["head_d"], "bridge": g["bridge"],
        "hertz_pressure": p0, "hertz_half_width": b,
        "bearing_stress": p["pull"] / (2 * b * p["t"]),
        "yield_strength": mat["Rp02"],
        # 0.2 % permanent strain is the measure the proof strength Rp0.2 itself uses
        "plastic_strain_limit": 0.002,
        "permanent": bool(res["plastic_strain_peak"] > 0.002),
        "notes": ["Sheet model: the load is spread evenly over the strip thickness. The 20 degree slope "
                  "of the strip at the head is not in it (the 3D model has it).",
                  f"Plastic strain at the tensile strength taken as {EPS_AT_RM:.0%}: not confirmed."],
    })
    if res["collapse"]:
        res["notes"].insert(0, f"The model carried {res['load_reached']:.0%} of the pull and then found no balance: "
                               "the steel next to the slot yields through. The slot deforms permanently.")
    d.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(res), encoding="utf-8")
    return res
