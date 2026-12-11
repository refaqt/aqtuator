# 2026-12-11 — Angled lube fittings that point to the cable exits

**Role(s):** mechanical engineering, purchasing

## What changed

- **Each guide block has an angled push-in fitting again.** The straight Indunorm
  Schmieranschluss-M5-G is replaced by the angled (90°) **Schmieranschluss-M5-W**, on top of our
  own lube elbow. BOM row MEC-021 is now this fitting (four pieces).
- **All four tubes point to the cable exits.** The tube leaves each fitting towards +Y: the side
  face of carriage-bottom where the motor cable, the read head cable and the cooling hoses leave.
- **The top of each 4 mm tube is 3 mm under the top face of carriage-bottom**, as Niels Bosmans
  asked. The tube centre is at z = 46.5 mm; the top face of carriage-bottom is at z = 51.5 mm.
- **The lube elbow is 3 mm taller to reach that height.** Its top face, which is the seat of the
  fitting, is now 7 mm above the nipple axis instead of 4 mm. The body is 11 mm high and goes up
  3 mm past the block top, into carriage-bottom. A second 2 mm bore leads the grease from the M5
  hole down to the bore on the nipple axis.
- **The height is computed, not typed.** It follows from the plate height above the blocks
  (17.5 mm), the 3 mm depth, the tube diameter and the fitting height. Every value is in
  `cad/params/default.csv` with its source.
- **The M5-W model is new in STOQ** (`indunorm/angled-push-in-lube-fitting`), drawn from the
  Indunorm catalogue, page 12. In the drawing, H (13.5 mm) runs from the thread end to the tube
  axis. So the tube axis is 10 mm above the seat face.
- The system model has two new port definitions for the angled fitting: `LubeFittingPortInterface_v2`
  and `LubeTubeInterface_v2`. The STEP file, the fingerprint, `okh.toml` and the README follow.

![One guide block with its QZ lubricator, the taller lube elbow and the angled fitting. The tube points to +Y.](images/2026-12-11-8.png)

![Section through the fitting axis of one block, seen from the front. Carriage-bottom (light blue) is cut on the fitting axis. The tube centre is near the top of the plate.](images/2026-12-11-9.png)

![All four guide blocks with their elbows and fittings. All tubes point the same way, to the cable side.](images/2026-12-11-10.png)

## Why it matters

The tubes can now run inside carriage-bottom, close under its top face, to the side where the
cables already leave. Nothing sticks up into carriage-top.

## What you need to do

- **Change carriage-bottom.** It needs a pocket for each elbow and fitting, and a channel for each
  tube to the side face. Carriage-bottom is not changed yet, on purpose, so the overlaps show the
  room that is needed.
- **Route the tubes of the far rail around the near fittings.** A straight tube from each fitting on
  rail a (y = 36 mm) to the side face runs into the fitting on rail b at the same x. Those two tubes
  need a jog in their channel. The tubes from rail b are 19.5 mm long to the side face.
- **Mind the top of the release ring.** With the tube top 3 mm deep, the release ring of the
  fitting reaches z = 51.38 mm: only 0.12 mm under the top face of carriage-bottom. The ring size is
  an estimate from the drawing. Measure a real fitting before the pocket is milled.
- Ask Indunorm whether the bent body turns on the hex after the fitting is screwed in, and what
  pressure the fitting holds.

## How it was checked

- In the solved assembly, on all four blocks: the fitting seat is at z = 36.5 mm, the thread points
  down, and the tube points to +Y. The tube centre is at z = 46.5 mm and the tube top at
  z = 48.5 mm: 3.0 mm under the top face of carriage-bottom.
- Overlaps, per block: the elbow overlaps carriage-bottom by 464 to 495 mm³ and the fitting by 351
  to 967 mm³. Carriage-bottom is not changed yet. The elbow overlaps its block by 90 mm³: this is
  the THK grease nipple, still drawn in the THK block model, as before. The fitting thread overlaps
  the elbow by 20 mm³: the 5 mm thread is drawn in the 4.2 mm tap drill hole.
- The grease path in the elbow is open from the pin tip to the M5 hole. The grease path in the
  fitting is open from the thread end to the tube hole.
- `bash doqs.sh check`: all gates pass.

<details>
<summary>Technical notes</summary>

- Source: Indunorm Zubehör catalogue 2014, page 12 ("Schmieranschluss für Kunststoffschlauch
  winkelig"), read from a copy of catalogue pages 6 to 13 that Niels Bosmans sent on 2026-12-11.
  The copy is not in the repository: the catalogue is fetch-only.
- New parameters: `carriage_block_seat_z` (10 mm, from carriage-bottom Sketch020 and Pocket009),
  `lube_body_below`, `lube_fit_h`, `lube_fit_axis_h`, `lube_tube_d`, `lube_tube_top_depth`,
  `lube_seat_h`. `lube_top_gap` is gone: the elbow top is no longer under the block top.
  `lube_seat_h = carriage_top_z - carriage_block_seat_z + lube_axis_depth - lube_tube_top_depth -
  lube_tube_d / 2 - lube_fit_axis_h` = 27.5 - 10 + 4.5 - 3 - 2 - 10 = 7 mm.
- Assembly: the four links `lube_fitting_<tag>` now point to
  `stoq:indunorm/angled-push-in-lube-fitting#Schmieranschluss-M5-W`. The Fixed joints keep their
  frames; each joint has a 90° or 270° turn about Z in Offset2 so the tube points to +Y. Saved in
  FreeCAD 26.3 with a window on a virtual screen (Xvfb), so the file keeps its view data.
- STEP exported from the assembly with the hidden objects left out, as `doqs export` does.
  `doqs export` itself stops on this assembly, because the assembly has no Params sheet.
- In the fingerprint, besides the elbows and the fittings, the bounding boxes of the four dampers
  and two O-rings changed by up to 1 mm, with the same volumes and centres. This is how FreeCAD
  measures round shapes, not a move.
- `modules/stoq` moves to the stoq branch `claude/indunorm-angled-lube-fitting`. That branch must
  be merged in stoq first.

</details>
