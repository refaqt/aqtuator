# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Map of the carriage faces under and over the seal strip, read from the CAD.

The strip model draws the carriage faces as formulas: carriage-top flat to roller 1, then the
slope, then a step up to the ceiling; carriage-bottom the slope, then its top face. The real
parts also have pockets and holes in these faces (cable slots, the cooling pocket, axle and
screw holes), and carriage-bottom reaches out under the strip edge. This script marks, on a
0.5 mm grid, where each face is really there. The strip only touches a face where it is.

How: for each grid point it asks FreeCAD whether there is material 0.25 mm inside the face
that the formula gives (under it for carriage-bottom, over it for carriage-top). The cooling
block counts as part of carriage-bottom: its top lies at z 51.4, 0.1 mm under the top face.
The pockets of the rollers are left marked as face: the model cuts them where the rollers are,
because they move with the design inputs. That includes the middle roller pocket of carriage-top
(in the CAD since 2026-12-14): the model cuts it only when the input r1_middle is on.

Run with FreeCAD 1.0 or newer, from the repository root (about 10 minutes):

    freecadcmd modules/compact-stage/simulation/cases/strip-seal-design/cad_faces.py

It reads the assembly STEP (carriage-bottom, cooling block) and carriage-top.FCStd (the STEP
leaves carriage-top out), placed as in the assembly fingerprint. It writes cad_faces.json
next to this file. Run it again after a change to carriage-top or carriage-bottom.
"""
import json
import math
import os
import tomllib

import FreeCAD as App
import Part

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else \
    os.path.join(os.getcwd(), "modules/compact-stage/simulation/cases/strip-seal-design")
ROOT = os.path.normpath(os.path.join(HERE, "../../../../.."))
CAD = os.path.join(ROOT, "modules/compact-stage/cad")
STEP = os.path.join(CAD, "assemblies/compact-stage/compact-stage.step")
FINGER = os.path.join(CAD, "assemblies/compact-stage/compact-stage.fingerprint.json")
TOP_FCSTD = os.path.join(CAD, "parts/carriage-top/carriage-top.FCStd")

DX = 0.5                 # mm, grid step along the travel and across
X_RANGE = (0.0, 105.0)   # from the carriage end face to the carriage middle
Y_RANGE = (105.0, 199.5) # from the middle of the stage to past the strip edge (197.8)
INSET = 0.25             # mm, how far inside the face the material is looked for


def _bbox(o):
    b = o.BoundBox
    return [b.XMin, b.YMin, b.ZMin, b.XMax, b.YMax, b.ZMax]


def _close(a, b, tol=0.05):
    return all(abs(p - q) <= tol for p, q in zip(a, b))


def load_parts():
    """Carriage-bottom, the cooling block and carriage-top in assembly coordinates."""
    fp = json.load(open(FINGER))["objects"]
    step = Part.read(STEP)
    # carriage-bottom is the largest solid that reaches z 51.5 inside the carriage
    cb = max((s for s in step.Solids if abs(s.BoundBox.ZMax - 51.5) < 0.05), key=lambda s: s.Volume)
    cool = [s for s in step.Solids if _close(_bbox(s), fp["cooling_block"]["bbox"])]
    if len(cool) != 1:
        raise RuntimeError("cooling block not found in the STEP by its fingerprint box")
    doc = App.openDocument(TOP_FCSTD)
    ct = [o for o in doc.Objects if o.TypeId == "PartDesign::Body"][0].Shape.copy()
    want = fp["carriage_top"]["bbox"]
    b = ct.BoundBox
    ct.translate(App.Vector(want[0] - b.XMin, want[1] - b.YMin, want[2] - b.ZMin))
    if not _close(_bbox(ct), want):
        raise RuntimeError(f"carriage-top does not fit its assembly box: {_bbox(ct)} against {want}")
    return cb, cool[0], ct


def surfaces(g):
    """The faces as the strip model draws them, with rollers 2/3 where the CAD has them."""
    tan = math.tan(math.radians(g["slope_deg"]))

    def top(x):
        if x <= g["roller1_x"]:
            return g["top_under_z"]
        if x < g["top_slope_end_x"]:
            return min(g["ceiling_z"], g["top_under_z"] + tan * (x - g["roller1_x"]))
        return g["ceiling_z"]

    def bottom(x):
        return min(g["bottom_flat_z"], g["bottom_slope_z0"] + tan * (x - g["bottom_slope_x0"]))
    return top, bottom


def main():
    case = tomllib.load(open(os.path.join(HERE, "case.toml"), "rb"))
    g = case["settings"]["geometry"]
    x_end = g["x_end_face"]
    cb, cool, ct = load_parts()
    top, bottom = surfaces(g)
    nx = int(round((X_RANGE[1] - X_RANGE[0]) / DX)) + 1
    ny = int(round((Y_RANGE[1] - Y_RANGE[0]) / DX)) + 1
    xs = [X_RANGE[0] + i * DX for i in range(nx)]
    ys = [Y_RANGE[0] + j * DX for j in range(ny)]

    # the middle roller pocket as the model draws it (design.strip_cfg): sleeve length plus the margin
    sleeve = g["roller_y"][1] - g["roller_y"][0]
    mid_y = [g["y_mid"] - sleeve / 2 - g["roller_mid_pocket_margin"], g["y_mid"] + sleeve / 2 + g["roller_mid_pocket_margin"]]

    def in_rect(x, y, rx, ry):
        return rx[0] <= x <= rx[1] and ry[0] <= y <= ry[1]
    rows_b, rows_t = [], []
    for y in ys:
        rb, rt = [], []
        for x in xs:
            X = x_end + x
            # carriage-bottom
            if x < g["carriage_bottom_x0"]:
                rb.append("0")
            elif in_rect(x, y, g["bottom_pocket_x"], g["bottom_pocket_y"]):
                rb.append("1")
            else:
                p = App.Vector(X, y, bottom(x) - INSET)
                rb.append("1" if cb.isInside(p, 1e-6, True) or cool.isInside(p, 1e-6, True) else "0")
            # carriage-top
            if x < g["wiper_pocket_x"]:
                rt.append("0")
            elif in_rect(x, y, g["roller_pocket_x"], g["roller_pocket_y"]) or in_rect(x, y, g["roller_pocket_x"], mid_y):
                rt.append("1")
            else:
                rt.append("1" if ct.isInside(App.Vector(X, y, top(x) + INSET), 1e-6, True) else "0")
        rows_b.append("".join(rb))
        rows_t.append("".join(rt))
    out = {"note": "1: the carriage face is there; 0: a pocket, a hole or no part. Rows: y (assembly) from y0 "
                   "in steps of dy; columns: x from the carriage end face from x0 in steps of dx. Made by cad_faces.py.",
           "source": {"step": os.path.relpath(STEP, ROOT), "carriage_top": os.path.relpath(TOP_FCSTD, ROOT),
                      "placement": os.path.relpath(FINGER, ROOT)},
           "x0": X_RANGE[0], "dx": DX, "nx": nx, "y0": Y_RANGE[0], "dy": DX, "ny": ny, "inset": INSET,
           "bottom": rows_b, "top": rows_t}
    with open(os.path.join(HERE, "cad_faces.json"), "w") as f:
        json.dump(out, f, indent=0)
    print("cad_faces.json written:", nx, "x", ny, "points;",
          sum(r.count("0") for r in rows_b), "open at carriage-bottom,", sum(r.count("0") for r in rows_t), "at carriage-top")


main()
