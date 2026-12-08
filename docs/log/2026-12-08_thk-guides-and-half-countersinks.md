# 2026-12-08 — THK SSR guides, lands from end wall to end wall, half countersinks

**Role(s):** cad, engineering, simulation

## Outcome

- **The compact stage now uses THK guides.** Both rails are THK SSR15X-418LY. The four blocks
  are THK SSR15XV1UU. They replace the HIWIN EGR15 rail and QEH15 block. The outer sizes are the
  same, so the carriage and the base keep their positions. Rails: x 11 to 429 mm. Blocks: top at
  z = 34 mm, as before.
- **All four grease nipples point to the carriage centre**, as Niels asked.
- **The lands and the shoulder are 3.5 mm high.** The magnets and the rails stay on the 0 mm
  floor. The two inner lands now run from end wall to end wall, like the outer land and the
  shoulder, so they can be milled. Inside corners have r = 3 mm.
- **Half countersinks.** The pin-side edge of each land lies on the screw axis. The pin-side half
  of each countersink is gone down to the floor. Nothing stops the screw head from moving
  towards the pin.
- **The THK shoulder limit is met.** THK allows a rail shoulder of at most 3.8 mm for SSR15X
  (catalogue 515-3E, page A1-543). We use 3.5 mm.
- **More room under the blocks.** The THK block underside is 4.5 mm above the floor (HIWIN:
  4 mm). The screw head top is now 1.0 mm under the blocks (was 0.5 mm).
- **The rail pin calculation still passes**, with one change: THK gives a lower rail screw
  torque in aluminium (2.06 N·m, page B1-103) than HIWIN (5 N·m). One rail screw then grips
  354 N instead of 858 N. The largest force difference between two pins on one rail is 235 N, so
  the rail still does not shift (ratio 0.67, must stay under 1). The pin force (273 N) and the
  design torque (0.75 N·m) do not change.

![Section through guide A at the first rail screw (x = 40 mm), seen from the +x end. The block is cut at x = 150 mm. The rail is cut through its screw hole. The land on the right ends at the screw axis, so only the far half of the countersink is left.](images/2026-12-08-01.png)

## Answer to Niels: is 3.5 mm needed for the countersink?

Not strictly. The countersink is 2.58 mm deep at the head's working height, so it also fits in a
3 mm land. With 3 mm the screw axis would move from 6.10 mm to about 6.60 mm from the rail side,
and the pin calculation and the fit checks would need to be done again. With 3.5 mm the existing
calculation stays valid, and the head top is still 1.0 mm under the THK blocks. So 3.5 mm is the
simpler choice, not a must.

## What changed

- Parameters (`modules/compact-stage/cad/params/default.csv`): `rail_shoulder_h` 3 → 3.5 mm.
  `rail_pin_groove_w` is now equal to `rail_pin_axis` (land edge on the screw axis).
  `rail_pin_groove_gap` and `rail_pin_land_end` are removed: nothing uses them now. Sources
  point to the THK catalogue.
- Base (`cad/parts/base/base.FCStd`): `RailLandSketch` has new inner land outlines, fully
  constrained and bound to `Params`. Saved in the FreeCAD window.
- Stage assembly: the six guide links now point to the THK models in stoq. The two guide A
  blocks are turned so their nipples point to the centre. STEP and fingerprints are new.
- Rail pin case (`simulation/cases/eccentric-insert-preload`): THK rail flat (0.85 to 4.38 mm),
  block gap 4.5 mm, rail screw torque 2.06 N·m. Re-run with `doqs sim run`.
- System model: `RailMountInterface_v3`, `BlockMountInterface_v3`, `RailPinRowInterface_v2`,
  `RailPinPushInterface_v2`.
- README bought parts, BOM note of MEC-018, render colours.
- `forcer-cooling-thermal/build_geometry.py` now stops with a clear message when it finds the
  THK parts. Its rail and block origins are still the HIWIN ones.

## Checked in the CAD

| Check | Result |
| --- | --- |
| Rails at the old place | x 11 to 429 mm, z 10 to 22.5 mm |
| Blocks at the old place | top at z = 34 mm, underside at 14.5 mm |
| Nipples | all four point to the carriage centre (x = 218.67 mm) |
| Pin touches the rail flat | distance 0 mm |
| Head cone touches the pin | distance 0 mm |
| Head top under the blocks | 1.0 mm (head 13.5 mm, blocks from 14.5 mm) |
| Countersinks | half cones, pin side open to the floor |
| Inside corners of the inner lands | r = 3 mm |
| Overlaps | none, apart from the THK model itself (see below) |
| `doqs check` | all gates passed |

## Open Questions

- **Block reference sides.** THK puts the block reference side opposite the THK logo, and the
  rail reference side has a line mark (page A1-553). With all nipples to the centre, one block
  on each rail faces the other way. THK can change the nipple side or the reference side if the
  order says so. This must be confirmed with THK before ordering.
- **Pin material** is still open: DIN 7 (not hardened) or ISO 8734 (hardened). See
  [2026-12-07](2026-12-07_rail-pins-in-the-cad.md).
- **Travel.** The blocks no longer stick out past the carriage ends. The end stop travel was not
  measured again.
- **The THK block model** overlaps the rail by about 3 mm³ along the ball grooves. This comes from
  the vendor model. It is not a design fault.
- **The set name** SSR15XV2UU+418LY for two blocks on one rail is not confirmed.

## Next Steps

- Run again with THK values: `end-stop-crash`, `forcer-cooling-thermal` (update its rail and
  block origins first) and `carriage-bottom-deflection`.
- Put the THK block screw values into the rail pin case. It still uses the HIWIN values for the
  block screws (5 N·m, 6 mm thread).
- Ask THK about the reference sides and the nipple sides for the order.
