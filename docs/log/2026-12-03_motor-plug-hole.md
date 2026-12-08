# 2026-12-03 — The motor D-sub plug now fits through carriage-bottom

**Role(s):** cad, engineering

## What changed

The hole in carriage-bottom that the motor plug goes through is now 58 × 18 mm, with 4 mm corner
radii. It was 56 × 18 mm. The MK21 D-sub 9W4 plug now passes with at least 0.5 mm of room on each
side, as Niels Bosmans asked. Before, it did not pass at all.

## Why it matters

The old hole was long and wide enough on paper, but its 4 mm round corners cut 0.05 mm into the
rounded corners of the plug flange. So the plug could not go through, even with no room left.

## What you need to do

- **Open the assembly once in FreeCAD with a window, recompute and save it.** The new hole
  renumbered three edges of carriage-bottom that the cooling block screw joints use (see the
  technical notes). FreeCAD finds the right edges by itself, but only a save writes the new
  numbers. Then check for "Broken link" and export the STEP file of the assembly again.
- **Check the plug size against the maker's drawing.** The size comes from a STEP model, not a
  drawing. Until it is checked, it is "not confirmed".

## How it was checked

| Check | Result |
| --- | --- |
| Plug model moved up through the hole, from below the carriage to the top face | No overlap. Smallest room 0.504 mm (round corners), 0.65 mm (long sides), 1.75 mm (ends) |
| Old hole, the same test with no room asked | The plug flange corners cut 0.05 mm into the hole corners |
| Wall from the hole to the guide block pockets | 3 mm at both ends (before: 5 mm and 3 mm) |
| Other features near the hole | None closer than before |
| Hole sketch | Fully constrained; length, width, corner radius and wall come from `Params` |
| carriage-bottom body | One valid solid, 810 mm³ less material |
| `./doqs.sh check` | Passes, no new warnings |

**Not checked:**

- The assembly was not opened. The library parts of `refaqt/stoq` could not be downloaded in this
  session, so the assembly could not load. Its fingerprint and STEP file are not updated.
- Whether the plug can reach the hole from below with the forcer mounted. The plug is 52 mm long
  and rigid.
- The read head cable goes up the same hole, beside the motor cable. Fit the motor plug first.

<details>
<summary>Technical notes</summary>

- **Plug size**, measured on a STEP model of the plug that Niels sent on 2026-12-03 (exported
  from a 3D viewer; the maker is not named). Across the cable axis the widest part is the flange:
  54.5 × 16.7 mm, corner radius 1.5 mm. The front shell is 37.7 × 9 mm. The rigid part is 52 mm
  long. The [14 October log](2026-10-14_saho-robot-call-encoder-and-mk21-connector.md) said
  "52 mm wide"; this model is 54.5 mm wide at the flange. The STEP file is not committed (supplier
  CAD).
- **New parameters** in `modules/compact-stage/cad/params/default.csv` and in the `Params` sheet of
  carriage-bottom (cells H72 to I79): `motor_plug_flange_w`, `motor_plug_flange_t`,
  `motor_plug_corner_r`, `motor_plug_gap` (0.5 mm), `motor_plug_hole_r` (4 mm, an 8 mm end mill),
  `motor_plug_hole_w` (18 mm, 17.7 mm rounded up), `motor_plug_hole_l` (58 mm),
  `motor_plug_hole_wall` (3 mm).
- **Smallest length** for the gap at R4 corners:
  `2 * (flange_w/2 - corner_r + hole_r - sqrt((hole_r - corner_r - gap)^2 - (flange_t/2 - corner_r - hole_w/2 + hole_r)^2))`
  = 57.98 mm. 58 mm is used.
- **Choices Niels made:** keep the 4 mm corners (8 mm end mill through 27.5 mm). Rejected:
  55.5 × 17.7 mm with 2 mm corners (exact 0.5 mm all round, but a 4 mm end mill 7 diameters
  deep), and 56 × 18 mm with 2.5 mm corners.
- **carriage-bottom:** `Pocket012` is now labelled "MotorPlugHole (motor D-sub passes through)",
  its sketch `Sketch023` "MotorPlugHoleSketch". Constraints bound and named: `plug_hole_l`,
  `plug_hole_w`, `plug_hole_r`, `plug_hole_wall`. The hole now runs Y 61 to 119 (before 63 to
  119). One typed number stays in the sketch: a 3 mm offset of a construction line, which was
  there before.
- **Headless edit.** This cloud session has no FreeCAD window, so the edit was made with
  `FreeCADCmd` (FreeCAD 1.1). The save left out `GuiDocument.xml` and the colour data (381
  entries). They were copied back from the file before the edit, as the
  [mistake note](../mistakes/2026-12-02_headless-save-hid-every-part.md) says. The entries are
  now compressed, so the file is 3.2 MB instead of 26.5 MB.
- **Renamed edges** ([mistake note](../mistakes/2026-12-02_new-pocket-broke-edge-joints.md)):
  `Joint_cooling_screw_a`, `_b`, `_c` point at `Body.Edge987`, `Edge989`, `Edge922`. In the new
  model these are `Edge988`, `Edge990`, `Edge923` (radius 2.95 mm, centres (128, 89.5, 20.3),
  (140, 89.5, 20.3), (198, 100.5, 16.8)). The stored toponaming names of all three resolve to
  the new edges. The other edge joints point at the base and the strip clamps, which did not
  change.
- **Warnings already there before the change:** `Sketch025` has a missing external reference to
  `Pocket013`, and `CableDip` removes no material in a headless recompute.
- **Architecture:** new `MotorPlugPassageInterface_v1` in `architecture/compact-stage.sysml`, a
  port on `CarriageBottom` and on `Forcer`, and one connection. Inside the module, so `okh.toml`
  does not change.

</details>
