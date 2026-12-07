# 2026-12-07 — Rail pins in the CAD: reference shoulder, pin lands, guide A turned

**Role(s):** cad, engineering, simulation

## Outcome

- **The base has the THK needle roller layout (layout B).** The two tabs are gone. The rail away
  from the cables (guide A, y = 36 mm) is now the reference rail. It rests against a 3 mm shoulder
  on its wall side, along the full pocket. Pins sit on its inner side. The cable-side rail
  (guide B, y = 174 mm) has pins on both sides.
- **21 pins and 21 screws.** One DIN 7 pin (Ø3 × 8 mm) and one ISO 10642 M4 × 10 12.9 screw at
  each rail screw (x = 40 to 400 mm, 60 mm pitch). The screws sit in 3.5 mm high lands. Each hole
  is one standard FreeCAD Hole: M4 tapped, 90° countersink Ø9.16 mm. The cone runs straight up to
  the land top, with no cylinder, so the countersink can be milled.
- **The head loads the pin first.** The countersink is 0.1 mm deeper than the head at its working
  height. The head can only seat after the pin is loaded.
- **M4 everywhere, not M5.** With M5 the countersink would cut 1.4 mm into the base wall beside
  the second rail, under the scale tape.
- **New pin calculation with M4 and the 8 mm pin:** about 273 N per pin at 0.75 N·m. The screw is
  at 14 % of yield. The pin starts to dent the 7075 floor at 0.83 N·m, so the design torque is
  0.75 N·m.
- **The DIN 7 pin dents.** It is not hardened. With an estimated strength (not confirmed), it
  yields on the rail at 0.22 N·m. A hardened ISO 8734 pin of the same size would stay at about
  50 %. This needs a decision.
- **Guide A is turned 180°** (rail and both blocks), as asked. See the open questions: the E2
  units of guide A now point out of the carriage ends.
- **All joints are hidden** in the stage assembly and in the roller assembly.

## What changed

- Base (`cad/parts/base/`): tabs removed from `Sketch001`; new features `RailShoulder`,
  `RailLands`, `RailPinHoles` and `RailPinHolePattern`. Every size comes from the base `Params`
  sheet (new `rail_*` rows in `cad/params/default.csv`). The frames are relabelled:
  `IF_reference_rail_mount` (y = 36, now on the last hole and turned 180°) and
  `IF_second_rail_mount` (y = 174). New frames `IF_rail_pin_<row>` and `IF_rail_screw_<row>`.
- Parts library (`modules/stoq`, own pull request): ISO 2338 pin 3 m6 × 8 and ISO 10642
  M4 × 10 12.9 screw, as our own models.
- Calculation (`simulation/cases/eccentric-insert-preload`): pin length 8 mm, M4, 0.75 N·m, and a
  new check for the pin itself.
- System model: `RailMountInterface_v2`, `RailPinRowInterface_v1`, `RailPinPushInterface_v1`.
- BOM: MEC-017 rail pin, MEC-018 rail pin screw.
- Stage assembly: 21 pins and 21 screws, each fixed to the new base frames with a hidden joint.
  Guide A rail and blocks E002 and E003 turned. `BlockMountInterface_v2` says where the E2 units
  point now.

![Section at the first rail screw (x = 40 mm), seen from the +x end: guide A on the left with the shoulder on the wall side and the pin on the inner side; guide B on the right with pins on both sides](images/2026-12-07-22.png)

## Checked in the CAD

| Check | Result |
| --- | --- |
| Pin touches the rail flat | distance 0 mm, all three rows |
| Pin stands on the floor | z = 10 mm (floor), pin top 13 mm |
| Head cone touches the pin | distance 0 mm |
| Gap head to countersink | 0.071 mm (δ = 0.1 mm × sin 45°) |
| Head top under the blocks | 0.5 mm (head 13.5 mm, blocks from 14 mm) |
| Overlap with rails, blocks, stators, carriage | none |
| Rail A against the shoulder, at x 11 to 429 mm | yes |

Not checked: a finite element check of the pin contact.

## Open questions

- **Pin material.** DIN 7 pins are not hardened. In the calculation they dent on the rail at
  0.22 N·m, far below the 0.75 N·m design torque. A hardened ISO 8734 pin (same Ø3 × 8 mm) would
  avoid this. The strength of the DIN 7 pin is an estimate and is not confirmed.
- **Travel.** With guide A turned, the E2 units of its blocks stick out 13.5 mm past the carriage
  ends. The travel before a collision drops from about 118 mm to 105 mm at the −x end (block on
  the end wall) and from 112 mm to 107 mm at the +x end.
- **Reference sides.** On each rail the two blocks face opposite ways, so their reference sides
  are on opposite sides of the rail. This was true before the turn too. The block model has no
  reference mark, so this could not be checked in the CAD. Check it against the HIWIN catalogue.

## Next steps

- Decide the pin (DIN 7 or hardened ISO 8734) and update the BOM row.
- Decide the travel loss, or turn the E2 units on the guide A blocks.
- Check the reference sides of the blocks with the HIWIN catalogue.
- Use `rail_land_corner_r` (r = 3 mm) on the inside corners where the lands meet the wall.
