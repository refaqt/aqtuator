# 2026-12-17 — Seal strip: the 0.15 mm design with rollers 2/3 at 0 mm, and a groove in carriage-bottom

**Role(s):** engineering, simulation, cad

## Outcome

- **The design to build next is the preset "0.15 mm - 170N - third roller 1/4 - R2/3 move up 0
  mm".** It is a 0.15 mm strip at 170 N. Rollers 2 and 3 are 6 mm further into the carriage, at
  their present height. Rollers 1 and 4 are 0.6 mm higher, and they have a third roller in the
  middle of the width.
- **It passes every limit but one: the room to carriage-bottom is 0.118 mm, and 0.2 mm is
  wanted.** The magnet limit passes too (0.88 of what the magnet strip gives).
- **A shallow groove in carriage-bottom fixes this** (Niels Bosmans,
  [decision](../decisions/2026-12-17_groove-in-carriage-bottom-for-strip-room.md)). The groove is
  0.5 mm deep and runs along the edge where the strip slope meets the top face, at both ends of
  the carriage. With it, the smallest room is 0.41 mm. That number comes from the strip shape of
  the model, not from a run of the tool on the new CAD.
- **The CAD is not changed yet.** This entry is the brief for that work: see "Next Steps".

## The design

Preset in `modules/compact-stage/simulation/cases/strip-seal-design/presets.json`. Design file
with every row and the results:
`modules/compact-stage/simulation/results/strip-seal-design/r2-level-t0.15/design.json`.

| Design input | Value | CAD now | What to change in the CAD |
| --- | --- | --- | --- |
| Strip thickness | 0.15 mm, steel 301 | 0.15 mm | nothing (`strip_t`) |
| Pull in the strip | 170 N | 270 N | `strip_pull` = 170 |
| Strip width | 185.6 mm | 185.6 mm | nothing |
| Roller diameter, sleeve length | 10 mm, 18.4 mm | the same | nothing |
| Rollers 1 and 4: axis from the carriage end face | 12.17 mm | 12.17 mm | nothing |
| Rollers 1 and 4: lowest point above the strip top (z 40) | 0.6 mm | 0 mm (axis z 45) | carriage-top: roller 1/4 axis to z 45.6 |
| Rollers 1 and 4: third roller in the middle | yes | yes (since 2026-12-14) | nothing |
| Underside of carriage-top, from the end face to rollers 1, above the strip top | 1.1 mm | 0.5 mm (z 40.5) | carriage-top: underside to z 41.1. It follows rollers 1 and 4 up |
| Rollers 2 and 3: axis from the end face of carriage-bottom | 40 mm (6 mm more) | 34 mm | `roller_bottom_y` = 40 |
| Rollers 2 and 3: height | top level with the top face of carriage-bottom (axis z 46.5) | the same | nothing |
| Rollers 2 and 3: third roller in the middle | no | no | nothing |
| Slope of carriage-top and carriage-bottom | 19.44° | 19.44° | nothing. The carriage-top slope ends at the roller 2 place, so its step moves 6 mm with `roller_bottom_y` |
| Groove in carriage-bottom | see below | none | new |

Heights are in the model frame: z 40 is the top of the flat strip, z 51.5 is the top face of
carriage-bottom.

Results of the 3D strip model (full grid, strip only):

| Limit | Value | Allowed | Result |
| --- | --- | --- | --- |
| Room to carriage-top | 0.324 mm | at least 0.2 mm | pass |
| Room to carriage-bottom, without the groove | 0.118 mm | at least 0.2 mm | fail |
| Room to carriage-bottom, with the groove below | 0.41 mm | at least 0.2 mm | pass (from the strip shape) |
| Highest stress / yield strength | 0.32 | at most 1 | pass |
| Fatigue, with a margin of 1.1 | 0.79 | at most 1 | pass |
| Load per roller bearing / static rating | 0.13 | at most 1 | pass |
| Magnet pull needed in front of the carriage / given | 0.88 | at most 1 | pass |
| Strip edge above the base under the carriage | 0.019 mm | at least 0 | pass |

Forces per roller sleeve: 20 N (rollers 1, 4), 14 N (middle roller of 1, 4), 26 N (rollers 2,
3). The strip does not touch carriage-top or carriage-bottom.

## Why the strip comes close to carriage-bottom

- The top of rollers 2 and 3 is level with the top face of carriage-bottom (z 51.5).
- The slope of carriage-bottom meets that top face 42.5 mm from its end face. That edge is only
  2.5 mm behind the axis of rollers 2 and 3.
- Rollers 2 and 3 hold the strip at its two edges only. In the middle of the width the strip hangs
  0.37 mm below the roller line, so it passes the edge with 0.118 mm of room.
