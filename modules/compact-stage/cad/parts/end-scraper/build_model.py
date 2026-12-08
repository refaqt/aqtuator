"""Rebuild the brass scraper at one end of carriage-top, in the GUI or headless.

Run headless with:

    FreeCADCmd cad/parts/end-scraper/build_model.py

The scaffolding lives in `doqs/scripts/cad_build.py`. See `doqs/docs/agent-cad.md`
for why the interactive path never saves.
"""

import csv
import sys
from pathlib import Path

try:
    _HERE = Path(__file__).resolve().parent
except NameError:  # exec()'d from the FreeCAD console
    _HERE = Path.cwd() / "cad"


def _doqs_scripts(start):
    """Find `doqs/scripts/` by walking up from this module's `cad/`."""
    for base in [start, *start.parents]:
        candidate = base / "doqs" / "scripts"
        if (candidate / "cad_build.py").is_file():
            return candidate
    raise RuntimeError(
        f"doqs/scripts/cad_build.py not found above {start} — "
        "run from inside a machine repository with the doqs submodule checked out."
    )


sys.path.insert(0, str(_doqs_scripts(_HERE)))

from cad_build import bind, body, dim, frame, main, part, sheet  # noqa: E402

#: Label of the Part container. The scaffold names it after the folder, not the document.
PART_LABEL = "end-scraper"


#: Axes of the wiper parts at one end of carriage-top.
AXES = (
    "X along the travel, pointing out of the carriage; Y across, Z up. Origin: on the face of "
    "the scraper step in the carriage-top end face, in the middle of the carriage width, at "
    "the height of the carriage-top underside. Frame IF_carriage_top sits there."
)


