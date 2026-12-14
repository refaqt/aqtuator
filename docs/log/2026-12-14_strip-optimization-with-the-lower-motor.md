# 2026-12-14 — Seal strip 0.25 mm with three rollers at carriage-top, on the carriage with the lower motor

**Role(s):** engineering, simulation

## Goal

Niels Bosmans changed carriage-bottom on 2026-12-14: the linear motor sits 3 mm lower, so the
seal-strip slopes of carriage-bottom are 3 mm lower too
([log](2026-12-14_magnet-tracks-and-forcer-lower.md)). He asked to put the new carriage into the
seal strip tool, with contact on both carriage halves, and to optimize again for a 0.25 mm strip
with the third roller in the middle at rollers 1 and 4.

## Outcome

- **Fatigue now passes for the 0.25 mm strip.** At the best design the fatigue value is 0.97
  (limit 1.0, margin of 1.1 included). With the old carriage it was 1.008 at the best design
  (log of 2026-12-12).
- **The strip still touches carriage-top.** It lies on the ceiling in the middle of the width,
  85 mm from the carriage end face (between rollers 2 and 3), with 13 N for the whole carriage.
  This failed in all 74 runs of the search.
- **The room to carriage-bottom is just at the limit:** 0.099 mm against 0.1 mm, at the top edge of
  the slope in the middle of the width. The lower slope gives the room that was missing before.
- **The preload hole in 3D fails more than before** (189 times the 0.2 % rule), because the pull is
  higher (198 N against 80 N). The search does not look at this check.

Best design found: **pull 198 N**, rollers 2 and 3 **3.88 mm towards the carriage middle** and
**0.50 mm down**.

| | Old carriage (2026-12-12) | New carriage (this run) |
| --- | --- | --- |
| Pull | 80 N | 198 N |
| Rollers 2/3 moved | −0.12 mm, 0 mm up | +3.88 mm, 0.50 mm down |
| Room to carriage-top | 0 mm (touches) | 0 mm (touches, 13 N) |
| Room to carriage-bottom | 0 mm (touches) | 0.099 mm |
| Fatigue with margin | 1.008 (fail) | 0.97 (pass) |
| Highest stress / yield | 0.35 | 0.32 |
| Load per bearing / C0r (NSK F692ZZ, 98 N) | 0.31 | 0.25 |
| Wiper push (firm felt) | 0.011 mm | 0.008 mm |

At the new design: 43 N per sleeve on each edge roller 1, 42 N on the middle roller, 49 N on
rollers 2. Highest stress 634 MPa, near the inner end of the sleeve of rollers 2.

## What changed in the tool

The strip model now draws both carriage faces as the CAD has them:

- **Carriage-bottom:** the slopes 3 mm lower, at the same angle (19.44°). The slope now reaches the
  top face only at x 57.5 mm from the carriage end face, just behind the pocket of rollers 2.
- **Carriage-top:** the slope ends at x 40.5 mm with a step straight up to the ceiling. The model
  ran the slope on to the ceiling before. In the CAD the slope length is the roller 2 place, so
  the step moves with rollers 2 and 3.
- **Pockets and holes in both faces** (cable slots, the cooling pocket, axle and screw holes), and
  the part of carriage-bottom under the strip edge, which the model left out before. A new script
  maps them from the CAD on a 0.5 mm grid. The strip only touches a face where it is there.

## Not confirmed

- **The CAD walls were not checked** for the moved pockets of rollers 2 and 3. Moved 3.88 mm
  inward, the pocket ends at x 60.9 mm, past the top edge of the new slope (x 57.5). The wall above
  each roller pin is 0.65 mm in the new CAD; the effect of 0.5 mm down on it is not checked.
- The room to carriage-bottom passes only to the rounding: 0.099 mm. A real pull must be held close
  to 198 N; the window was not searched.
- The web page still uses the grid built with the old carriage. Use the page on the PC.
- Fatigue data, magnet pull, sleeve edge, wiper data: as in the earlier runs. The steel strip is
  not measured yet.
- The cooling block counts as part of carriage-bottom: its top is 0.1 mm under the top face.

## Next Steps

1. Niels Bosmans chooses a way out for the room to carriage-top. The same three ways as on
   2026-12-12 and 2026-12-13 still apply: more room under the ceiling in the middle of the width, a
   middle roller at rollers 2 and 3 too, or let the strip slide on the ceiling on purpose.
2. If this design is kept: check the moved pockets of rollers 2 and 3 in the CAD.
3. The preload hole in 3D still fails. Look at it separately.
4. Build the grid of the web page again (about 2.5 hours).

<details>
<summary>Technical notes</summary>

- Results: `modules/compact-stage/simulation/results/strip-seal-design/lower-motor-middle-roller-t0.25/`.
  Tool version strip3d 1.3, grid 82 × 67; Gmsh 4.15.2, CalculiX 2.21. Run time 2968 s, 74 runs.
- Command, from the repository root:
  `DOQS_RESULTS_DIR=modules/compact-stage/simulation/results/strip-seal-design/lower-motor-middle-roller-t0.25 python3 -u modules/compact-stage/simulation/cases/strip-seal-design/run.py --optimize --set r1_middle=true --set t=0.25 --set gap_min=0.1 --range pull=-220,200`.
- Runs that fail each limit, over 74 runs: room top 74, room bottom 28, fatigue 8, stress 0,
  bearing 0.
- Geometry: `case.toml` `[settings.geometry]` (`x_end_face`, `top_slope_end_x`, `faces`,
  `bottom_y_max` now 199.5). Face map: `cad_faces.py` writes `cad_faces.json` from the assembly
  STEP (carriage-bottom, cooling block) and `carriage-top.FCStd`, because the STEP of 2026-12-14
  has no carriage-top and no base. Carriage-top is placed by its box in the assembly fingerprint.
  The face shapes are in `strip3d.top_surface` and `strip3d.bottom_surface`, used by the solver
  and by `design.strip_metrics`.
- The carriage-top slope end was measured at x 40.50 to 40.51 mm. It comes from the carriage-top
  sketch: `slope_l = carriage_bottom#Sketch013.roller_y`.
- Wiper: in CalculiX 2.21 the two sliding jobs stopped at a press-in of 0.625 mm (no convergence),
  as on 2026-12-13. The felt press is 0.5 mm, so the result is inside the solved range.
- Model checks: paper test agrees (+0.31 / −0.31 mm). Preload hole without yield against the
  Hertz formula: ratio 0.96.
- The first try was lost when the cloud container restarted; the run above started again from
  the CAD design.

</details>
