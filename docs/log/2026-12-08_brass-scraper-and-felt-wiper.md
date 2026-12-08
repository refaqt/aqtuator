# 2026-12-08 — Brass scraper and felt wiper: sketches and 3D CAD

**Role(s):** engineering, cad, simulation

## Goal

Niels Bosmans chose a brass scraper with a felt strip behind it, for each end of carriage-top. He
drew a bottom view and a side view by hand, and asked for dimensioned sketches before the 3D work.
See the [decision](../decisions/2026-12-08_felt-wiper-behind-the-brass-scraper.md).

![](images/2026-12-08-11.jpg)

*Figure 1. Sketch by Niels Bosmans: bottom view of carriage-top with the pocket and the roller
pockets.*

![](images/2026-12-08-12.jpg)

*Figure 2. Sketch by Niels Bosmans: side view with the brass scraper, the button-head screw, the
printed spacer and the felt.*

## Outcome

- **The design fits the CAD as it is.** No part touches another part.
- **Brass:** 2 × 188 × 10.3 mm, top corners R4. It sits 0.5 mm deep in a step in the end face and
  stands 1.5 mm outside.
  - The step goes up to z 51 and the brass top is at z 50.5. So the brass has 0.5 mm of play to be
    set 0.2 mm above the strip with a feeler gauge.
  - Four ISO 7380-1 M3 × 8 button-head screws, evenly spaced at 60.33 mm (y 14.5, 74.83, 135.17,
    195.5), go through round Ø3.8 holes.
  - Five evenly spaced screws do not fit: the middle one would be at y 105 and run into the M5
    cross-table hole.
- **Pocket:** 6 mm deep from the end face, ceiling 5 mm above the strip top, inside corners R4. The
  spacer is 5.6 mm wide in a 5.5 mm space, so the brass clamps it by 0.1 mm.
- **Felt:** MISUMI FELHA4, 4 mm polyamide felt with adhesive. With a 1.42 mm spacer it reaches
  0.5 mm below the strip top. Test spacers: 1.2, 1.4 and 1.6 mm. The felt is cut along the spacer
  after it is glued on; both have R4.2 back corners.
- **Roller pockets:** each one is opened into the new pocket with one straight cut (xr 6 to 10.17,
  y 21.5 to 47.5 and 162.5 to 188.5, z 40.5 to 45). Its edges line up with the roller pocket side
  walls. Without it, a wall of only 0.67 mm would stay.
- **M5 cross-table hole at y 105** stays as it is. Its drill point is 0.74 mm above the pocket
  ceiling.
- **Strip clamp:** a chamfer on the edge that faces the middle, over the full edge height. The
  felt then slides up onto the clamp at the end of travel without a step. The first sketch had
  2 mm along the travel; Niels Bosmans then asked for 45° (0.4 × 0.4 mm).

![](images/2026-12-08-13.png)

*Figure 3. Side sections: through a screw, through a top roller, through the middle M5 hole, and
the stack in detail.*

![](images/2026-12-08-14.png)

*Figure 4. Bottom view of carriage-top and front view of the brass, with the screw positions.*

![](images/2026-12-08-15.png)

*Figure 5. The felt over the strip ramp and the printed clamp at the end of travel.*

## The felt from MISUMI

From the MISUMI page "Felt plates / PES, PA, WO (PET) / adhesive layer", read on 2026-12-08:

| Property | FELH / FELHA (polyamide felt) |
| --- | --- |
| Density | 0.2 g/cm³ (0.27 at 1 mm) |
| Temperature | −50 to 250 °C |
| Thickness | 1, 4, 6 mm |
| Adhesive layer | 0.06 to 0.10 mm |
| Width × length | width 20–500 mm, length 200 mm in the selection used, ±2 mm up to 200 mm |
| Delivery | 8 working days |

The page gives no stiffness, no water uptake and no permanent set. These must be measured.

## Decisions Made

All by Niels Bosmans, on 2026-12-08:

