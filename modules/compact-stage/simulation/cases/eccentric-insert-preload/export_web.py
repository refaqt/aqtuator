# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Write the data files of the results page from results/<case>/web.json.

    python3 modules/compact-stage/simulation/cases/eccentric-insert-preload/export_web.py

Writes, in simulation/cases/eccentric-insert-preload-results/:
- preload_data.js: inputs, the analytical sweep, the finite element numbers,
  and reference values of the analytical model for check_data.mjs;
- fem_fields.js: outer faces of three finite element runs, with von Mises
  stress and plastic strain at the nodes, for the 3D view.
"""
import base64
import json
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
RESULTS = HERE.parent.parent / "results" / HERE.name
PAGE = ROOT / "simulation" / "cases" / "eccentric-insert-preload-results"
sys.path.insert(0, str(HERE))
import model  # noqa: E402

FIELD_RUNS = ["hardened_e025um_floor9", "hardened_e050um_floor9", "none_e025um_floor9"]


def b64_f32(values):
    return base64.b64encode(struct.pack(f"<{len(values)}f", *values)).decode()


def b64_u32(values):
    return base64.b64encode(struct.pack(f"<{len(values)}I", *values)).decode()


def main():
    web = json.loads((RESULTS / "web.json").read_text())
    fe = web["fea"]
    p = web["analytical"]["params"]
    # Reference points for the JavaScript port of the model.
    probes = []
    for fl in (2.0, 4.0, 9.0):
        q = model.with_geometry(p, fl)
        for d in (0.0, 0.01, 0.025, 0.05):
            probes.append({"floor": fl, "delta": d, "out": model.evaluate(q, d)})
    runs = []
    for tag, r in sorted(fe.items()):
        runs.append({k: v for k, v in r.items() if k not in ("surface", "key")})
    data = {
        "settings": web["settings"],
        "fea_settings": web["fea_settings"],
        "params": p,
        "analytical": {k: v for k, v in web["analytical"].items() if k != "params"},
        "fea_runs": runs,
        "values": web["values"],
        "probes": probes,
    }
    PAGE.mkdir(parents=True, exist_ok=True)
    head = "// Made by modules/compact-stage/simulation/cases/eccentric-insert-preload/export_web.py. Do not edit.\n"
    (PAGE / "preload_data.js").write_text(
        head + "window.PRELOAD_DATA = " + json.dumps(data, separators=(",", ":")) + ";\n")
    fields = {}
    for tag in FIELD_RUNS:
        s = fe[tag]["surface"]
        xyz = [c for row in s["xyz"] for c in row]
        u = [c for row in s["u"] for c in row]
        fields[tag] = {
            "n": len(s["xyz"]),
            "xyz": b64_f32(xyz), "u": b64_f32(u), "vm": b64_f32(s["vm"]), "pe": b64_f32(s["pe"]),
            "tris": {k: b64_u32([i for t in v for i in t]) for k, v in s["tris"].items()},
            "run": fe[tag]["run"],
        }
    (PAGE / "fem_fields.js").write_text(
        head + "window.FEM_FIELDS = " + json.dumps(fields, separators=(",", ":")) + ";\n")
    print("wrote", PAGE / "preload_data.js", PAGE / "fem_fields.js")


main()
