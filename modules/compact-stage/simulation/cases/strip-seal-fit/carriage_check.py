# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""CAD check of carriage-bottom for a roller 2/3 position and a new slope (read-only).

roller_position.mjs finds the optimum without CAD limits. This script then checks it on the real
part, as the study plan says:

1. The roller cuts (pocket, lip, axle slot, axle screws) moved by (dx, dz) at all four roller
   places keep at least WALL mm to every other cut, above all the guide block screw counterbores.
2. The new slope keeps material under it. The forcer cuts go 3 mm down with the forcer (magnet
   tracks in a 3 mm pocket). The check samples vertical lines under the slope over the strip width
   and reports the thinnest material, next to today's part at the same point.
3. The M4 heads in the counterbores (ISO 4762: head height k = 4 mm) stay COVER mm under the slope.

It never saves the model. The .FCStd is a Git LFS file: fetch it first, for example
    git lfs pull --include modules/compact-stage/cad/parts/carriage-bottom/carriage-bottom.FCStd
Run with FreeCAD 1.0 or newer, from the repository root (a few minutes per candidate):
    CARRIAGE_FCSTD=<path to carriage-bottom.FCStd> \\
    CANDIDATES=modules/compact-stage/simulation/results/strip-seal-fit/roller_position_robust_t30.json \\
    freecadcmd modules/compact-stage/simulation/cases/strip-seal-fit/carriage_check.py
CANDIDATES takes several files, separated by commas. Writes carriage_check_<tag>.json next to each.
With LIMITS=<file.json> instead, it writes the lowest allowed slope height z_min(d) for
roller_position.mjs (--limits <file.json>).
"""
import json
import math
import os

import FreeCAD as App
import Part
from FreeCAD import Vector as V

WALL = 1.0          # mm, least material between a moved roller cut and another cut, and under the slope
COVER = 0.5         # mm, the slope stays this far above the M4 heads in the counterbores
HEAD_K = 4.0        # mm, head height of ISO 4762 M4
DROP = 3.0          # mm, the forcer goes down with the magnet tracks
OFFSET = 24.0       # assembly z = carriage-bottom z + 24 (top face 27.5 local = 51.5)
D_END = 36.833 - 34  # strip d of the carriage end (local y 0); roller 2 axis at local y 34
TOP_L, LOW_L = 27.5, 15.5   # top face and today's low end of the slope, local z
STRIP_X = (104 - 185.6 / 2, 104 + 185.6 / 2)   # strip width across the carriage (local x)
SIDE = (20.0, 188.0)   # local x: outside this the slope is over the outer flanges (underside at z 16.5)

ROLLER = ["Pocket004", "Pocket021", "Pocket005", "Hole001"]
FORCER = ["Pocket006", "Pocket007", "Pocket008", "Pocket011", "Pocket022", "Pocket023", "Pocket026",
          "Pocket028"]
COUNTERBORE = ["Pocket010", "Hole"]
ADDITIVE = ("Pad", "Pad001")
MAY_OPEN = ["PreloadDent"]  # recess for the base end wall bulge: today's slope already opens into it
OPEN = ["Pocket001"]   # today's slope: the roller pockets open onto it, and the new slope replaces it


def load(path):
    doc = App.openDocument(path)
    body = doc.getObject("Body")
    tools = {}
    for o in body.Group:
        if hasattr(o, "AddSubShape") and not o.AddSubShape.isNull() and o.Name not in ADDITIVE:
            tools[o.Name] = o.AddSubShape.copy()
    return doc, body.Shape.copy(), tools


def ends(shape, dx, dz):
    """Move the roller cuts: end A (local y < 90) inward is +y, end B is -y."""
    a = shape.common(Part.makeBox(400, 90, 200, V(-100, -50, -100)))
    b = shape.common(Part.makeBox(400, 90, 200, V(-100, 90, -100)))
    a.translate(V(0, dx, dz))
    b.translate(V(0, -dx, dz))
    return a.fuse(b)


def slope_prism(e, s):
    """Air above the new slope at both ends: plane through the edge (strip d = e, z 51.5) with tan s,
    flat at today's low end (local z 15.5) outward of where it reaches it."""
    ye = e - D_END
    yf = ye - (TOP_L - LOW_L) / s
    out = []
    for mirror in (False, True):
        pts = [(-5, LOW_L), (yf, LOW_L), (ye, TOP_L), (ye, 40), (-5, 40)]
        if mirror:
            pts = [(180 - y, z) for y, z in pts]
        poly = Part.makePolygon([V(-5, y, z) for y, z in pts] + [V(-5, pts[0][0], pts[0][1])])
        out.append(Part.Face(poly).extrude(V(220, 0, 0)))
    return out[0].fuse(out[1])