- The room is under 0.2 mm only from 0.4 mm in front of the edge to 0.4 mm behind it, and out to
  37 mm on each side of the middle of the stage. Under 0.4 mm: from 1 mm in front of the edge to
  2.4 mm behind it, over the whole width.
- Raising rollers 2 and 3 adds room one for one: +0.08 mm gave 0.201 mm. Carriage-bottom stays
  where it is.

## The groove

In carriage-bottom, at both ends (both strip slopes):

- **Where:** along the edge where the strip slope (19.44°) meets the top face, 42.5 mm from the
  end face of carriage-bottom. In CAD parameters:
  `(carriage_top_z - strip_slope_end_z) / tan(strip_slope_deg)` = (27.5 − 12.5) / tan 19.44°.
- **Depth:** 0.5 mm below the top face (floor at part z 27.0).
- **Along the travel:** from where the slope meets the floor (41.1 mm from the end face) to 3 mm
  behind the edge (45.5 mm from the end face).
- **Across:** the full width of the strip slope opening (186 mm), open at both sides. Then the
  groove has no inside vertical corners, and an end mill can run straight through. It crosses
  the pockets of rollers 2 and 3.
- **Room to the strip with this groove:** at least 0.41 mm (on the slope, just in front of the
  floor). The strip shape does not change, because the strip does not touch carriage-bottom.

Other sizes, from the same strip shape:

| Depth | Groove ends behind the edge | Smallest room |
| --- | --- | --- |
| 0.2 mm | 2 mm | 0.217 mm |
| 0.3 mm | 2 mm | 0.275 mm |
| 0.4 mm | 2 mm | 0.312 mm |
| 0.5 mm | 3 mm | 0.410 mm |

Keep the depth at 0.25 mm or more. The face map of the tool (`cad_faces.py`) looks for material
0.25 mm inside each face. A shallower groove would not show in the tool.

## Not confirmed

- The room with the groove is worked out by hand from the strip shape of the model, not with the
  tool on the new CAD. The tool must confirm it after the CAD change (see "Next Steps").
- The grid of the model is about 0.7 mm along the travel near the edge.
- The wiper and the preload bolt were not run for this design here (strip only).
- The magnet pull (1.5 N/cm²) comes from Niels Bosmans. No data sheet is in the repository.
- The CAD was not checked for room at the new places: rollers 2 and 3 6 mm further in, rollers 1
  and 4 0.6 mm higher, the carriage-top underside 0.6 mm higher, and the groove over the cable
  slots or holes under the top face of carriage-bottom.

## Next Steps

For the agent or person who changes the CAD:

1. Read the design file named above. Set `strip_pull` and `roller_bottom_y` in
   `modules/compact-stage/cad/params/default.csv`. Move the roller 1/4 axis and the underside of
   carriage-top in front of rollers 1 as in the table.
2. Add the groove to carriage-bottom as a PartDesign pocket with a fully constrained sketch, at
   both ends. Add its sizes as new parameters (for example a depth of 0.5 mm and a length of 3 mm
   behind the edge), with this entry as the source. Use the skills `freecad` and `doqs-naming`.
3. Run the parameter sync in FreeCAD, and save only in FreeCAD with a window. Check the model tree
   and the joints, as `.agents-local/rules/repo.md` says.
4. Make the face map again:
   `freecadcmd modules/compact-stage/simulation/cases/strip-seal-design/cad_faces.py` (about
   10 minutes).
5. Run the tool on the preset, with the results in a separate folder so the stored default
   results stay:
   `python run.py --preset "0.15 mm - 170N - third roller 1/4 - R2/3 move up 0 mm" --strip-only`
   with `DOQS_RESULTS_DIR` set. The room to carriage-bottom must be at least 0.2 mm (expected
   about 0.4 mm).
6. Run `./doqs.sh pre-pr`.

<details>
<summary>Technical notes</summary>

- Tool: strip seal design tool version 1.6, `strip3d`, full grid. Each strip run takes about
  5 minutes on this PC.
- The point of least room: x 57.86 mm from the carriage end face (model frame; carriage-bottom
  starts at x 15), in the middle of the stage. The edge of carriage-bottom is at model x 57.5.
- Rollers 2/3 at +0.08 mm (the preset "0.15 mm - 170N - third roller 1/4"): room to
  carriage-bottom 0.2005 mm, to carriage-top 0.2365 mm, fatigue 0.796. Same place of least room.
- Groove sizes were tested by replacing the carriage-bottom face by
  `min(slope, 51.5 − depth)` up to the groove end, on the full-grid strip shape, only where the
  face map has a face and outside the roller 2 pockets.
- Files: `results/strip-seal-design/r2-level-t0.15/` holds `design.json`, `summary.md` and
  `outputs.json` of the strip-only run. `presets.json` and `web/presets.js` hold the two presets
  of 2026-12-17, saved on the PC page.

</details>
