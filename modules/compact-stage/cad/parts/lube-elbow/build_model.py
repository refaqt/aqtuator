"""Rebuild the lube elbow: the angled grease connector in the nipple hole of each guide block.

Run headless with:

    FreeCADCmd cad/parts/lube-elbow/build_model.py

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
PART_LABEL = "lube-elbow"


#: Axes of the lube elbow.
AXES = (
    "Z along the nipple axis, pointing out of the guide block; X up in the stage (towards the "
    "carriage bottom), Y across. Origin: on the nipple axis, on the outer face of the QZ "
    "lubricator. The pin points to -Z. Frame IF_block sits there."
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


NAMES = ("lube_pin_d", "lube_pin_l", "lube_body_below", "lube_seat_h", "lube_body_h", "lube_body_w",
         "lube_body_l", "lube_port_x", "lube_tap_d", "lube_tap_depth", "lube_bore_d")


def _turn_down(feature):
    """Turn a PartDesign cylinder so that it grows along -X: down from the top face."""
    import FreeCAD

    placement = feature.Placement
    placement.Rotation = FreeCAD.Rotation(FreeCAD.Vector(0, 1, 0), -90)
    feature.Placement = placement


def build(doc, params):
    """The lube elbow: a milled block with a pin that takes the place of the THK nipple PB1021B.

    The Ø4 pin goes through the QZ lubricator into the nipple hole of the SSR15XV block. THK said
    by phone on 2026-12-11 that the grease port may go through the QZ. The M5 hole on the top face takes
    the angled Indunorm Schmieranschluss-M5-W. The body reaches up into carriage-bottom, so that the
    4 mm tube leaves the fitting lube_tube_top_depth under the top face of carriage-bottom. A Ø2
    bore from the pin tip and a Ø2 bore down from the M5 hole meet inside the body, so no hole
    needs a plug. The M5 thread itself is not drawn: the hole is the tap drill. Make it from brass
    or steel.
    """
    fill_sheet(doc, params, NAMES)
    container = part(doc, PART_LABEL)
    b = body(doc, container=container)
    remove_features(doc, b)

    box = b.newObject("PartDesign::AdditiveBox", "ElbowBody")
    bind(box, "Length", "Params.lube_body_h")
    bind(box, "Width", "Params.lube_body_w")
    bind(box, "Height", "Params.lube_body_l")
    bind(box, "Placement.Base.x", "-Params.lube_body_below")
    bind(box, "Placement.Base.y", "-Params.lube_body_w / 2")
    pin = b.newObject("PartDesign::AdditiveCylinder", "Pin")
    bind(pin, "Radius", "Params.lube_pin_d / 2")
    bind(pin, "Height", "Params.lube_pin_l")
    bind(pin, "Placement.Base.z", "-Params.lube_pin_l")
    bore = b.newObject("PartDesign::SubtractiveCylinder", "Bore")
    bind(bore, "Radius", "Params.lube_bore_d / 2")
    bind(bore, "Height", "Params.lube_pin_l + Params.lube_port_x")
    bind(bore, "Placement.Base.z", "-Params.lube_pin_l")
    tap = b.newObject("PartDesign::SubtractiveCylinder", "TapHole")
    bind(tap, "Radius", "Params.lube_tap_d / 2")
    bind(tap, "Height", "Params.lube_tap_depth")
    # The cylinder grows along its own Z. Turned -90 degrees about Y, that is -X: down from
    # the top face into the body.
    _turn_down(tap)
    bind(tap, "Placement.Base.x", "Params.lube_seat_h")
    bind(tap, "Placement.Base.z", "Params.lube_port_x")
    # From the bottom of the M5 hole down to the bore on the nipple axis.
    drop = b.newObject("PartDesign::SubtractiveCylinder", "PortBore")
    bind(drop, "Radius", "Params.lube_bore_d / 2")
    bind(drop, "Height", "Params.lube_seat_h + Params.lube_bore_d / 2")
    _turn_down(drop)
    bind(drop, "Placement.Base.x", "Params.lube_seat_h")
    bind(drop, "Placement.Base.z", "Params.lube_port_x")
    b.Tip = drop

    # Joins the grease port on the outer face of the QZ lubricator (frame IF_lube_port of the
    # stoq model SSR15X-QZ): on the axis, on that face. Z points away from the pin, out of the block.
    frame(doc, "IF_block", x="0", y="0", z="0", container=container)
    # Takes the angled fitting: on the axis of the M5 hole, on the top face. Z points out of the hole.
    frame(doc, "IF_port", x="Params.lube_seat_h", y="0", z="Params.lube_port_x",
          angle="90", axis=(0, 1, 0), container=container)


# Keep this line exactly as it is.  Do not put it under
# `if __name__ == "__main__":` -- FreeCADCmd 1.1 sets __name__ to "build_model",
# so that test is false and the build is skipped without a word.  main() builds
# unless this file is being imported.
main(build, globals(), cad_dir=_HERE)
