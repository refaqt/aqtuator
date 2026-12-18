# 2026-12-16 — Compact stage: carriage-top is located at one end, with two pull screws

**Role(s):** engineering, cad

## What happened

Before this change, only six vertical M4 screws held carriage-top on carriage-bottom. Nothing set
its position along the travel (X) or sideways (Y). Under large loads it could slip by a few
micrometres. Niels Bosmans drew a new design (sketch of 2026-12-16). It is now in the model:

- **X reference at the −X end.** Two M4 x 25 cap screws (ISO 4762) go along X through the −X end
  wall of carriage-top. Each one screws 8 mm into the end face of one carriage-bottom strip. It
  pulls the strip against the pocket end wall of carriage-top.
- **45° face on the +Y side.** The +Y strip has a 45° face (4 mm leg, full strip height) at its −X
  inner corner. carriage-top has the matching face. The pull of the +Y screw on this face pulls
  carriage-top toward −Y.
- **Y reference on the −Y strip.** The −Y pocket wall of carriage-top presses on the inner face of
  the −Y strip. Over its +X half the wall is set back 0.1 mm (relief), so it touches at the −X end.
- **Free at the +X end.** Both strips have a 0.1 mm gap to the +X end wall. The +Y strip is 0.1 mm
  narrower (10.9 mm) where carriage-top reaches it, so there is a 0.1 mm side gap on +Y.
- The other three 45° noses, their relief slots and the old relief arcs are gone.
- The six vertical joint holes moved inward: the pitch is now 66 mm (was 74.1 mm), in both parts.
  Niels chose this. With 74.1 mm the pull screw thread would have met the outer vertical hole.

![](images/2026-12-16-01.png)

carriage-top seen from below. The 45° face is at the lower left. The vertical holes are at 66 mm
pitch.

Measured in the assembly (all as designed): −X ends 0.0 mm, +X ends 0.1 mm, 45° faces in one
plane, −Y contact 0.0 mm and relief 0.1 mm, +Y side gap 0.1 mm. carriage-top and carriage-bottom
do not overlap. carriage-top is still at z 40.5 to 60 mm.

## Decisions

- Cap screws, not set screws. No Misumi parts. Nothing new in the parts library (stoq): it has no
  ISO 4762 M4 model. The BOM has a new row MEC-023 without a stoq part, and the two screws are not
  drawn in the assembly. Property class 12.9 is a first choice; it must be confirmed.
- New parameters in `default.csv`: `joint_end_gap`, `joint_side_gap`, `joint_strip_l`,
  `joint_chamfer_l`, `joint_hole_pitch`, `joint_hole_y`, `joint_pull_inset`, `joint_pull_screw_l`,
  `joint_pull_thread`.
- The interface is now `CarriageJointInterface_v2` in `compact-stage.sysml`.

## Open Questions

- **Which face carries the load on the +Y strip?** Niels chose that both the end face and the
  45° face of the +Y strip touch. With real tolerances only one of them takes the load first. If the
  end face touches first, the 45° face gets no load and nothing pulls carriage-top toward −Y. This
  needs a tolerance check, or a small gap at the +Y end face.
- **Thin walls.** The counterbore of each pull screw is 1.0 mm from the side face of carriage-top
  and 1.5 mm from its underside. The tap drill of the +Y pull screw is 0.35 mm from the 45° face.
  Between the tip of each tap drill and the outer vertical hole there is 2.35 mm.
- **Pocket corners.** The side pocket corners are sharp for now. Niels will draw "mickey-mouse"
  corners later. The corner check was left out on purpose until then.
- The six vertical joint screws (M4 x 12) have no BOM row. Check whether they are missing.

Update of 2026-12-17: the load question and the pocket corners are settled in
[2026-12-17_carriage-joint-45-face-and-corner-reliefs.md](2026-12-17_carriage-joint-45-face-and-corner-reliefs.md).
Only the 45° face touches at the +Y strip, the end flat has a gap, and the corners have reliefs.

## Next Steps

- Niels draws the pocket corners. Then adjust the model so all checks pass.
- Decide the tolerance question above.

<details>
<summary>Checks and model details</summary>

- `doqs check` passes. The fingerprints of carriage-bottom, carriage-top and the compact-stage
  assembly were written again from the saved files.
- `validate_assembly.py`: the compact-stage assembly solves. All 111 joints resolve, solve()
  returns 0, and the FreeCAD window marks no joint as redundant or conflicting. The roller assembly
  solves too. Correction of 2026-12-17: this entry first said that solve() returned −1, here and
  at commit 961e6cc. A new check on 2026-12-17 with FreeCAD 26.3 gave 0 every time: five runs on
  this change, one on 961e6cc, and one with a window. The −1 could not be repeated, and its cause
  is not known.
- Three cooling-block screw joints pointed at hole edges of carriage-bottom by number. After the new
  features they broke. They now point at the edges with the same centre and radius (Edge992,
  Edge994, Edge727).
- Collision check: carriage-top and carriage-bottom overlap the forcer, the read head and the two
  cable clamps by the same volumes as on main. These are not new.
- carriage-bottom: `Sketch012`/`Pocket003` (one 45° face), `StripSideGap` (0.1 mm),
  `PullThreadSketch`/`PullThreadHoles` (M4, 8 mm thread, 9 mm drill), `Sketch032` pitch.
- carriage-top: `Sketch002` redrawn, `Sketch003`/`Pocket002` deleted, `Sketch004` reattached to
  the XY plane, `PullScrewSketch`/`PullScrewHoles` (counterbore 8 mm diameter, 8 mm deep).

</details>
