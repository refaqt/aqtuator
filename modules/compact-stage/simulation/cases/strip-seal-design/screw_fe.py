# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""The strip end at the countersunk preload screw: does the hole deform for good?

The cone of the ISO 10642 M4 screw pushes on the outer side of the round hole in the
strip and so pulls the strip tight. The whole pull of one strip end goes through this
one contact. The model loads the contact to the pull and takes the load off again.
What stays behind is the permanent deformation.

Model (CalculiX, Gmsh for the mesh): the strip end as a flat sheet in plane stress, half
of it (the pull line is a symmetry line). The screw cone is a steel disk of the radius
where the cone touches. Steel with yield: the strip follows its 0.2 % proof strength and
tensile strength. Contact without friction.

What the model leaves out, and says so in its results:
- The cone is at 45 degrees, so it first touches the top corner of the hole edge, not
  the whole thickness. The corner is pressed flat over a small width (estimate in the
  results: 'corner_flat_mm'). The sheet model spreads the load over the thickness.
- The strip lies on the ramp under the end clamp; the push of the cone down onto the
  ramp and the friction there are not modelled.

Check: the peak pressure of the elastic model against the Hertz line-contact formula
(checks.py runs it).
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
VERSION = 3

# The screw: steel, kept elastic. ISO 898-1 gives no modulus; 210 000 MPa as EN 1993-1-1 3.2.6.
E_SCREW, NU_SCREW = 210000.0, 0.3
# Plastic strain where the strip reaches its tensile strength. The Alleima 11R51 sheet gives
# Rp0.2 and Rm, not this strain: 1 % is an assumption (not confirmed). It changes the
# result little, because Rm is only 4 % above Rp0.2.
EPS_AT_RM = 0.01
L_MODEL, W_MODEL = 30.0, 60.0          # mm of strip modelled past the hole, and across


def hertz(pull, t, r_cone, r_hole, E1, nu1, E2=E_SCREW, nu2=NU_SCREW):
    """Peak pressure (MPa) and half contact width (mm) of a pin in a larger hole, as a
    line contact of two cylinders (Hertz), the load spread over the thickness."""
    Es = 1 / ((1 - nu1 ** 2) / E1 + (1 - nu2 ** 2) / E2)
    R = 1 / (1 / r_cone - 1 / r_hole)
    q = pull / t
    return math.sqrt(q * Es / (math.pi * R)), math.sqrt(4 * q * R / (math.pi * Es))


def _mesh(work, rh, x_end, h_fine, grow):
    """Triangles of the half sheet with the hole at the origin; the contact point is at (-rh, 0)."""
    geo = f"""
SetFactory("OpenCASCADE");
Rectangle(1) = {{{x_end}, 0, 0, {L_MODEL - x_end}, {W_MODEL / 2}}};
Disk(2) = {{0, 0, 0, {rh}, {rh}}};
BooleanDifference{{ Surface{{1}}; Delete; }}{{ Surface{{2}}; Delete; }}
Field[2] = MathEval; Field[2].F = "{h_fine} + {grow} * Sqrt((x + {rh})^2 + y^2) ^ 1.3";
Background Field = 2;
Mesh.CharacteristicLengthMax = 3;
Mesh.CharacteristicLengthExtendFromBoundary = 0;
Mesh.CharacteristicLengthFromPoints = 0;
Mesh.CharacteristicLengthFromCurvature = 0;
Mesh.ElementOrder = 1;
"""
    g, m = Path(work) / "sheet.geo", Path(work) / "sheet.msh"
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