def fill_sheet(doc, params, names):
    """Write the module parameters this part reads into its Params sheet, one aliased cell each."""
    units = {}
    with open(_HERE.parents[1] / "params.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(line for line in f if not line.startswith("#")):
            units[r["alias"]] = r["unit"]
    p = sheet(doc)
    p.clearAll()
    for row, alias in enumerate(names, start=1):
        value = params[alias]
        text = str(getattr(value, "Value", value))
        unit = units.get(alias, "")
        p.set(f"A{row}", alias)
        p.set(f"B{row}", f"={text} {unit}" if unit else text)
        p.setAlias(f"B{row}", alias)
    p.recompute()
    doc.recompute()


def remove_features(doc, body_obj):
    """Remove every feature of a Body, so a rebuild starts clean."""
    for obj in list(body_obj.Group):
        if obj.TypeId == "App::Origin":
            continue
        body_obj.removeObject(obj)
        doc.removeObject(obj.Name)


def plane(body_obj, role):
    return next(f for f in body_obj.Origin.OriginFeatures if getattr(f, "Role", "") == role)


def rounded_rect(sk, lo, hi, half, r, exprs, round_side):
    """A rectangle with two rounded corners on one side, fully constrained.

    The rectangle runs from `lo` to `hi` along the first sketch axis ("a") when
    `round_side` is "a_lo", or along the second ("b") when it is "b_hi"; it is
    `2 * half` wide along the other axis, centred on the sketch origin. The two
    corners on `round_side` get radius `r`. `exprs` holds the expressions
    for "lo", "hi", "width" and "r".
    """
    import math

    import Part
    import Sketcher
    from FreeCAD import Vector

    C = Sketcher.Constraint

    if round_side == "a_lo":
        def P(u, v):          # u along the rounded direction, from the rounded side
            return Vector(u, v, 0)
        start, end = 90.0, 180.0
        lines = [((hi, -half), (hi, half)), ((hi, half), (lo + r, half)), None,
                 ((lo, half - r), (lo, -half + r)), None, ((lo + r, -half), (hi, -half))]
        arcs = {2: ((lo + r, half - r), 90.0, 180.0), 4: ((lo + r, -half + r), 180.0, 270.0)}
        straight_along, straight_across = "Vertical", "Horizontal"
        sym_axis = -1
        dist_pos, dist_w = "DistanceX", "DistanceY"
    else:  # "b_hi": round the two corners at the high end of the second axis
        def P(u, v):
            return Vector(u, v, 0)
        lines = [((-half, lo), (half, lo)), ((half, lo), (half, hi - r)), None,
                 ((half - r, hi), (-half + r, hi)), None, ((-half, hi - r), (-half, lo))]
        arcs = {2: ((half - r, hi - r), 0.0, 90.0), 4: ((-half + r, hi - r), 90.0, 180.0)}
        straight_along, straight_across = "Horizontal", "Vertical"
        sym_axis = -2
        dist_pos, dist_w = "DistanceY", "DistanceX"

    geo = []
    for i in range(6):
        if i in arcs:
            (cu, cv), a0, a1 = arcs[i]
            geo.append(Part.ArcOfCircle(Part.Circle(P(cu, cv), Vector(0, 0, 1), r),
                                        math.radians(a0), math.radians(a1)))
        else:
            a, b = lines[i]
            geo.append(Part.LineSegment(P(*a), P(*b)))
    sk.addGeometry(geo, False)
    sk.addConstraint([
        C("Coincident", 0, 2, 1, 1), C("Tangent", 1, 2, 2, 1), C("Tangent", 2, 2, 3, 1),
        C("Tangent", 3, 2, 4, 1), C("Tangent", 4, 2, 5, 1), C("Coincident", 5, 2, 0, 1),
        C(straight_across, 1), C(straight_along, 3), C(straight_across, 5), C("Equal", 2, 4),
        C("Symmetric", 0, 1, 0, 2, sym_axis),
    ])
    def signed(geo_index, value, expr, name):
        # A distance from the origin to a point. FreeCAD keeps these positive, so a point on
        # the negative side is measured from the point to the origin, by the negated expression.
        if value >= 0:
            dim(sk, C(dist_pos, -1, 1, geo_index, 1, value), expr, name)
        else:
            dim(sk, C(dist_pos, geo_index, 1, -1, 1, -value), f"-({expr})", name)

    dim(sk, C("Radius", 2, r), exprs["r"], "corner_r")
    dim(sk, C(dist_w, 0, 1, 0, 2, 2 * half), exprs["width"], "width")
    if round_side == "a_lo":
        signed(0, hi, exprs["hi"], "hi")
        signed(3, lo, exprs["lo"], "lo")
    else:
        signed(0, lo, exprs["lo"], "lo")
        signed(3, hi, exprs["hi"], "hi")
    sk.Document.recompute()
    if sk.DoF != 0 or sk.RedundantConstraints or sk.ConflictingConstraints:
        raise RuntimeError(
            f"{sk.Label}: DoF {sk.DoF}, redundant {sk.RedundantConstraints}, "
            f"conflicting {sk.ConflictingConstraints}")
    return sk


NAMES = ("scraper_t", "scraper_l", "scraper_h", "scraper_gap", "strip_under_gap", "wiper_corner_r",
         "scraper_hole_d", "scraper_screw_n", "scraper_screw_edge", "scraper_screw_pitch",
         "scraper_screw_h")


def build(doc, params):
    """The brass scraper: a flat plate in the step of the carriage-top end face.

    Its bottom edge is `scraper_gap` above the seal strip. Its two top corners are rounded
    with `wiper_corner_r`. Round holes for the M3 screws (ISO 7380-1), no slots: the play in
    the holes sets the height. See docs/decisions/2026-12-08_felt-wiper-behind-the-brass-scraper.md.
    """
    import Part
    import Sketcher
    from FreeCAD import Vector

    f = lambda k: float(getattr(params[k], "Value", params[k]))  # noqa: E731
    fill_sheet(doc, params, NAMES)
    container = part(doc, PART_LABEL)
    b = body(doc, container=container)
    remove_features(doc, b)
    yz = plane(b, "YZ_Plane")

    bottom = f("scraper_gap") - f("strip_under_gap")
    sk = b.newObject("Sketcher::SketchObject", "ScraperOutline")
    sk.AttachmentSupport = [(yz, "")]
    sk.MapMode = "FlatFace"
    e_bottom = "Params.scraper_gap - Params.strip_under_gap"
    rounded_rect(sk, bottom, bottom + f("scraper_h"), f("scraper_l") / 2, f("wiper_corner_r"),
                 {"lo": e_bottom, "hi": e_bottom + " + Params.scraper_h",
                  "width": "Params.scraper_l", "r": "Params.wiper_corner_r"}, "b_hi")
    pad = b.newObject("PartDesign::Pad", "Plate")
    pad.Profile = sk
    bind(pad, "Length", "Params.scraper_t")

    hs = b.newObject("Sketcher::SketchObject", "ScrewHoleSketch")
    hs.AttachmentSupport = [(yz, "")]
    hs.MapMode = "FlatFace"
    y0 = -(f("scraper_l") / 2 - f("scraper_screw_edge"))
    hs.addGeometry(Part.Circle(Vector(y0, f("scraper_screw_h"), 0), Vector(0, 0, 1),
                               f("scraper_hole_d") / 2), False)
    C = Sketcher.Constraint
    dim(hs, C("Diameter", 0, f("scraper_hole_d")), "Params.scraper_hole_d", "scraper_hole_d")
    dim(hs, C("DistanceX", 0, 3, -1, 1, -y0), "Params.scraper_l / 2 - Params.scraper_screw_edge",
        "first_screw_y")
    dim(hs, C("DistanceY", -1, 1, 0, 3, f("scraper_screw_h")), "Params.scraper_screw_h",
        "scraper_screw_h")
    hole = b.newObject("PartDesign::Pocket", "ScrewHole")
    hole.Profile = hs
    hole.Type = "ThroughAll"
    hole.SideType = "Symmetric"

    row = b.newObject("PartDesign::LinearPattern", "ScrewHoles")
    row.Originals = [hole]
    row.Direction = (plane(b, "Y_Axis"), [""])
    bind(row, "Occurrences", "Params.scraper_screw_n")
    bind(row, "Length", "(Params.scraper_screw_n - 1) * Params.scraper_screw_pitch")
    b.Tip = row
    for o in (sk, hs, pad, hole):
        o.Visibility = False
    frame(doc, "IF_carriage_top", container=container)


# Keep this line exactly as it is.  Do not put it under
# `if __name__ == "__main__":` -- FreeCADCmd 1.1 sets __name__ to "build_model",
# so that test is false and the build is skipped without a word.  main() builds
# unless this file is being imported.
main(build, globals(), cad_dir=_HERE)