- The 0.5 mm in the bottom view is the step for the brass.
- Felt: MISUMI FELHA4.
- 0.5 mm of play above the brass, to set it to the strip. Round Ø3.8 holes in the brass.
- Four evenly spaced screws (five would hit the M5 hole at y 105).
- All corner radii at least R4.
- The roller pockets are opened with one straight cut, without rounding.
- The M5 hole at y 105 is not shortened.
- A 45° chamfer on the strip clamp edge.

## 3D CAD

Niels Bosmans approved the parameter table on 2026-12-08. The design is now in FreeCAD:

- **Carriage-top**, at both ends: the step for the brass, the wiper pocket with the two straight
  openings into the roller pockets, and four tapped M3 holes. One end is drawn; a mirror makes the
  other. Every new size reads a row in `params/default.csv`, and every new sketch is fully
  constrained.
- **Three new parts**, each with a build script: the brass scraper (`end-scraper`), the printed
  spacer (`wiper-spacer`) and the felt (`wiper-felt`, drawn pressed by 0.5 mm).
- **Strip clamp:** the inner edge is now a 45° chamfer over the full edge height (0.4 × 0.4 mm).
- **Assembly:** two of each new part, each held by a fixed joint on a new carriage-top frame
  (`IF_wiper_start`, `IF_wiper_end`).
- **Checks in the assembly:** no new part overlaps carriage-top, the strip or the base. The brass
  is 0.198 to 0.200 mm above the strip. The felt touches the strip; where the strip rises a
  little near the rollers, the overlap is at most 0.004 mm.
- **BOM:** MEC-019 felt (MISUMI FELHA4) and MEC-020 screws (ISO 7380-1 M3 × 8, eight per stage).
- **System model:** a new interface `EndWiperInterface_v1` between carriage-top and the three
  parts at each end.

![](images/2026-12-08-16.png)

*Figure 6. Start end of carriage-top from above and outside: the brass scraper with its four
round holes, over the seal strip.*

![](images/2026-12-08-17.png)

*Figure 7. The same end from below: the felt under the strip line, with the pocket openings into
the roller pockets at each side.*

## Next Steps

- [x] Niels Bosmans reviewed the first sketch. His changes are in this entry.
- [x] Add the chamfer to the strip clamp in its CAD model.
- [x] Build the brass, the spacer, the pocket and the step in FreeCAD, with sizes in
  `params/default.csv` and the interfaces in `architecture/compact-stage.sysml`.
- [ ] Find the MISUMI order code for the FELHA4 sheet size (not confirmed yet).
- [ ] Order FELHA4 and print the three spacers. Measure friction and strip push-down over the
  open slot, dry and with coolant.

<details>
<summary>Method and files</summary>

- New case `modules/compact-stage/simulation/cases/end-wiper-fit/`. It reads the CAD files with
  cadquery-ocp and builds the new parts in memory. No CAD file is changed.
- Results: `modules/compact-stage/simulation/results/end-wiper-fit/summary.md`.
- The carriage end face is at x 113.67 mm in the assembly today. The top rollers are at xr 12.17.
- Screw size values (ISO 7380-1 M3: head Ø5.7, height 1.65) are from the ISO table, not from a
  supplier data sheet.
- Mistake rules checked: the reading of the sketches was confirmed before any calculation; every
  inside pocket corner has at least R4; felt values only from the MISUMI page.
- 3D CAD: carriage-top, the strip clamp and the assembly were changed in the open FreeCAD window
  and saved there; their fingerprints were written in the window too. The three new parts are
  built headless by `cad/parts/<part>/build_model.py`. New carriage-top features: `WiperPocket`,
  `ScraperStep`, `ScraperScrewHole`, `ScraperScrewPattern` (row of four, mirrored) and
  `WiperMirror`. The openings take their width and end from the roller lip slot (`Sketch009`).
- The brass scraper's hole row is a LinearPattern on a sketch in the YZ plane. The doqs check
  reports its Placement as "typed" (120°). FreeCAD sets that Placement itself; it is not a size.
- The part scaffold labels the Part container after the folder (`end-scraper`), but `part(doc)`
  in `cad_build` looks for the document name (`end_scraper`). The build scripts pass the label
  themselves.

</details>