def surface_z(y, e, s):
    """Local z of the new slope surface at local y (end A frame), None on the top face."""
    ye = e - D_END
    if y >= ye:
        return None
    return max(LOW_L, TOP_L - s * (ye - y))


def sections(solid, ys):
    """Cross-sections of the part at constant local y (one slice per y; lines on it are fast)."""
    out = {}
    for y in ys:
        out[y] = None
        for nudge in (0.0, 0.013, -0.017):    # a slice exactly on a face can leave an open wire
            try:
                wires = solid.slice(V(0, 1, 0), y + nudge)
                out[y] = Part.makeFace(wires, "Part::FaceMakerBullseye") if wires else None
                break
            except Exception:
                continue
    return out


def thickness(face, x, y, z):
    """Material under (x, y, z) along a vertical line in the section: length of the piece that
    starts at z. None where the point is in air (a counterbore, the roller pocket)."""
    if face is None:
        return None
    line = Part.LineSegment(V(x, y, z + 0.05), V(x, y, -5)).toShape()
    for ed in line.common(face).Edges:
        zs = [v.Point.z for v in ed.Vertexes]
        if max(zs) >= z - 0.05:
            return min(max(zs), z) - min(zs)
    return None


YS = [float(y) for y in range(0, 39)]          # local y under the slopes of end A; end B mirrored
TODAY = {}


def check(base, tools, cand):
    dx, dz, e, s = cand["dx"], cand["dz"], cand["e"], cand["s"]
    box = Part.makeBox(208, 180, TOP_L)
    others = [t for n, t in tools.items() if n not in ROLLER + FORCER]
    fill = None
    for n in ROLLER + FORCER:
        piece = tools[n].common(box)
        fill = piece if fill is None else fill.fuse(piece)
    for t in others:
        fill = fill.cut(t)
    part = base.fuse(fill)
    for n in FORCER:
        moved = tools[n].copy()
        moved.translate(V(0, 0, -DROP))
        part = part.cut(moved)
    # The roller cuts are open from the top face down: moved down, they must still reach the top
    rollers = {n: ends(tools[n], dx, dz).fuse(ends(tools[n], dx, 0.0)) if dz < 0 else ends(tools[n], dx, dz)
               for n in ROLLER}
    for t in rollers.values():
        part = part.cut(t)
    part = part.cut(slope_prism(e, s)).removeSplitter()

    # 1. Roller cuts to every other cut
    walls = []
    for rn, rt in rollers.items():
        for n, t in tools.items():
            if n in ROLLER or n in OPEN:
                continue
            if n in FORCER:
                t = t.copy()
                t.translate(V(0, 0, -DROP))
            dist = rt.distToShape(t)[0]
            walls.append({"roller_cut": rn, "other": n, "wall": round(dist, 3)})
    walls.sort(key=lambda w: w["wall"])
    cb = [w for w in walls if w["other"] in COUNTERBORE]

    # 2. Material under the slope over the strip width, new part against today's part
    ye = e - D_END
    if not TODAY:
        TODAY.update(sections(base, YS + [180 - y for y in YS]))
    ys = [y for y in YS if y < ye]
    new_sec = sections(part, ys + [180 - y for y in ys])
    rows = []
    for y in ys:
        zn = surface_z(y, e, s)
        zt = min(TOP_L, LOW_L + 12 * y / 34)  # today's slope
        for k in range(0, 47):
            x = STRIP_X[0] + 1 + k * 4
            for yy in (y, 180 - y):
                tn = thickness(new_sec[yy], x, yy, zn)
                if tn is None:
                    continue
                tt = thickness(TODAY[yy], x, yy, zt)
                normal = tn * math.cos(math.atan(s)) if zn > LOW_L + 1e-6 else tn
                rows.append({"x": round(x, 1), "y": round(yy, 1), "z_surface": round(zn + OFFSET, 3),
                             "new": round(normal, 3), "today": None if tt is None else round(tt, 3)})
    worse = [r for r in rows if r["new"] < WALL and (r["today"] is None or r["new"] < r["today"] - 0.01)]
    worse.sort(key=lambda r: r["new"])

    # 3. Counterbore heads under the slope
    heads = []
    for sol in tools["Pocket010"].Solids:
        bb = sol.BoundBox
        xc, yc = (bb.XMin + bb.XMax) / 2, (bb.YMin + bb.YMax) / 2
        ya = yc if yc < 90 else 180 - yc
        zs = surface_z(ya, e, s)
        top = bb.ZMin + HEAD_K
        heads.append({"x": round(xc, 1), "y": round(yc, 1), "seat_z": round(bb.ZMin + OFFSET, 2),
                      "head_top_z": round(top + OFFSET, 2),
                      "slope_z": None if zs is None else round(zs + OFFSET, 2),
                      "cover": None if zs is None else round(zs - top, 2)})

    ok_cb = all(w["wall"] >= WALL for w in cb)
    thin = [w for w in walls if w["wall"] < WALL]
    ok_heads = all(h["cover"] is None or h["cover"] >= COVER for h in heads)
    return {
        "candidate": cand, "wall_rule": WALL, "cover_rule": COVER,
        "part_valid": part.isValid(), "part_volume": round(part.Volume),
        "roller_to_counterbore": cb[:4], "roller_nearest_cuts": walls[:8], "roller_ok": ok_cb,
        "roller_walls_below_rule": thin,
        "slope_points": len(rows), "slope_thinnest": sorted(rows, key=lambda r: r["new"])[:8],
        "slope_worse_than_today_and_below_wall": worse[:20], "slope_ok": not worse,
        "heads": heads, "heads_ok": ok_heads,
    }


