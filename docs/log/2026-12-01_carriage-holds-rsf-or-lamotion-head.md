# 2026-12-01 — The bottom carriage holds the RSF or the Lamotion read head

**Role(s):** cad, engineering

## Goal

The bottom carriage could only hold the RSF AK MC 15 B read head. Niels Bosmans asked whether
larger screw holes, with some play, would let the same carriage also hold the Lamotion ABS read
head. Then the encoder can change without a new carriage.

## Short answer

- **Yes.** The two head screw holes moved 0.1 mm away from the tape, to 3.1 mm from the step
  face, and they are now Ø 3.6 mm instead of Ø 3.4 mm. Nothing else in the carriage changed.
- **Why 3.1 mm:** both heads have the same screw pattern (2 × M3, 26 mm apart, 1 mm off-centre,
  3 mm from the scanning face). Only the gap differs. The RSF head needs the holes at 3.0 mm, the
  Lamotion head at 3.2 mm. 3.1 mm is halfway.
- **Why Ø 3.6 mm (ISO 273 coarse for M3):** the head can move 0.3 mm each way. Each head reaches
  its own gap and still has 0.2 mm left to set it with the gap foil.

| Head | Gap asked by the maker | Gap you can set now |
| --- | --- | --- |
| RSF AK MC 15 B | 0.55 ± 0.25 mm | 0.35 … 0.95 mm |
| Lamotion ABS | 0.8 ± 0.15 mm | 0.40 … 1.00 mm |

- **The counterbore is now Ø 6.5 mm** (was Ø 5.0 mm, depth 3.4 mm stays). Ø 5.0 mm was smaller
  than the head of an ISO 4762 M3 screw (5.5 mm). Ø 6.5 mm takes the screw head also when it sits
  0.3 mm off-centre.
- **The head screws are now ISO 4762 M3 × 18** (were M3 × 16), for both heads. They give 9.9 mm of
  thread in the head. Lamotion asks at least 8 mm; M3 × 16 gave only 7.9 mm. Tighten to 0.8 Nm,
  inside both limits.
- **The stage still uses the RSF encoder.** The base, the tape and the assembly did not change.

## Work Done

- **Parameters:** four new rows in `modules/compact-stage/cad/params/default.csv`:
  `readhead_hole_inset` (3.1 mm), `readhead_hole_d` (3.6 mm), `readhead_cbore_d` (6.5 mm) and
  `readhead_cbore_depth` (3.4 mm). The carriage model now takes these sizes from its `Params`
  sheet, not from typed numbers.
- **Carriage model:** the holes, the counterbores and the head mounting frame `IF_readhead_mount`
  moved with the parameters. The frame is now 0.1 mm further from the tape.
- **Architecture:** the read head mount interface is now version 3. It names both heads, their
  data, the hole position and the play.
- **Bill of materials:** a new row `MEC-016` for the two head screws. The read head row `SW-002`
  names them.

### Checks

- Wall around the holes: at least 3.0 mm around the Ø 3.6 holes and at least 1.5 mm around the
  Ø 6.5 counterbores.
- The carriage volume went down by 110 mm³. That is what the larger holes and counterbores
  remove. No other feature changed.
- Room in the pocket, with a plain box of each head's size: the RSF head touches nothing over the
  full ± 0.3 mm. The Lamotion head touches nothing at its own gap of 0.8 mm and up to about
  0.85 mm. Pushed further from the tape, the corner of the box reaches into the rounded inside
  corner at the back of the pocket (0.02 mm³ at 0.90 mm, 0.17 mm³ at 1.00 mm). Set the Lamotion
  gap to 0.8 mm with the gap foil and this does not matter.

## Open Questions

- The Lamotion head was not checked against the guide rail and the base in this work, because
  its model was not available. The 19 November check found 1.0 mm to the second rail with the
  holes at 3.2 mm. At the far end of the new play the head can come 0.2 mm closer: about 0.8 mm.
  This is a calculation, not a model check.

## Next Steps

1. Open `compact-stage.FCStd` in FreeCAD, recompute, and save. The RSF head then follows the
   frame (0.1 mm). It could not be saved here: a headless save drops the Fasteners objects.
2. Before a Lamotion head goes in, the other steps of
   [the fit check of 19 November](2026-11-19_renishaw-and-lamotion-heads-fit-check.md) still
   apply: tape centre at 31.75 mm on the base, a 290 mm tape for full damper press, a cable clamp
   for the 4.6 mm cable with a 45 mm bend radius, and the encoder requirements on head size.

<details>
<summary>Technical notes</summary>

- Sources: Lamotion ABS datasheet V1.44, printed page 9 (holes 3 mm from the face, 26 mm pitch,
  M3 through holes with Ø 3.2 × 1 counterbores, screw at least 8 mm into the head, 0.7 … 0.9 Nm,
  gap 0.8 ± 0.15 mm, tape 0.2 + adhesive 0.2 mm). RSF AK MC 15 mounting instructions, pages 9 and
  10 (gap 0.55 ± 0.25 mm, at most 1.2 Nm, at least 4 mm of thread, tape 0.25 + adhesive 0.2 mm).
  The RSF hole-to-face distance (3 mm) is from RSF drawing D1158017-04, as read on 27 October; not
  read again here.
- Gaps: with the holes at 3.0 mm, the RSF gap was 0.55 mm and the Lamotion gap 0.6 mm (the
  Lamotion tape is 0.05 mm thinner). Each 0.1 mm of hole inset adds 0.1 mm of gap.
- `carriage-bottom.FCStd`: Params cells H47:I50 hold the four new aliases. `Sketch031` constraint
  `readhead_hole_inset` → `Params.readhead_hole_inset`. `Hole003` `Diameter`, `HoleCutDiameter`
  and `HoleCutDepth` → `Params.readhead_hole_d`, `readhead_cbore_d`, `readhead_cbore_depth`.
  Hole axes now (20.1, 66) and (20.1, 92); `IF_readhead_mount` at (20.1, 79, 16). The sketch is
  fully constrained.
- Edited and saved headless with FreeCAD 1.1.3 (`freecadcmd`), after a dry run on a scratch copy.
  No FreeCAD window ran. The part holds no Python (Fasteners) objects. Fingerprint written with
  `cad_fingerprint.write()` and the values of `cad/params-table.csv`. The bounding box top reads
  27.5006 mm instead of 27.5 mm; the dump before the edit showed the same in 1.1.3, so it is a
  rounding difference between FreeCAD versions.
- Pocket check: boxes of 36 × 13.5 × 14.8 mm (RSF) and 36 × 16.5 × 18.4 mm (Lamotion), hanging from
  the pocket ceiling at z = 16, centred on the pocket (y = 80), face at the hole axis − 3 mm, for
  shifts −0.3, 0 and +0.3 mm. `common().Volume` with the carriage solid.
- The head models are in the `refaqt/stoq` repository. This session could not fetch their files,
  so the assembly check of 19 November was not repeated.
- Mistake rules checked: [loop rate from a trade article](../mistakes/2026-09-29_loop-rate-from-a-trade-article.md)
  (every value read in the maker's document),
  [drive check used the old encoder](../mistakes/2026-11-04_drive-check-used-the-old-encoder.md)
  (searched for `M3 x 16` and the old hole values),
  [wrap crashed the open FreeCAD](../mistakes/2026-10-22_wrap-crashed-the-open-freecad.md)
  (no `doqs wrap`).

</details>
