# 2026-12-02 — A headless save hid every part of the assembly

## What happened

Three joints of the compact stage assembly were repaired and the file was saved with `FreeCADCmd`
(FreeCAD without a window). The pull request went up. When Niels Bosmans opened the assembly,
every part was hidden.

## Why it went wrong

FreeCAD keeps what is visible, and the colours, in a part of the `.FCStd` file called
`GuiDocument.xml`. Only FreeCAD with a window writes it. A save from `FreeCADCmd` leaves it out,
and FreeCAD then opens every object hidden. The checks did not see it: the geometry, the
fingerprint and the STEP file were all correct.

## Prevention rule

Do not save a model with `FreeCADCmd` unless nothing else is possible. Save it in FreeCAD with a
window (through the FreeCAD MCP server). If you did save headless, check that the file still holds
`GuiDocument.xml` (it is a zip file). If it is missing, copy it back from the version before the
save. Then open the file in FreeCAD with a window and look at it before you commit.

## Related

- `docs/log/2026-12-02_read-head-cable-route.md`
- [A new pocket broke joints that point at edges by name](2026-12-02_new-pocket-broke-edge-joints.md)