def limits(base, tools, out):
    """Lowest height the slope may take at each d: the part with the forcer cuts 3 mm lower, the
    rollers where they are. On every vertical line under today's slope (strip width, both ends),
    the new surface must keep min(WALL, today's material) above the air below it. Over the M4
    heads in the counterbores it keeps COVER. Writes the table as (d, z_min) in assembly z."""
    box = Part.makeBox(208, 180, TOP_L)
    fill = None
    for n in FORCER:
        piece = tools[n].common(box)
        fill = piece if fill is None else fill.fuse(piece)
    for n, t in tools.items():
        if n not in FORCER:
            fill = fill.cut(t)
    part = base.fuse(fill)
    for n in FORCER:
        moved = tools[n].copy()
        moved.translate(V(0, 0, -DROP))
        part = part.cut(moved)
    ys = [y * 0.5 for y in range(0, 77)]          # local y 0 to 38 at end A; end B mirrored
    secs = sections(part, ys + [180 - y for y in ys])
    rows = []
    for y in ys:
        zt = min(TOP_L, LOW_L + 12 * y / 34)
        worst = (LOW_L, None)
        side = (None, None)        # highest air top under the slope in the outer flanges (outside the rails)
        for yy in (y, 180 - y):
            for k in range(0, 93):
                x = STRIP_X[0] + 1 + k * 2
                face = secs[yy]
                if face is None:
                    continue
                line = Part.LineSegment(V(x, yy, zt + 0.05), V(x, yy, -5)).toShape()
                for ed in line.common(face).Edges:
                    zs = [v.Point.z for v in ed.Vertexes]
                    if max(zs) >= zt - 0.05:
                        bottom = min(zs)
                        if any(tools[n].isInside(V(x, yy, bottom - 0.05), 1e-4, True) for n in MAY_OPEN):
                            break     # the air below is a recess that may open (today it already does)
                        if x < SIDE[0] or x > SIDE[1]:
                            if side[0] is None or bottom > side[0]:
                                side = (bottom, {"x": round(x, 1), "y": yy, "today_wall": round(zt - bottom, 3)})
                            break
                        need = bottom + min(WALL, zt - bottom)
                        if need > worst[0]:
                            worst = (need, {"x": round(x, 1), "y": yy, "air_top": round(bottom + OFFSET, 3)})
                        break
        rows.append({"d": round(D_END + y, 3), "z_min": round(worst[0] + OFFSET, 3), "at": worst[1],
                     "side_air_top": None if side[0] is None else round(side[0] + OFFSET, 3), "side_at": side[1]})
    heads = []
    for sol in tools["Pocket010"].Solids:
        bb = sol.BoundBox
        yc = (bb.YMin + bb.YMax) / 2
        ya = yc if yc < 90 else 180 - yc
        heads.append({"d0": round(D_END + ya - 3.5, 3), "d1": round(D_END + ya + 3.5, 3),
                      "z_min": round(bb.ZMin + HEAD_K + COVER + OFFSET, 3)})
    for r in rows:
        for h in heads:
            if h["d0"] <= r["d"] <= h["d1"] and h["z_min"] > r["z_min"]:
                r["z_min"], r["at"] = h["z_min"], {"head": "M4 ISO 4762 in Pocket010"}
    res = {"wall": WALL, "cover": COVER, "head_k": HEAD_K, "forcer_drop": DROP,
           "note": "z_min: the slope surface must stay at or above this height (assembly z) at d, "
                   "between the rails. side_air_top: underside of the side wings under the slope; the wall "
                   "there is an input of roller_position.mjs (--side-wall).",
           "table": rows, "heads": heads}
    json.dump(res, open(out, "w"), indent=1)
    for r in rows[::4]:
        print(f"   d {r['d']:6.2f}  z_min {r['z_min']:6.2f}  {r['at']}  side air top {r['side_air_top']}")