def build(work, p, mat, pull, plastic=True, h_fine=0.008, grow=0.05):
    """Write work/screw.inp. Returns what is needed to read the results."""
    t, rh, rc = p["t"], p["hole_d"] / 2, p["cone_r"]
    if rc >= rh:
        raise ValueError("the screw cone is larger than the hole")
    x_end = -rh - p["bridge"]
    xy, tris = _mesh(work, rh, x_end, h_fine, grow)
    # orient the triangles counter-clockwise
    a, b, c = xy[tris[:, 0]], xy[tris[:, 1]], xy[tris[:, 2]]
    flip = ((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])) < 0
    tris[flip] = tris[flip][:, [0, 2, 1]]
    ns = len(xy)
    L = []
    A = L.append
    A("** strip end at the preload screw, written by screw_fe.py")
    A("*NODE")
    for k, (x, y) in enumerate(xy):
        A(f"{k + 1}, {x:.7f}, {y:.7f}")
    # the screw: half disk, centre at (-(rh - rc), 0), polar grid; fine towards the contact
    xc = -(rh - rc)
    nr, nth = 14, 120
    rr = rc * (1 - (1 - np.linspace(0, 1, nr + 1)) ** 1.0 * 0.6)       # from 0.4 rc to rc
    # angles from the contact point (pointing to -x) round to the far side: finer at the contact
    s = np.linspace(0, 1, nth + 1)
    th = math.pi * s ** 1.8
    pin = {}
    for i in range(nr + 1):
        for k in range(nth + 1):
            nid = ns + 1 + i * (nth + 1) + k
            pin[(i, k)] = nid
            A(f"{nid}, {xc - rr[i] * math.cos(th[k]):.7f}, {rr[i] * math.sin(th[k]):.7f}")
    master = ns + 1 + (nr + 1) * (nth + 1)
    A(f"{master}, {xc:.7f}, 0.0")
    A("*ELEMENT, TYPE=CPS3, ELSET=SHEET")
    for e, tr in enumerate(tris):
        A(f"{e + 1}, {tr[0] + 1}, {tr[1] + 1}, {tr[2] + 1}")
    ne = len(tris)
    A("*ELEMENT, TYPE=CPS4, ELSET=PIN")
    outer = []
    eid = ne
    for i in range(nr):
        for k in range(nth):
            eid += 1
            # counter-clockwise node order (the angle itself runs clockwise); face S3 is the outer edge
            A(f"{eid}, {pin[(i, k)]}, {pin[(i, k + 1)]}, {pin[(i + 1, k + 1)]}, {pin[(i + 1, k)]}")
            if i == nr - 1:
                outer.append(eid)
    hole = [k + 1 for k in range(ns) if abs(math.hypot(*xy[k]) - rh) < 1e-4]
    far = [k + 1 for k in range(ns) if abs(xy[k][0] - L_MODEL) < 1e-6]
    sym = [k + 1 for k in range(ns) if abs(xy[k][1]) < 1e-9]
    core = [pin[(0, k)] for k in range(nth + 1)]
    psym = [pin[(i, k)] for i in range(nr + 1) for k in (0, nth)]
    for name, nodes in (("HOLE", hole), ("FAR", far), ("SYM", sym), ("CORE", core), ("PSYM", psym)):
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
    A(f"{t}")
    A("*SOLID SECTION, ELSET=PIN, MATERIAL=SCREW")
    A(f"{t}")
    A("*SURFACE, NAME=S_HOLE, TYPE=NODE")
    A("HOLE")
    A("*SURFACE, NAME=M_PIN")
    for e in outer:
        A(f"{e}, S3")
    A("*SURFACE INTERACTION, NAME=SI")
    A("*SURFACE BEHAVIOR, PRESSURE-OVERCLOSURE=LINEAR")
    A("5.0e7")
    A("*CONTACT PAIR, INTERACTION=SI, TYPE=NODE TO SURFACE")
    A("S_HOLE, M_PIN")
    A("*BOUNDARY")
    A("FAR, 1, 1")
    A("SYM, 2, 2")
    A("PSYM, 2, 2")
    A("CORE, 2, 2")
    A(f"{master}, 2, 2")
    A("*AMPLITUDE, NAME=UNLOAD, TIME=TOTAL TIME")
    A("0.0, 1.0, 1.0, 1.0, 2.0, 0.02")
    half = pull / 2

    def step(amp):
        A("*STEP, NLGEOM, INC=400")
        A("*STATIC")
        A("0.05, 1.0, 1e-5, 0.1")
        A("*CLOAD" + (", AMPLITUDE=UNLOAD" if amp else ""))
        A(f"{master}, 1, {-half:.6g}")
        A("*NODE PRINT, NSET=HOLE")
        A("U")
        A("*EL PRINT, ELSET=SHEET")
        A("S, PEEQ")
        A("*NODE PRINT, NSET=MASTER")
        A("U")
        A("*END STEP")
    step(False)
    step(True)
    (Path(work) / "screw.inp").write_text("\n".join(L) + "\n", encoding="utf-8")
    return {"xy": xy, "tris": tris, "hole": hole, "rh": rh, "n_el": ne}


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
        U = last("displacements", "HOLE", time)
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


