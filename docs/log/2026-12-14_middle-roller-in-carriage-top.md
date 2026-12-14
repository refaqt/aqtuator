# 2026-12-14 — A middle seal strip roller at each end of carriage-top

**Role(s):** engineering, cad

## Goal

Niels Bosmans asked for a third roller in carriage-top, in the middle of the width, with the same
size as the two edge rollers. Carriage-bottom keeps two rollers at each end. This is the layout of
the [log of 2026-12-12](2026-12-12_middle-roller-at-rollers-1-and-4.md), which found room for it
if the middle M5 holes of the load mount get shorter. Niels Bosmans chose the shorter holes, and
asked to check if all M5 holes can be a bit longer than 7 mm (drill) and 6 mm (thread).

## Outcome

- **Carriage-top has six rollers now:** at each end, two at the strip edges and one on the centre
  line. The middle roller has the same pocket, axle slot and two axle screw holes as an edge
  roller, on the same line along the travel. The stage has ten rollers.
- **The middle pocket opens into the wiper pocket, like the edge pockets.** The first version
  left a thin wall (about 0.7 mm) between them. Niels Bosmans saw it in FreeCAD. An opening
  26 mm wide now removes it. Around each middle roller, the part now has exactly the same
  material as around an edge roller (10 486.5 mm³ in the same box).
- **The stage assembly holds the two new rollers.** They sit at the same height and the same angle
  as the edge rollers. They touch carriage-top and the seal strip in the same way as the edge
  rollers. Nothing else clashes.
- **M5 holes of the load mount:**

  | Holes | Before | Now | Thinnest wall to a pocket |
  | --- | --- | --- | --- |
  | Outer rows, corners (4) | 7 mm drill, 6 mm thread | 7.5 mm drill, 6.5 mm thread | 1.06 → 0.63 mm |
  | Outer rows, middle (2) | 13 mm drill, 10 mm thread | 7.5 mm drill, 6.5 mm thread | the new pocket is under it; 0.63 mm |
  | Inner rows (6) | 11 mm drill, 9 mm thread | 11 mm drill, 10 mm thread | 2.55 mm, no change |

- **Longer is not possible in the outer rows.** The thinnest wall is at the edge of the roller
  pocket, 11 mm above the underside. With an 8 mm drill it is only 0.2 mm, and at 8.5 mm the drill
  breaks into the pocket. The 0.63 mm wall is only at a small corner, at the edge of the pocket
  ceiling. A minimum wall for this part is not written down anywhere. Niels Bosmans accepted the
  0.63 mm wall on 2026-12-14.
- **Inner rows:** the drill stays 11 mm, because the wall to the underside recess drops from 2.55
  to 1.6 mm with a 12 mm drill. The thread grows to 10 mm (2 × d), with 1 mm of drill below it,
  like the outer rows and the scraper screws.
- The load mount interface is now version 2 (`CarriageMountInterface_v2`, and `2.0` in
  `okh.toml`). Load screws in the outer rows must not reach deeper than 6.5 mm.
- The bill of materials (BOM) now has 20 bearings, 10 axles and 20 washers for the rollers.

![One end of carriage-top in two cuts, seen from above, with the new middle roller marked](images/2026-12-14-03.png)

*One end of carriage-top, cut 3 mm and 9 mm above the underside. Red: the new middle roller.
At 3 mm, all three roller pockets open into the wiper pocket at the end face.*

## Not checked

- **The seal strip with this layout in the strip design tool.** The tool has the middle roller as
  an option (`r1_middle`). It stays off by default, as Niels Bosmans asked. The studies of
  2026-12-12 and 2026-12-13 ran with it on.
- **Thread strength of the shorter threads.** The two middle holes lose 3.5 mm of thread. No check
  of thread strip-out in EN AW-7075 under the load or the end-stop crash was made. The crash study
  counts the screws, not the thread length.
- **The model in the FreeCAD window.** The files were changed and saved without a window. The
  colour files of the window were copied back from the version before the save. Open both files in
  FreeCAD once and look at them before the next change.
- The pictures in the module README still show the old carriage-top.

## Next Steps

1. Open `carriage-top.FCStd` and `compact-stage.FCStd` in FreeCAD and look at the middle rollers.
2. Turn `r1_middle` on by default in the strip design tool, when the strip design is chosen.
3. Check thread strip-out of the 6.5 mm M5 threads with the maker's data for EN AW-7075.

<details>
<summary>Technical notes</summary>

- carriage-top: new features at the end of the body, after `ScraperScrewPattern`:
  `MidRollerPocketSketch` / `MidRollerPocket`, `MidAxleSlotSketch` / `MidAxleSlot`,
  `MidAxleScrewSketch` / `MidAxleScrewHoles`, `MidRollerLipSketch` / `MidRollerLipPocket`. Each sketch is a copy of the edge
  roller sketch (`Sketch005`, `Sketch006`, `Sketch007`, `Sketch009`) with the same expressions to
  carriage-bottom, but its `roller_offset` dimension is replaced by "centre point on the X axis".
  `MidWiperOpeningSketch` / `MidWiperOpening` cut the opening into the wiper pocket, like
  `opening_end_x` and `opening_y_in/out` in `WiperPocketSketch` for the edge rollers: from the lip
  end (x = 94.83) to halfway into the wiper pocket (x = 102), 26 mm wide, `wiper_pocket_h` deep.
  `MidRollerMirror` (mirror in the YZ plane) copies all five features to the other end.
  All five sketches are fully constrained. The body is one valid solid.
- New frames `IF_roller_mid_start` (x = 92.83, y = 0, z = 4.5) and `IF_roller_mid_end`
  (x = −92.83), copied from `IF_roller_a_start` and `IF_roller_a_end` with y = 0.
- Params sheet: `centre_thread_depth = corner_thread_depth`, `centre_hole_depth =
  corner_hole_depth`, `corner_thread_depth` 6.5 mm, `corner_hole_depth` 7.5 mm,
  `inner_thread_depth` 10 mm.
- Wall check: the body with the three M5 hole features suppressed, then the distance from a
  Ø4.2 mm drill with a 118° point (and a Ø5 mm thread cylinder) to every other cavity, for drill
  depths 6 to 13 mm. Outer rows: 7 mm → 1.06 mm, 7.5 mm → 0.63 mm, 8 mm → 0.21 mm, 8.5 mm → 0.
  The thread cylinder keeps 2.0 mm at 6.5 mm. Inner rows: 11 mm → 2.55 mm, 12 mm → 1.61 mm.
- Assembly: links `roller_top_mid_start` and `roller_top_mid_end` to `roller#Assembly`, with fixed
  joints `Fixed_roller_top_mid_start` and `Fixed_roller_top_mid_end` from the new frames to the
  roller frame `IF_axle`, like the edge rollers. Solved positions: x 311.51 and 125.84, y 105,
  z 45.
- Both files were saved with `cad_build.save()` from FreeCADCmd. That save left out the window's
  colour files (`LineColorArray`, `PointColorArray`, `ShapeAppearance`) and the thumbnail. They
  were copied back from the committed version; the view data refers to the same names.
- The STEP export was written again with `Import.export` of the top-level objects, hidden objects
  left out, as in `doqs export`. `doqs export` itself stops on this assembly, because the assembly
  has no Params sheet.
- `doqs check`: all gates pass.

</details>
