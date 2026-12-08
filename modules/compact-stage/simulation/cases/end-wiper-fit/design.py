"""Brass scraper and felt wiper at the start end of carriage-top (sketches of Niels Bosmans,
2026-12-08). Assembly coordinates, mm: x along the travel, y across, z up. Sizes along x are given
from the carriage end face (xr = x - X0), because everything here moves with the carriage.

Parts (reading confirmed by Niels Bosmans on 2026-12-08):
- a flat brass scraper, 2 mm thick and 188 mm long. It sits 0.5 mm deep in a step milled into the
  end face, so 1.5 mm stands outside. Its top bears on the top face of the step. M3 button-head
  screws in round holes hold it (no height adjustment);
- a pocket milled up into the underside behind the brass, 5 mm above the strip top;
- in that pocket a 3D-printed spacer, 5.6 mm wide in x. The brass clamps it by 0.1 mm;
- under the spacer a felt strip, MISUMI FELHA4 (polyamide felt, 4 mm, with adhesive), cut to size.
  Spacer + adhesive + felt = 5.5 mm free, so the felt reaches 0.5 mm below the strip top;
- the roller pockets are opened up into the spacer pocket over its height, so no thin wall stays.

The other end of carriage-top carries the same parts, turned 180 degrees."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
# The sketches were drawn on the CAD of this commit, before the scraper, pocket, holes and chamfer
# were modelled. Read that CAD, so the checks do not count the new features twice.
os.environ.setdefault('FCSTD_CAD_REF', 'a6aefef')
sys.path.insert(0, os.path.join(HERE, '..', 'scraper-fit'))
from fcstd_shapes import *  # noqa: E402,F401,F403  (unzips the CAD files, placed(), section(), bbox())
from scraper import box, cyl, cut, fuse, common, vol, dist  # noqa: E402,F401
from OCP.gp import gp_Ax2, gp_Vec  # noqa: E402
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakePrism  # noqa: E402
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeFace  # noqa: E402
from shapely.geometry import Polygon, box as sbox  # noqa: E402
from shapely.ops import unary_union  # noqa: E402
from shapely import affinity  # noqa: E402

# ---------------------------------------------------------------- the CAD as it is
TOP = placed('carriage-top', 'carriage_top')
BOT = placed('carriage-bottom', 'carriage_bottom001')
BASE = placed('base', 'base')
for _p in ('sealing-strip', 'sealing-strip-clamp'):
    extract(f'cad/parts/{_p}/{_p}.FCStd', _p)
STRIP = shape('sealing-strip', 'StripShape')          # preloaded strip, already in assembly coordinates
CLAMP = placed('sealing-strip-clamp', 'clamp_start')  # printed strip clamp at the start end of the base
X0 = bbox(TOP)[0]                                     # carriage end face, start end

Z_STRIP = 40.0            # strip top: level with the base top (strip pocket 0.15 mm deep)
Z_UNDER = 40.5            # underside of carriage-top
Z_TOPFACE = 60.0          # top face of carriage-top
STRIP_Y = (12.2, 197.8)   # strip under the carriage (185.6 mm wide)

# Top rollers in the assembly (roller_top_*): Ø10 x 20 mm, axis at xr 12.17, z 45.
ROLLER_XR = 125.839 - 113.672
ROLLER_Z, ROLLER_R, ROLLER_L = 45.0, 5.0, 20.0
ROLLER_Y = [34.5, 175.5]
# Cross-table M5 holes from the top, outer row (CAD): xr 5, tap drill Ø4.2.
M5_XR, M5_Y, M5_DRILL = 5.0, [25.0, 105.0, 185.0], 4.2

# Carriage end face, measured from the base end (x = 0): from the log of the damper pockets
CARRIAGE_END_X = {'end of usable travel': 5.0, 'first damper touch': 4.0, 'dampers fully pressed': -3.0}

# ---------------------------------------------------------------- sizes
CUTTER_R = 4.0            # end mill radius: every inside vertical corner of a pocket (at least R4)
PLAY = 0.2                # room around the brass, spacer and felt in y

# brass scraper
BR_T, BR_STEP = 2.0, 0.5            # thickness; depth of the step in the end face
BR_X = (BR_STEP - BR_T, BR_STEP)    # xr -1.5 .. 0.5
BR_Y = (11.0, 199.0)                # 188 mm long
GAP = 0.2                           # brass underside above the strip: set with a feeler gauge
Z_BR_UNDER = Z_STRIP + GAP          # 40.2
Z_STEP_TOP = 51.0                   # top face of the step in carriage-top
BR_TOP_PLAY = 0.5                   # room above the brass, to adjust it to the strip
Z_BR_TOP = Z_STEP_TOP - BR_TOP_PLAY  # 50.5
BR_R = 4.0                          # the two top corners of the brass (bottom corners stay sharp: they scrape)

# screws: ISO 7380-1 M3 x 8 button head (dk 5.7, k 1.65 from the ISO table: check with the supplier)
SCREW_N, SCREW_Y0 = 4, 14.5           # evenly spaced, symmetric about y 105: clear of the roller pockets
SCREW_Y = [round(SCREW_Y0 + i * (210 - 2 * SCREW_Y0) / (SCREW_N - 1), 2) for i in range(SCREW_N)]
# 14.5, 74.83, 135.17, 195.5. A middle screw at y 105 would run into the M5 cross-table hole.
SCREW_Z = 47.5                      # 2.5 mm above the pocket ceiling: 1.25 mm of aluminium under the tapped hole
SCREW_L, HEAD_D, HEAD_K = 8.0, 5.7, 1.65
HOLE_D = 3.8                        # round hole in the brass: about ±0.4 mm to adjust the height
TAP_D, TAP_DEPTH, DRILL_DEPTH = 2.5, 7.5, 8.5   # M3 tapped hole from the step face (xr 0.5)

# spacer pocket
Z_CEIL = Z_STRIP + 5.0              # 45.0: 5 mm above the strip top (4.5 mm into carriage-top)
POCKET_XR = 6.0                     # back wall of the pocket
POCKET_Y = (BR_Y[0] - PLAY, BR_Y[1] + PLAY)

# felt: MISUMI FELHA4 (polyamide felt 4 mm, adhesive 0.06-0.10 mm: from the MISUMI page, 2026-12-08)
FELT_T, GLUE_T = 4.0, 0.08
PRESS_IN = 0.5                      # felt free bottom below the strip top
SPACER_W = 5.6                      # in x: clamped by 0.1 mm between the brass and the pocket wall
SPACER_T = round(Z_CEIL - (Z_STRIP - PRESS_IN) - FELT_T - GLUE_T, 2)   # 1.42
SPACER_TEST = [1.2, 1.4, 1.6]       # print these and try them
FELT_X = (BR_X[1] + 0.1, POCKET_XR - 0.1)   # cut 5.3 mm wide: room to bulge when pressed
FELT_Y = BR_Y
SPACER_R = 4.2                      # rounded back corners of the spacer, to clear the R4 pocket corners
FELT_R = 4.3                        # the felt is cut along the spacer: same rounded back corners
# Opening between each roller pocket and the spacer pocket: one straight cut. The roller pocket
# front is a straight wall at xr 6.67 with R3.5 corners; its side walls are at y 21.5 / 47.5
# (and 162.5 / 188.5) from xr 10.17 on. So the cut ends flush with those side walls.
OPENING_X = (POCKET_XR - 0.01, 10.17)
OPENING_Y = [(21.5, 47.5), (162.5, 188.5)]
# Chamfer on the printed strip clamp edge that faces the middle: 45 degrees over the full 0.4 mm
# height of the edge (Niels Bosmans 2026-12-08). The clamp CAD has it; the figure only marks it.
CLAMP_CHAMFER_L = 0.4               # along x


def spacer_z():
    return (Z_CEIL - SPACER_T, Z_CEIL)


def felt_z():
    """Free felt: bottom PRESS_IN below the strip top. Pressed, the bottom is at Z_STRIP."""
    z1 = Z_CEIL - SPACER_T - GLUE_T
    return (z1 - FELT_T, z1)


# ---------------------------------------------------------------- helpers
def X(xr):
    return X0 + xr


def prism(poly, z0, z1):
    """Shapely plan (xr, y) -> solid between z0 and z1."""
    out = None
    for p in getattr(poly, 'geoms', [poly]):
        if p.is_empty or p.area < 1e-6:
            continue
        w = BRepBuilderAPI_MakePolygon()
        for x, y in list(p.exterior.coords)[:-1]:
            w.Add(gp_Pnt(X(x), y, z0))
        w.Close()
        f = BRepBuilderAPI_MakeFace(w.Wire()).Face()
        s = BRepPrimAPI_MakePrism(f, gp_Vec(0, 0, z1 - z0)).Shape()
        out = s if out is None else fuse(out, s)
    return out


def prism_yz(pts, x0, x1):
    """Section (y, z) -> solid between xr x0 and x1."""
    w = BRepBuilderAPI_MakePolygon()
    for y, z in pts:
        w.Add(gp_Pnt(X(x0), y, z))
    w.Close()
    f = BRepBuilderAPI_MakeFace(w.Wire()).Face()
    return BRepPrimAPI_MakePrism(f, gp_Vec(x1 - x0, 0, 0)).Shape()


def cyl_x(xr0, y, z, r, length):
    return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(X(xr0), y, z), gp_Dir(1, 0, 0)), r, length).Shape()


def cyl_y(x, y0, z, r, length):
    return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x, y0, z), gp_Dir(0, 1, 0)), r, length).Shape()


def plan_voids(z, xr_max=14.0):
    """Empty space of carriage-top in plan at height z, near the end face (xr 0 .. xr_max)."""
    material = section_poly(TOP, (0, 0, z), (0, 0, 1), 0, 1)
    material = affinity.translate(material, -X0, 0)
    window = sbox(0, 1.0, xr_max, 209.0)
    return window.difference(material)


def loops(segs, ax0, ax1, tol=1e-3):
    """Join section edges (lists of 3D points) into closed rings in the plane (ax0, ax1)."""
    segs = [[(p[ax0], p[ax1]) for p in s] for s in segs]
    out = []
    while segs:
        cur = segs.pop(0)
        changed = True
        while changed:
            changed = False
            for i, s in enumerate(segs):
                if math.dist(s[0], cur[-1]) < tol:
                    cur += s[1:]
                elif math.dist(s[-1], cur[-1]) < tol:
                    cur += s[::-1][1:]
                elif math.dist(s[-1], cur[0]) < tol:
                    cur = s[:-1] + cur
                elif math.dist(s[0], cur[0]) < tol:
                    cur = s[::-1][:-1] + cur
                else:
                    continue
                segs.pop(i)
                changed = True
                break
        if len(cur) > 3:
            out.append(cur)
    return out


def section_poly(s, origin, normal, ax0, ax1, n=24):
    """Section of a solid as a shapely (multi)polygon. Nested rings alternate material and void."""
    g = None
    for ring in loops(section(s, origin, normal, n), ax0, ax1):
        p = Polygon(ring).buffer(0)
        g = p if g is None else g.symmetric_difference(p)
    return g


# ---------------------------------------------------------------- plans (xr, y)
def pocket_plan():
    """Spacer pocket and brass step together, open at the end face; R4 at the back corners."""
    p = sbox(-10, POCKET_Y[0], POCKET_XR, POCKET_Y[1])
    return p.buffer(-CUTTER_R, join_style=1).buffer(CUTTER_R, join_style=1).intersection(sbox(-2, 0, 30, 210))


def roller_pockets_plan():
    """The roller pockets as they are in carriage-top, at the height of the spacer pocket."""
    v = plan_voids(43.0)
    keep = [g for g in getattr(v, 'geoms', [v]) if g.bounds[0] > POCKET_XR and g.area > 50]
    return unary_union(keep)


def opening_plan():
    """One straight cut per side that joins the roller pocket to the spacer pocket (z 40.5 to 45)."""
    return unary_union([sbox(OPENING_X[0], y0, OPENING_X[1], y1) for y0, y1 in OPENING_Y])


def step_plan():
    """The 0.5 mm step for the brass, from z 40.5 up to the step top. Cut with the same R2 end mill
    from below: it runs 2 mm past each pocket end at the end face, so its back wall is full length."""
    p = sbox(-10, POCKET_Y[0] - CUTTER_R, BR_X[1], POCKET_Y[1] + CUTTER_R)
    return p.buffer(-CUTTER_R, join_style=1).buffer(CUTTER_R, join_style=1).intersection(sbox(-2, 0, 1, 210))


def rounded_back(x0, x1, y0, y1, r):
    """Rectangle with square front corners (x0) and back corners (x1) rounded with radius r."""
    p = sbox(-10, y0, x1, y1).buffer(-r, join_style=1).buffer(r, join_style=1)
    return p.intersection(sbox(x0, y0 - 1, x1 + 1, y1 + 1))


def spacer_plan():
    """Printed spacer: back corners R4.2, to clear the R4 pocket corners."""
    return rounded_back(BR_X[1], POCKET_XR, BR_Y[0], BR_Y[1], SPACER_R)


def felt_plan():
    """Felt strip, cut along the spacer outline after it is glued on."""
    return rounded_back(FELT_X[0], FELT_X[1], FELT_Y[0], FELT_Y[1], FELT_R)


def brass_plan():
    return sbox(BR_X[0], BR_Y[0], BR_X[1], BR_Y[1])


# ---------------------------------------------------------------- solids
def step_and_pocket_cut():
    c = prism(pocket_plan(), Z_UNDER - 1.0, Z_CEIL)
    step = prism(step_plan(), Z_UNDER - 1.0, Z_STEP_TOP)
    c = fuse(c, step)
    op = opening_plan()
    if not op.is_empty:
        c = fuse(c, prism(op, Z_UNDER - 1.0, Z_CEIL))
    for y in SCREW_Y:                              # M3 tapped hole, drawn at the tap drill size
        c = fuse(c, cyl_x(BR_X[1] - 0.1, y, SCREW_Z, TAP_D / 2, DRILL_DEPTH + 0.1))
    return c


def carriage_top_new():
    return cut(TOP, step_and_pocket_cut())


def brass_outline():
    """Front view outline (y, z): top corners R4, bottom corners sharp (they scrape)."""
    y0, y1, r = BR_Y[0], BR_Y[1], BR_R
    pts = [(y0, Z_BR_UNDER), (y1, Z_BR_UNDER)]
    for k in range(0, 13):                       # top right arc
        t = math.radians(k * 90 / 12)
        pts.append((y1 - r + r * math.cos(t), Z_BR_TOP - r + r * math.sin(t)))
    for k in range(0, 13):                       # top left arc
        t = math.radians(90 + k * 90 / 12)
        pts.append((y0 + r + r * math.cos(t), Z_BR_TOP - r + r * math.sin(t)))
    return pts


def brass():
    pts = brass_outline()
    s = prism_yz(pts, BR_X[0], BR_X[1])
    for y in SCREW_Y:
        s = cut(s, cyl_x(BR_X[0] - 1, y, SCREW_Z, HOLE_D / 2, BR_T + 2))
    return s


def spacer():
    """Drawn as clamped: it fills the 5.5 mm between the brass and the pocket wall."""
    z0, z1 = spacer_z()
    return prism(spacer_plan(), z0, z1)


def felt(pressed=False):
    """Free felt, or pressed flat onto the strip (0.01 mm above it: the strip shape in the CAD is
    4 µm above z 40 from rounding)."""
    z0, z1 = felt_z()
    if pressed:
        z0 = Z_STRIP + 0.01
    return prism(felt_plan(), z0, z1)


def screws():
    """ISO 7380-1 M3 x 8: head on the brass front face, shank at the tap drill size."""
    out = []
    for y in SCREW_Y:
        h = cyl_x(BR_X[0] - HEAD_K, y, SCREW_Z, HEAD_D / 2, HEAD_K)
        out.append(fuse(h, cyl_x(BR_X[0], y, SCREW_Z, TAP_D / 2 - 0.01, SCREW_L)))
    return out


def rollers():
    return [cyl_y(X(ROLLER_XR), y - ROLLER_L / 2, ROLLER_Z, ROLLER_R, ROLLER_L) for y in ROLLER_Y]