def solve(work, p, mat, pull, plastic=True, threads=2, on_time=None, **mesh):
    work = Path(work)
    work.mkdir(parents=True, exist_ok=True)
    desc = build(work, p, mat, pull, plastic=plastic, **mesh)
    tools.run_ccx("screw", work, threads=threads, stall=240, on_time=on_time)
    why = tools.ccx_failed(work, "screw")
    if why:
        reached = _load_reached(work)
        if plastic and reached is not None and 0.2 < reached < 1.0 and "increment size smaller" in why:
            # The model carried a part of the pull and then found no balance any more: the
            # steel at the hole yields through. That is a result, not a failed run.
            return {"collapse": True, "load_reached": reached, "n_elements": desc["n_el"]}
        raise RuntimeError("CalculiX did not finish the preload hole model: " + why)
    r = _read(work, desc)
    xy, rh = desc["xy"], desc["rh"]
    S = r["load"]["S"]
    # columns: element, integration point, sxx, syy, szz, sxy, sxz, syz
    sxx, syy, sxy = S[:, 2], S[:, 3], S[:, 5]
    vm = np.sqrt(sxx ** 2 - sxx * syy + syy ** 2 + 3 * sxy ** 2)
    # contact pressure: the radial stress in the elements on the hole edge
    tri = desc["tris"][S[:, 0].astype(int) - 1]
    cen = xy[tri].mean(axis=1)
    on_edge = (np.abs(np.hypot(xy[tri][:, :, 0], xy[tri][:, :, 1]) - rh) < 1e-4).sum(axis=1) >= 2
    c, sn = cen[:, 0] / np.hypot(*cen.T), cen[:, 1] / np.hypot(*cen.T)
    srr = sxx * c * c + syy * sn * sn + 2 * sxy * sn * c
    pmin = np.where(on_edge, srr, 0.0)
    k_contact = min(desc["hole"], key=lambda n: (xy[n - 1][0] + rh) ** 2 + xy[n - 1][1] ** 2)
    k_far = min(desc["hole"], key=lambda n: (xy[n - 1][0] - rh) ** 2 + xy[n - 1][1] ** 2)
    grow = lambda tag: float(r[tag]["U"][k_far][0] - r[tag]["U"][k_contact][0])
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
                                                     (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])).sum()) * 2
    return res


def evaluate(p, case, work=None, log=None, progress=None):
    """The preload hole for the design inputs p. Cached by its inputs in work/."""
    import life
    S = case["settings"]
    m = S["materials"][p["material"]]
    strength = life.MATERIALS[p["material"]]
    mat = {"E": float(m["E"]), "nu": float(m.get("nu", 0.3)), "Rp02": strength["Rp02"], "Rm": strength["Rm"]}
    req = {"v": VERSION, "t": p["t"], "hole_d": p["hole_d"], "cone_r": p["cone_r"], "bridge": p["bridge"],
           "pull": p["pull"], "mat": mat, "ccx": tools.tool_version("ccx", "CCX")}
    work = Path(work or (HERE.parent.parent / "results" / HERE.name / "work"))
    d = work / ("screw-" + hashlib.sha1(json.dumps(req, sort_keys=True).encode()).hexdigest()[:12])
    f = d / "result.json"
    if f.exists():
        if progress:
            progress.cached("screw")
        return json.loads(f.read_text(encoding="utf-8"))
    if progress:
        progress.start("screw", "load and unload")
    res = solve(d, p, mat, p["pull"], on_time=(lambda t: progress.set(t / 2, key="screw")) if progress else None)
    p0, b = hertz(p["pull"], p["t"], p["cone_r"], p["hole_d"] / 2, mat["E"], mat["nu"])
    if res.get("collapse"):
        # no numbers at the full pull; the strain is at least the end of the material curve
        res.update({"pressure_peak": None, "von_mises_peak": None, "hole_growth_loaded_um": None,
                    "permanent_um": None, "plastic_strain_peak": EPS_AT_RM, "plastic_zone_mm2": None})
    else:
        res.update({"collapse": False, "load_reached": 1.0})
    res.update({
        "pull": p["pull"],
        "hertz_pressure": p0, "hertz_half_width": b,
        "bearing_stress": p["pull"] / (2 * b * p["t"]),
        "yield_strength": mat["Rp02"],
        # 0.2 % permanent strain is the measure the proof strength Rp0.2 itself uses
        "plastic_strain_limit": 0.002,
        "permanent": bool(res["plastic_strain_peak"] > 0.002),
        # the 45 degree cone presses with pull / cos(45) on the corner; a corner flattens until
        # it carries that at about 3 times the yield strength (indentation hardness, Tabor)
        "corner_flat_mm": (p["pull"] / math.cos(math.radians(45))) / (3 * mat["Rp02"]) / (2 * b),
        "notes": ["Sheet model: the load is spread over the strip thickness.",
                  "The 45 degree cone first touches the top corner of the hole edge. corner_flat_mm estimates "
                  "how wide that corner is pressed flat (hardness about 3 times the yield strength): an "
                  "estimate, not a model result.",
                  f"Plastic strain at the tensile strength taken as {EPS_AT_RM:.0%}: not confirmed."],
    })
    if res["collapse"]:
        res["notes"].insert(0, f"The model carried {res['load_reached']:.0%} of the pull and then found no balance: "
                               "the steel next to the hole yields through. The hole deforms permanently.")
    d.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(res), encoding="utf-8")
    return res
