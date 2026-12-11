# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Run the eccentric-insert-preload case.

    doqs sim run modules/compact-stage/eccentric-insert-preload

Stages (DOQS_STAGE):

- `all` (default): analytical sweep, then every finite element run in
  case.toml [fea], then the report. A finite element run whose inputs did
  not change since its result in work/ is reused; set FEA_FORCE=1 to run all.
- `post`: report again from the finite element results in work/.

Every stage also runs the rail pin model (rail_pin.py) and the eccentric
clamping screw model (eccentric_screw.py), which need no finite element run.
`python3 rail_pin.py` and `python3 eccentric_screw.py` run them alone.

Writes results/eccentric-insert-preload/outputs.json (read by doqs), and
results/eccentric-insert-preload/web.json (read by the results page export).
The Gmsh and CalculiX files stay in results/eccentric-insert-preload/work/.

Needs Python 3.11 or newer and the gmsh and ccx programs (FreeCAD ships both;
see fea.find_tool). No Python packages.
"""
import concurrent.futures as cf
import hashlib
import json
import math
import os
import subprocess
import sys
import time
import tomllib
from pathlib import Path

HERE = Path(os.environ.get("DOQS_CASE_DIR", Path(__file__).resolve().parent))
RESULTS = Path(os.environ.get("DOQS_RESULTS_DIR", HERE.parent.parent / "results" / HERE.name))
WORK = RESULTS / "work"
STAGE = os.environ.get("DOQS_STAGE", "all")
sys.path.insert(0, str(HERE))

import eccentric_screw  # noqa: E402
import fea    # noqa: E402
import model  # noqa: E402
import post   # noqa: E402
import rail_pin  # noqa: E402

CASE = tomllib.loads((HERE / "case.toml").read_text(encoding="utf-8"))
S = CASE["settings"]
F = CASE["fea"]


def base_params():
    p = {k: v for k, v in S.items() if not isinstance(v, (dict, list))}
    p["floor"] = S["carriage_t"] - S["insert_h"]
    return model.derive(p)


# ---------------------------------------------------------------------------
# analytical sweep

def analytical():
    p = base_params()
    deltas = [round(0.0025 * i, 4) for i in range(0, 41)]
    sweep = [model.evaluate(p, d) for d in deltas]
    floors = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 11.0, 13.0, 15.0]
    by_floor = []
    for fl in floors:
        q = model.with_geometry(p, fl)
        row = {"floor_mm": fl, "l_bend_mm": q["l_bend"]}
        row["delta_max_mm"] = model.delta_limit(q)
        row["delta_max_service_mm"] = model.delta_limit(q, "util_service")
        row["lateral_at_max_n"] = model.evaluate(q, row["delta_max_mm"])["lateral_n"]
        row["k_screw_n_per_mm"] = model.evaluate(q, 0.0)["k_screw_n_per_mm"]
        by_floor.append(row)
    spread = []
    for mu in S["mu_spread"]:
        r = model.evaluate(p, 0.0, mu)
        spread.append({"mu": mu, "preload_n": r["preload_n"],
                       "delta_max_mm": model.delta_limit(p, mu=mu),
                       "util_at_zero": r["util_tightening"]})
    return {"params": p, "deltas": deltas, "sweep": sweep, "by_floor": by_floor, "mu_spread": spread}


# ---------------------------------------------------------------------------
# finite element runs

MATERIALS_FIXED = {
    "SCREW": lambda: dict(E=S["e_steel"], nu=S["nu_steel"],
                          plastic=[(S["rp02_screw"], 0.0), (S["rm_screw"], 0.05)]),
    "BLOCK": lambda: dict(E=S["e_steel"], nu=S["nu_steel"]),
    "CARRIAGE": lambda: dict(E=S["e_carriage"], nu=S["nu_carriage"],
                             plastic=[(S["rp02_carriage"], 0.0), (S["rm_carriage"], 0.06)]),
}


def fea_geometry(run, preload):
    ins = S["insert_options"][run["insert"]]
    mats = {k: f() for k, f in MATERIALS_FIXED.items()}
    mats["INSERT"] = dict(E=ins["e"], nu=ins["nu"], plastic=[(ins["rp02"], 0.0), (ins["rm"], 0.05)])
    floor = run["floor"]
    return dict(
        e=run["e"], floor=floor, insert_h=S["insert_h"], d_s=S["d_s"], cs_d=S["cs_d"], dk=S["dk"],
        lift=run["e"] + F["lift"], z_cut=floor / 2, engage=S["engage"], half_w=F["half_w"],
        side_x=S["side_x"], shoulder_h=S["shoulder_h"], hole_d=S["hole_d"], insert_d=S["insert_d"],
        mesh_fine=run.get("mesh_fine", F["mesh_fine"]), mesh_screw=run.get("mesh_screw", F["mesh_screw"]),
        mesh_coarse=F["mesh_coarse"], contact_stiffness=F["contact_stiffness"],
        stick_slope=F["stick_slope"], mu={"HC": S["mu_k"], "TOP": S["mu_t"], "SH": S["mu_t"]},
        spring_k=1.0, seat_fz=F["seat_fz"], seat_fx=F["seat_fx"], shortening=F["shortening"], tol_force=F["tol_force"], tol_disp=F["tol_disp"], preload=preload, materials=mats)


def run_tag(run):
    tag = f"{run['insert']}_e{run['e']*1000:03.0f}um_floor{run['floor']:g}"
    if "mesh_fine" in run:
        tag += f"_fine{run['mesh_fine']:g}"
    return tag


def one_fea(run, preload, threads):
    """Mesh, solve and reduce one run. Returns the result dict."""
    g = fea_geometry(run, preload)
    tag = run_tag(run)
    work = WORK / "fea" / tag
    key = hashlib.sha256((json.dumps(g, sort_keys=True) + fea_source_hash()).encode()).hexdigest()
    res_file = work / "result.json"
    if (res_file.is_file() and not os.environ.get("FEA_FORCE")
            and json.loads(res_file.read_text()).get("key") == key):
        return json.loads(res_file.read_text())
    if STAGE == "post":
        raise RuntimeError(f"no current result for {tag}: run the stage 'all'")
    gmsh = fea.find_tool("gmsh", "GMSH")
    ccx = fea.find_tool("ccx", "CCX")
    t0 = time.time()
    names = fea.build_mesh(g, work, gmsh)
    mesh = fea.read_msh(work / "mesh.msh")
    ids = {k: i + 1 for i, k in enumerate(names)}
    info = fea.write_deck(g, mesh, work, ids)
    env = dict(os.environ, OMP_NUM_THREADS=str(threads))
    with open(work / "ccx.log", "w") as log:
        rc = subprocess.run([ccx, "-i", "joint"], cwd=work, stdout=log, stderr=subprocess.STDOUT,
                            env=env).returncode
    text = (work / "ccx.log").read_text(errors="replace")
    if rc != 0 or "Job finished" not in text:
        raise RuntimeError(f"CalculiX did not finish for {tag}, see {work / 'ccx.log'}")
    out = reduce_fea(g, mesh, ids, info, work)
    out.update({"key": key, "tag": tag, "run": run, "seconds": round(time.time() - t0, 1),
                "nodes": info["n_nodes"], "elements": info["n_elems"]})
    res_file.write_text(json.dumps(out, indent=1))
    return out


def fea_source_hash():
    h = hashlib.sha256()
    for f in ("fea.py", "post.py"):
        h.update((HERE / f).read_bytes())
    return h.hexdigest()


def reduce_fea(g, mesh, ids, info, work):
    nodes, elems = mesh
    frd = post.read_frd(work / "joint.frd")
    stress = frd["STRESS"]
    peeq = frd.get("PE", {})
    disp = frd["DISP"]
    # Contact block on the slave nodes: COPEN, CSLIP1, CSLIP2, CPRESS, CSHEAR1, CSHEAR2.
    cstr = frd.get("CONTACT", {})
    press = {n: v[3] for n, v in cstr.items() if len(v) >= 4}
    part_nodes = {}
    for name, pid in ids.items():
        part_nodes[name] = {n for phys, conn in elems if phys == pid for n in conn}
    surf = info["surf"]

    def peak(name, test=lambda x, y, z: True):
        best_vm, best_pe, where = 0.0, 0.0, None
        for n in part_nodes[name]:
            if n not in stress or not test(*nodes[n]):
                continue
            vm = post.von_mises(stress[n])
            if vm > best_vm:
                best_vm, where = vm, nodes[n]
            best_pe = max(best_pe, peeq.get(n, [0.0])[0])
        return {"vm_mpa": best_vm, "peeq": best_pe, "at": where}

    z_top = g["floor"] + g["insert_h"]
    r_s = g["d_s"] / 2
    res = {
        "screw_thread": peak("screw", lambda x, y, z: z < -0.5),
        "screw_exit": peak("screw", lambda x, y, z: -0.5 <= z <= 1.0),
        "screw_shank": peak("screw", lambda x, y, z: 1.0 < z < z_top - 4.0),
        "screw_head": peak("screw", lambda x, y, z: z >= z_top - 4.0),
        "insert": peak("insert"),
        "carriage": peak("carriage"),
        "carriage_shoulder": peak("carriage", lambda x, y, z: x > g["side_x"] - 0.8 and z < 0.8),
        "block": peak("block"),
    }
    # Section forces in the screw at the pre-tension cut, both halves.
    fz, fx = section_forces(nodes, elems, surf["PT"], stress)
    res["axial_force_n"] = 2 * fz
    res["screw_shear_n"] = 2 * fx
    f_sh, a_sh = post.integrate_pressure(nodes, elems, surf["CSH"], press)
    f_top, a_top = post.integrate_pressure(nodes, elems, surf["CBOT"], press)
    f_hc, a_hc = post.integrate_pressure(nodes, elems, surf["HEAD"], press)
    res["shoulder_force_n"] = 2 * f_sh
    res["top_contact_force_n"] = 2 * f_top
    res["head_contact_normal_n"] = 2 * f_hc
    res["max_pressure"] = {k: max([press.get(conn, 0.0) for conn in face_nodes(elems, surf[k])] or [0.0])
                           for k in ("HEAD", "CONE", "CSH", "CBOT")}
    hn = info["head_node"]
    res["head_ux_mm"] = disp[hn][0]
    # Contact share of the head: how much of the head cone ring touches.
    touching = [n for n in face_nodes(elems, surf["HEAD"]) if press.get(n, 0.0) > 1.0]
    angles = sorted({round(math.degrees(math.atan2(nodes[n][1], nodes[n][0]))) for n in touching})
    res["head_contact_angles_deg"] = [angles[0], angles[-1]] if angles else None
    res["surface"] = surface_export(g, mesh, ids, stress, peeq, disp)
    return res


def face_nodes(elems, faces):
    out = set()
    for eid, fnum in faces:
        conn = elems[eid - 1][1]
        out.update(conn[i] for i in fea.TET_FACES[fnum])
        out.update(conn[i] for i in {1: (4, 5, 6), 2: (7, 8, 4), 3: (8, 9, 5), 4: (9, 7, 6)}[fnum])
    return out


def section_forces(nodes, elems, faces, stress):
    """Integral of szz and sxz over the cut (half model)."""
    mids = {1: (4, 5, 6), 2: (7, 8, 4), 3: (8, 9, 5), 4: (9, 7, 6)}
    fz = fx = 0.0
    for eid, fnum in faces:
        conn = elems[eid - 1][1]
        c = [nodes[conn[i]] for i in fea.TET_FACES[fnum]]
        a = 0.5 * abs((c[1][0] - c[0][0]) * (c[2][1] - c[0][1]) - (c[2][0] - c[0][0]) * (c[1][1] - c[0][1]))
        ms = [stress[conn[i]] for i in mids[fnum]]
        fz += a / 3 * sum(m[2] for m in ms)
        fx += a / 3 * sum(m[5] for m in ms)
    return fz, fx


def surface_export(g, mesh, ids, stress, peeq, disp):
    """Outer faces of the model with von Mises and plastic strain, for the page."""
    nodes, elems = mesh
    count = {}
    owner = {}
    for eid, (phys, conn) in enumerate(elems, start=1):
        for fnum, corners in fea.TET_FACES.items():
            key = tuple(sorted(conn[i] for i in corners))
            count[key] = count.get(key, 0) + 1
            owner[key] = (phys, [conn[i] for i in corners])
    name_of = {v: k for k, v in ids.items()}
    tris = {k: [] for k in ids}
    for key, n in count.items():
        if n == 1:
            phys, tri = owner[key]
            tris[name_of[phys]].append(tri)
    used = sorted({n for t in tris.values() for tri in t for n in tri})
    index = {n: i for i, n in enumerate(used)}
    return {
        "xyz": [[round(c, 4) for c in nodes[n]] for n in used],
        "u": [[round(c, 6) for c in disp.get(n, [0, 0, 0])[:3]] for n in used],
        "vm": [round(post.von_mises(stress[n]), 1) if n in stress else 0.0 for n in used],
        "pe": [round(peeq.get(n, [0.0])[0], 6) for n in used],
        "tris": {k: [[index[i] for i in tri] for tri in v] for k, v in tris.items()},
    }


def all_fea(preload):
    # The finer mesh check takes longest: start it first.
    check = dict(F["mesh_check"])
    runs = [check] + list(F["runs"])
    workers = 2
    out = {}
    with cf.ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(one_fea, r, preload, 2): run_tag(r) for r in runs}
        for fut in cf.as_completed(futs):
            out[futs[fut]] = fut.result()
            print("done", futs[fut], flush=True)
    return out, run_tag(check)


# ---------------------------------------------------------------------------

def main():
    pin_values, pin_res = rail_pin.main()
    ecc_values, ecc_res = eccentric_screw.main()
    ana = analytical()
    p = ana["params"]
    preload = ana["sweep"][0]["preload_n"]
    fe, check_tag = all_fea(preload)

    def fe_for(insert, e, floor):
        return fe[run_tag({"insert": insert, "e": e, "floor": floor})]

    ref = fe_for("hardened", 0.025, 9.0)
    ref_coarse = ref
    fine = fe[check_tag]
    floor4 = fe_for("hardened", 0.025, 4.0)
    m9 = model.evaluate(p, 0.025)
    m4 = model.evaluate(model.with_geometry(p, 4.0), 0.025)
    values = {
        "preload_n": round(preload, 1),
        "delta_max_mm": round(model.delta_limit(p), 4),
        "delta_max_service_mm": round(model.delta_limit(p, "util_service"), 4),
        "lateral_at_delta_max_n": round(model.evaluate(p, model.delta_limit(p))["lateral_n"], 1),
        "insert_turn_ratio": round(m9["insert_turn_ratio"], 3),
        "preload_loss_settling_n": round(m9["preload_loss_n"], 1),
        "fea_axial_to_preload": round(ref["axial_force_n"] / preload, 4),
        "fea_screw_peeq_e025": round(max(ref[k]["peeq"] for k in
                                         ("screw_thread", "screw_exit", "screw_shank", "screw_head")), 6),
        "fea_screw_shear_e025_n": round(ref["screw_shear_n"], 1),
        "fea_shoulder_force_e025_n": round(ref["shoulder_force_n"], 1),
        "fea_shoulder_force_e0_n": round(fe_for("hardened", 0.0, 9.0)["shoulder_force_n"], 1),
        "model_lateral_e025_n": round(m9["lateral_n"], 1),
        # Fitted on floor 9, checked on floor 4 (a different bending length).
        "fea_to_model_lateral_ratio": round(floor4["screw_shear_n"] / m4["lateral_n"], 4),
        "mesh_check_shear_change": round(fine["screw_shear_n"] / ref_coarse["screw_shear_n"] - 1, 4),
        "mesh_check_exit_vm_change": round(fine["screw_exit"]["vm_mpa"] / ref_coarse["screw_exit"]["vm_mpa"] - 1, 4),
    }
    values = {**pin_values, **ecc_values, **values}
    web = {"analytical": ana, "fea": {k: v for k, v in fe.items()}, "values": values, "rail_pin": pin_res,
           "eccentric_screw": ecc_res,
           "settings": S, "fea_settings": F}
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "web.json").write_text(json.dumps(web, separators=(",", ":"), default=str))
    gm = fea.find_tool("gmsh", "GMSH")
    ver_g = subprocess.run([gm, "--version"], capture_output=True, text=True)
    ver = (ver_g.stdout + ver_g.stderr).strip().splitlines()[-1]
    (RESULTS / "outputs.json").write_text(json.dumps({
        "values": values,
        "tool": {"version": f"Gmsh {ver}, CalculiX (ccx), Python {sys.version.split()[0]}"},
    }, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(values, indent=1))


if __name__ == "__main__":
    main()