def candidates(path):
    r = json.load(open(path))
    o = r["optimum"]
    sl = r.get("slope") or r.get("slopeAtEmax")
    return {"tag": r["tag"], "dx": o["dx"], "dz": o["dz"], "T": o["T"], "e": sl["e"], "s": sl["s"],
            "angle": sl["angle"]}


def main():
    path = os.environ["CARRIAGE_FCSTD"]
    files = [f for f in os.environ.get("CANDIDATES", "").split(",") if f]
    doc, base, tools = load(path)
    if os.environ.get("LIMITS"):
        limits(base, tools, os.environ["LIMITS"])
        App.closeDocument(doc.Name)
        return
    todo = [{"tag": "today", "dx": 0.0, "dz": 0.0, "T": 270, "e": 36.833, "s": math.tan(math.radians(19.44)),
             "angle": 19.44, "file": None}]
    todo += [dict(candidates(f), file=f) for f in files]
    for cand in todo:
        res = check(base, tools, cand)
        print(f"== {cand['tag']}: dx {cand['dx']} dz {cand['dz']} edge d {cand['e']:.3f} slope {cand['angle']:.2f} deg")
        print(f"   part valid {res['part_valid']}")
        for w in res["roller_to_counterbore"][:2]:
            print(f"   roller cut {w['roller_cut']} to {w['other']}: {w['wall']:.2f} mm")
        print("   nearest other cuts:", ", ".join(f"{w['roller_cut']}-{w['other']} {w['wall']:.2f}" for w in res["roller_nearest_cuts"][:5]))
        th = res["slope_thinnest"][:3]
        print("   thinnest under the slope:", ", ".join(f"{r['new']:.2f} mm at x {r['x']} y {r['y']} (today {r['today']})" for r in th))
        print(f"   points worse than today and under {WALL} mm: {len(res['slope_worse_than_today_and_below_wall'])}")
        print("   head cover:", ", ".join(f"{h['cover']}" for h in res["heads"]))
        for w in res["roller_walls_below_rule"]:
            print(f"   WALL BELOW {WALL} mm: {w['roller_cut']} to {w['other']}: {w['wall']:.2f} mm")
        print(f"   roller ok {res['roller_ok']}, slope ok {res['slope_ok']}, heads ok {res['heads_ok']}")
        if cand["file"]:
            out = cand["file"].replace("roller_position_", "carriage_check_")
            json.dump(res, open(out, "w"), indent=1)
    App.closeDocument(doc.Name)


main()
