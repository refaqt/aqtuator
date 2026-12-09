# 2026-12-09 — Millable ends of the rail shoulder and the outer land in the base

**Role(s):** cad

## Outcome

- **The base of the compact stage can now be milled at the rail ends.** The shoulder and the
  outer land ran from end wall to end wall (log of 2026-12-08). At each of the four cavity corners
  they met the R6 corner relief of the cavity with a sharp 90° inside corner, 3.5 mm high. No end
  mill can cut that. Niels found it and fixed it by hand. His fix is now inside the existing
  sketches, with no new features.
- **The R6 corner reliefs are filled up to the top of the shoulder and the land** (z = 13.5 mm).
  Above that height the relief stays as it was.
- **The reference shoulder has an R4 notch at each end.** It is not a fillet: the 418 mm THK rail
  ends 1 mm from the end wall and must touch the shoulder up to its end.
- **The outer land on the pin side has an R4 fillet in the floor corner at each end.** An 8 mm end
  mill cuts both the notch and the fillet.
- **The check finds no sharp inside vertical corner in the base.** Every sketch is fully
  constrained. The new sizes are linked to parameters.
- **The geometry is the same as Niels' hand fix** (less than 0.003 mm³ difference at each
  corner), but the floor and the top are one face each. His version had zero-area faces and
  floor faces that did not merge, so it showed extra edges.

![Reference shoulder end at x = 10 mm, seen from the top: the filled relief and the R4 notch.](images/2026-12-09-1.png)

![Outer land end at x = 10 mm, seen from the top: the filled relief and the R4 floor fillet.](images/2026-12-09-2.png)

## Why the hand fix showed extra edges and "Up to face" failed

FreeCAD 26.3 (build 20261203) on the older files is not the cause. The base was already saved by
26.3. The hand sketches closed their outline with external geometry: edges of the R6 relief taken
from the top of the base. There, the relief meets the ramp of the strip pocket, so those edges
are B-spline curves, not circles. Projected into the sketch they are only close to the real R6
cylinder. The new pad then touched the cylinder almost, but not exactly. That left zero-area
faces, so Refine could not merge the floor faces, and "Up to face" stopped with "Resulting fused
extrusion is null". A plain rectangle padded "Up to face" to the same shoulder top works in 26.3.

Rule: draw an arc that must follow an existing wall as a true arc in the sketch, and link its
radius to the parameter. Do not take it from external geometry.

## What changed

- Parameters (`modules/compact-stage/cad/params/default.csv`): new `rail_end_corner_r` = 4 mm
  and `cavity_relief_r` = 6 mm. Both are in the base `Params` sheet too.
- `Sketch` (cavity): the relief radius is now named `cavity_relief_r` and linked to the parameter.
- `RailShoulderSketch`: one outline with the relief fill and the R4 notch at both ends.
- `RailLandSketch`: the outer land B outline has the relief fill and the R4 fillet at both ends.
- Niels' four hand features (`Sketch009`, `Pad`, `Sketch010`, `Pocket007`) are deleted. They were
  never saved to the repository.
- The compact-stage assembly solves without errors. No joint points at base faces by name, so it
  was not saved again.

<details>
<summary>Checks</summary>

- Corner check: vertical straight edges between two faces with a concave angle. Before: 4, at
  (10, 17), (10, 193), (430, 17), (430, 193), z 10 to 13.5 mm. After: 0.
- Base shape: valid, 347 faces, no face under 0.001 mm². Volume 1 436 761 mm³ (was 1 436 121).
- `validate_cad.py`: base ok after the new fingerprint. The 24 typed sizes it lists in the base
  are older; none is in the changed sketches.

</details>
