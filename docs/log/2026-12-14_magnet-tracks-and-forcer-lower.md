# 2026-12-14 — Compact stage: magnet tracks and forcer 3 mm lower

**Role(s):** engineering, cad

## What happened

The linear motor of the compact stage now sits 3 mm lower. The air gap between forcer and magnet
tracks stays 0.7 mm. This gives the seal strip more room on the slopes of carriage-bottom.

- **Base.** One pocket, 3 mm deep, round both MK2-180 magnet tracks: 0.5 mm room at the sides,
  2.5 mm at the ends, R4 corners. The magnet tracks now stand on z 7 (was 10).
- **Carriage-bottom.**
  - The underside between the rails is 3 mm lower (z 21 in the assembly, was 24), with 0.5 mm
    room to the rails. Beside the guide blocks it goes flush to the inner block-pocket walls.
  - The forcer face is at z 17 (was 20). The forcer pocket, the cooling channel and the forcer
    screw holes move down with it. The cooling block and its pocket stay.
  - The underside cable slot moves down and is now 8.4 mm wide (was 9 mm). The top cable slot,
    the dip and the cable clamp stay.
  - The two seal-strip slopes are 3 mm lower, with the same angle (19.44°). Their top edge moves
    from 34 to 42.5 mm from the carriage end. Rollers 2 and 3 stay where they are.
  - New: the inner wall of each guide-block pocket is set back 0.5 mm below the top 5.5 mm. THK
    allows a shoulder of at most 5.5 mm for SSR15X (catalogue 515-3E, page A1-543, H2). The old
    wall touched the block over 10 mm.
- **Carriage-top** does not change. Its slope now follows the roller position, not the
  carriage-bottom slope.
- All new sizes are parameters in `modules/compact-stage/cad/params/default.csv`.

![](images/2026-12-14-01.png)
The base with the new magnet-track pocket.

![](images/2026-12-14-02.png)
Carriage-bottom seen from below: the lower floor between the rails and the forcer pocket.

### Checks

- No overlap between carriage-bottom and base, rails, guide blocks, lubrication units, magnet
  tracks, rail pins or the seal strip. Smallest gaps: 0.5 mm to the rails and to the base,
  0.4 mm to the lubrication units (same as before), 4.4 mm to the magnet tracks.
- Forcer to magnet tracks: 0.7 mm, as before.
- Seal strip to carriage-bottom on the slopes: the closest point was 0.28 mm at one end and
  0 mm at the other end (the strip touched the slope). Now 0.88 mm and 0.77 mm, both at the top
  edge of the slope. The strip shape in the model is the old one: the strip study was not run
  again.
- The forcer model overlaps carriage-bottom by 1105 mm³ near the carriage end. The old model had
  the same overlap (1267 mm³): it is the straight cable of the supplier model in the cable slot.

### Thin walls

- Between the underside cable slot and the new block-shoulder relief: 1.09 mm, after the slot was
  made narrower (see Decisions). Before this change, the wall from this slot to the block pocket
  was about 1.3 mm.
- Above each roller 2/3 pin, the wall that holds the pin in place is now 0.65 mm (accepted in
  the plan).

## Decisions

Answers from Niels Bosmans, 2026-12-14:

- Slopes: parallel, 3 mm down.
- Magnet pocket: one pocket round both magnet tracks.
- Floor: the whole floor between the rails goes down, 0.5 mm from the rails.
- Cable: only the underside slot moves.
- Block shoulder: relief below 5.5 mm, 0.5 mm deep. Niels Bosmans first asked for 0.2 mm, then
  kept 0.5 mm, because THK allows the resin layer of the block to stick out 0.3 mm (catalogue
  515-3E, A1-543, note D).
- Underside cable slot: 8.4 mm wide (was 9 mm): the 8.3 mm MK21 cable (parameter `motor_cable_d`)
  plus 0.05 mm on each side. Niels Bosmans measured 8.1 mm over the first 30 mm and 7.4 mm after
  that; the slot keeps room for 8.3 mm, because that value has not been checked against the data
  sheet.
- Cooling-block screws: all three are now M2.5 x 8 (BOM row MEC-014, quantity 3; row MEC-013 is
  gone). The two in the wide part of the block engage 2.8 mm of thread (with M2.5 x 6 it was
  0.8 mm). The block is only 4.9 mm thick there, so its 4 mm thread cannot be deeper.
- Material: the base, carriage-bottom and carriage-top are EN AW-7075 aluminium
  ([decision](../decisions/2026-12-14_7075-for-base-and-carriage.md)).

Interfaces in `modules/compact-stage/architecture/compact-stage.sysml`: stator mount v2, guide
block mount v4, and a note on the forcer mount.

## Open Questions

- The M5 stator screws now have 6.5 mm of thread in the base (pocket floor at z 7). The screws
  are not in the BOM yet; they will be added later.
- The MK21 cable diameter: the parameter says 8.3 mm, the measured cable is 8.1 mm. The data sheet
  text does not give it. If 8.1 mm is confirmed, the slot can be 8.2 mm.

## Next Steps

These results are now out of date and need a new run: the strip study (`strip-seal-design`), the
end-stop crash (`end-stop-crash`: force point and band updated, mass +0.051 kg not yet),
carriage-bottom deflection, and forcer cooling. The old strip-fit script
`strip-seal-design/legacy/strip-seal-fit/stator_thread.py` still uses the old floor height.
Niels Bosmans: these runs will be done later. The deflection case still uses a 6061-T6 material
card as a stand-in.

<details>
<summary>Other notes</summary>

- The model has an old measurement object "Distance" in carriage-bottom.FCStd that no longer
  finds its faces. It was not made in this change and was left as it is.
- The stored fingerprint of carriage-top did not match its model before this change (405794 mm³
  against 405812.6 mm³).

</details>
