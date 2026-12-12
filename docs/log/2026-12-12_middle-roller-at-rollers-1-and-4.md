# 2026-12-12 — A middle roller at rollers 1 and 4 fits, if the two middle M5 holes get shorter

**Role(s):** engineering, cad

## Goal

Niels Bosmans asked if there is room for a third roller in carriage-top, in the middle of the
width, at rollers 1 and 4. The holes of the brass scraper may change.

The question as understood: a third roller centred on the width (y = 0), with the same pocket,
axle slot and axle screws as the two edge rollers, on the same line.

## Outcome

- **There is room.** The brass scraper screws are not in the way. The M5 mounting hole in the
  middle of each carriage end is in the way.
- **Space needed.** The axle slot of an edge roller is 37 mm long across the width. A middle
  roller fills 18.5 mm on each side of the middle. Along the travel it runs from 6.7 to 20.2 mm
  in from the carriage end face, like the edge rollers.
- **What is near it:**

  | Feature | Where | Clash? |
  | --- | --- | --- |
  | Brass scraper screws (4 × M3) | 30.2 mm and 90.5 mm on each side of the middle | **No.** About 10 mm of wall is left. The scraper holes need no change. |
  | Inner M5 mounting holes, 11 mm drill | 25 mm in from the end face, in the middle | No. The wall is about 2.7 mm, the same as at the edge rollers today. |
  | **Outer M5 mounting hole in the middle, 13 mm drill, 10 mm thread** | 5 mm in from the end face, in the middle | **Yes.** The roller pocket is 11 mm deep. The hole reaches down to 6.5 mm above the underside, so it breaks into the pocket by about 0.4 mm (0.8 mm of thread). |
  | Wiper pocket | Behind the roller pocket | The wall is 0.7 mm, the same as at the edge rollers today. |

- **The fix is already used in the model.** The corner M5 holes sit over the edge-roller pockets.
  That is why they are only 7 mm deep, with 6 mm of thread. If the two middle holes get the same
  depth, the middle roller fits.
- **What that costs.** The two middle holes lose the 10 mm thread (2 × d) that was chosen on
  purpose. All six holes in the outer rows then have 6 mm of thread. The mounting interface
  `CarriageMountInterface_v1` names the thread depth of each row, so it needs a new version.
- **The other way.** Move the middle roller about 1.5 mm further in from the end face. The deep
  threads stay, but the three rollers are no longer on one line.

## Not checked

- The strip shape and the roller and bearing forces with a third roller. The seal strip design
  tool models one edge roller in each half of the strip and cuts the model at the middle of the
  width. A middle roller sits on that cut, so the tool must be changed first.
- Whether the middle roller removes the bump of the paper test between rollers 1 (see
  [the mistake note of 2026-12-10](../mistakes/2026-12-10_strip-shape-shown-on-one-line-only.md)).
  It should press the bump down to the roller line, but no model has shown it.

## Next Steps

1. Niels Bosmans chooses: shorter middle M5 holes, or a middle roller 1.5 mm further in.
2. If the roller is added: in one change, the roller pocket, axle slot and axle screws in
   carriage-top, `centre_hole_depth` 13 → 7 and `centre_thread_depth` 10 → 6, a new version of
   `CarriageMountInterface` in `architecture/compact-stage.sysml`, a check of `okh.toml`, and two
   more rollers in the BOM.
3. Change the seal strip design tool for a roller on the middle line and run it.

<details>
<summary>Technical notes</summary>

- Source: `modules/compact-stage/cad/parts/carriage-top/carriage-top.FCStd`, read from Git LFS.
  FreeCAD was not installed in the cloud session. The body shape (`Body.Shape.brp` inside the
  file) was loaded with OCP (`cadquery-ocp`) and probed point by point in slices at several
  heights. The feature properties and the Params sheet were read from `Document.xml`.
- Coordinates are carriage-top local: end faces at x = ±105, underside at z = 0, top at z = 19.5.
- Edge roller (MultiTransform of Pocket003, Pocket004, Hole001, Pocket006, mirrored to four
  corners): roller pockets at x 84.83 to 98.33, 11 mm deep (y 57.5 to 83.5). Axle slot Pocket004
  at x 85.83 to 93.83, y 52.0 to 89.0, `axle_slot_depth` 5.5 mm. Axle screws Hole001 (M3, Ø3.4,
  8 mm from z 5.5) at x 89.83, y 57.5 and 83.5.
- CentreMountHoles: M5, Ø4.2 drill, at x = ±100, y = 0, `centre_hole_depth` 13 mm,
  `centre_thread_depth` 10 mm. The drill covers x 97.9 to 102.1 and z 6.5 to 19.5, plus its drill
  point. It overlaps the pocket at x 97.9 to 98.33, z 6.5 to 11.
- CornerMountHoles: x = ±100, y = ±80, depth 7 mm, thread 6 mm. InnerMountHoles: x = ±80,
  y = 0 and ±80, depth 11 mm, thread 9 mm.
- ScraperScrewPattern: y = ±30.17 and ±90.5 (pitch 60.33 mm, `scraper_screw_edge` 3.5 mm),
  z = 7, Ø2.5 tap drill, 8.5 mm deep from the scraper step (x 96 to 104.5).
- Wiper pocket from x = 99 (6 mm from the end face), 4.5 mm deep.

</details>
