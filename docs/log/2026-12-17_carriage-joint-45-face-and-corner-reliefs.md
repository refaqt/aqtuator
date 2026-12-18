# 2026-12-17 — Compact stage: carriage joint with a wider 45° face, shorter strips and corner reliefs

**Role(s):** engineering, cad

## What happened

Niels Bosmans drew the next step of the carriage joint in FreeCAD, and corrected it twice by
sketch on the same day (three corrections in all). His rules: at the +Y / −X corner only the 45° face touches, every other
face there has a 0.1 mm gap, the pocket corners must be millable, and there must be no knife
edges. The model now follows the last version:

- **Shorter strips.** Each side strip of carriage-bottom is 146 mm long (was 160 mm,
  `joint_strip_l`). A through notch at each strip end cuts the strip 7 mm back, as Niels drew it.
  Its inside corner is a round into the slope: R 6 mm on −Y, R 6.1 mm on +Y. This replaces the
  relief slots of the first version. The pockets of carriage-top and both pull screws moved with
  the strip ends.
- **Wider 45° face.** The −X end of the +Y strip is one 45° face over the full strip height. At
  the outer side a 2 mm flat stays (`joint_end_flat`, was 1 mm), with 0.1 mm to carriage-top.
  carriage-top has the matching face. The two faces touch over 9.7 mm along the face and the full
  11 mm height.
- **No relief at the outer end of the 45° face.** carriage-top has the R 4 mm round that an 8 mm
  end mill leaves there (`joint_round_r`). The strip corner has a convex R 4 mm round, so the two clear. A sharp
  strip corner would collide with the milled round.
- **Corner reliefs in carriage-top.** The inside corners at both ends of the side pockets have
  reliefs of R 3.5 mm (`joint_relief_r`), so the sharp strip corners fit. Each circle passes
  through its sharp pocket corner: its centre is `joint_relief_r` x sin 45° from both walls, so
  this stays true when the radius changes. The reliefs were R 4 mm, and R 4.5 mm at the corner
  where the −Y strip touches in X and in Y. Niels asked for R 3.5 mm everywhere, to leave more
  of the −Y wall in contact for the Y preload.
- **The Y contact is small.** carriage-top touches the inner face of the −Y strip only in a
  triangle near the −X end: 6.4 mm long, at most 2.25 mm high, 7.2 mm² (4.4 mm² with the
  R 4.5 mm relief). The rest of that wall is removed by the 19.4° end ramp of carriage-top (the
  underside that follows the ramp of carriage-bottom) and by its cavity between the ramps.
- **One R 4 mm round into the 45° face.** On the +Y side at the −X end, the notch had a sharp
  corner where its round met the 45° face. Niels asked for an R 4 mm round there. Now one R 4 mm
  round runs from the notch wall (x 191) tangent into the 45° face.
- **Round on the wedge tip in carriage-top.** That R 4 mm round leaves slope material up to
  0.19 mm into the 0.1 mm side gap, where the tip of the carriage-top block behind the 45° face
  sits. The tip now has an R 0.5 mm round (`joint_wedge_tip_r`) and keeps 0.54 mm to it. The
  relief at the inner end of the 45° face is no longer needed and is gone. The top 45° face now
  starts 0.85 mm further out, so the contact is 9.7 mm instead of 10.8 mm.
- **Pull screws.** The −Y screw has 8 mm of thread from the strip end and a 15 mm deep
  counterbore. The +Y screw enters the strip through the 45° face, with 6 mm of thread from that
  face (`joint_pull_thread_45`), and a 16 mm deep counterbore. Both are still M4 x 25. The
  counterbores are deeper because the end block of carriage-top is 7 mm longer.
- **Vertical joint holes.** The pitch is now 58 mm (was 64 mm), in both parts. The tip of the +Y
  tap drill keeps 2.39 mm to the outer vertical hole, the −Y tip 3.38 mm.

![](images/2026-12-17-01.png)

carriage-top seen from below, +Y / −X corner. The 45° face runs from the pocket wall (relief at
its rounded tip) to the R 4 mm round at the end flat. The white circle is the +Y pull screw hole.

![](images/2026-12-17-02.png)

carriage-bottom seen from above, +Y / −X corner. Right: the +Y strip with the 45° face, the R 4 mm
round and the 2 mm flat; the small hole is the outer blind vertical joint hole. White: the through
notch, with one R 4 mm round from its wall into the 45° face. Left: a guide block screw hole with its counterbore.

Measured in the assembly:

| Place | Result |
| --- | --- |
| 45° faces at +Y / −X | touch, 9.7 mm along the face, 11 mm high |
| 2 mm flat at +Y / −X | 0.1 mm |
| Tip of the carriage-top block behind the 45° face, to the slope | 0.54 mm |
| −Y strip −X end (X reference) | touch |
| Both +X strip ends | 0.1 mm |
| Inner faces and −Y relief | 0.1 mm, from the sketch constraints (unchanged) |
| Y contact, −Y wall to −Y strip | 7.2 mm², a triangle 6.4 mm long and up to 2.25 mm high |
| Overlap of carriage-top and carriage-bottom | 0 mm³ |
| Tap drill tip to outer vertical hole | +Y 2.39 mm, −Y 3.38 mm |
| The assembly | solves (0), 111 joints resolve, none redundant, positions unchanged |

## Decisions

- **The strips are 146 mm, so each end is 7 mm shorter.** Niels drew about 7.3 mm; 7 mm is the
  round number. The strips stay symmetric about the carriage centre, so the +X ends have the same
  notch. The round in the notch is as wide as the slope beside the strip, so it is tangent to the
  notch wall.
- **A small round on the wedge tip, not a wider notch.** The notch wall cannot move outward: the
  roller pocket is 1 mm away at x 190. An R 4 mm round on the wedge tip would cut the contact to
  about 7 mm. R 0.5 mm keeps 0.1 mm with margin and costs 1.1 mm of contact.
- **The milled round at the outer end of the 45° face is modelled in both parts.** carriage-top
  gets the R 4 mm an 8 mm end mill leaves. The strip corner gets R 4 mm as well. This was shown to
  Niels as a sketch; a strip corner that stays sharp only fits a pocket corner of about R 0.34 mm.
- Parameters: `joint_strip_l` 146 mm, `joint_end_flat` 2 mm, `joint_hole_pitch` 58 mm, new
  `joint_relief_r` 3.5 mm (corner reliefs only), new `joint_round_r` 4 mm (the milled rounds at
  the 45° face and in the +Y notch), `joint_wedge_tip_r` 0.5 mm. `joint_relief_x_contact_r` is
  gone: one radius for all corner reliefs. `joint_slope_relief_l` is gone with the slots.
- The interface is `CarriageJointInterface_v3` in `compact-stage.sysml`, with the new values. The
  BOM row of the pull screws (MEC-023) has the new counterbore depths.

This closes two open points of the
[2026-12-16 entry](2026-12-16_carriage-top-located-at-one-end.md): only the 45° face carries the
load at the +Y strip, and the pocket corners are millable.

## Open Questions

- **6 mm of thread for the +Y pull screw.** Niels accepted this. It is shorter than the 8 mm
  (about 2 x d) of the −Y screw, and its first turn is a partial one on the 45° face. The pull
  force the joint needs is not yet known, so the thread is not checked against it.
- **Edges that stay.** At the pocket corners a 45° edge remains where the end block of
  carriage-top hangs below its sloped underside; at the +Y wedge tip this edge is now rounded
  R 0.5 mm in plan. The +Y thread enters the 45° face, so its edge
  varies from 45° to 135° around the hole. The R 3.5 mm reliefs cross the pocket walls at 45°.
- **Thin wall at the counterbores.** Each pull screw counterbore is 1.0 mm from the side face of
  carriage-top, and they are now 15 mm and 16 mm deep.
- **Y contact area.** The −Y wall holds the Y preload on 7.2 mm² only. With an unknown pull
  force the contact pressure is not checked. A larger contact needs a change to the end ramp or
  the cavity of carriage-top, not to the reliefs.
- The six vertical joint screws (M4 x 12) still have no BOM row.

## Next Steps

- Niels reviews the two corners in FreeCAD.
- Decide the pull force and check the 6 mm thread against it.

<details>
<summary>Model details</summary>

- carriage-top:
  - `Sketch002`: the pocket outline, fully constrained. The corner between the 45° face and the
    end flat has a tangent arc (`corner_r` = `joint_round_r`); the sharp corner stays as
    construction lines, so `end_flat` still measures the flat.
  - `Sketch002` also has the wedge tip round (`wedge_tip_r`) between the +Y pocket wall and the
    45° face.
  - `JointReliefSketch` / `JointReliefs`: three circles (the one at the inner end of the 45° face
    is gone). Their links to the `Sketch002` edges were lost twice when that sketch changed; they
    were made again, and each centre is measured from the circle centre to the pocket walls.
  - `PullScrewSketch` / `PullScrewHoles` is the +Y screw, `PullScrewSketchMY` /
    `PullScrewHoleMY` the −Y screw.
- carriage-bottom:
  - `Sketch011` / `Pocket002` redrawn: the four through notches at the strip ends, with their
    rounds, every size an expression. At +Y / −X the profile runs along the 45° face line to the
    end flat, so its R 4 mm round (`notch_r_py`) is tangent to that face. `notch_w` is kept, because `Sketch031` uses it.
  - `Sketch012` / `Pocket003`: the 45° face, the 2 mm flat, the 0.1 mm gap and the R 4 mm round
    (`corner_r`).
  - `SlopeReliefSketch` / `SlopeReliefs` (the slots) were removed. The Tip is `PullThreadHolePY`.
  - `Sketch009`, the strip profile, still has typed numbers (y 10 to 170). The notches cut the
    strips to length, so it does not set the strip length.
- The 45° angle in `Sketch002` and `Sketch012` lost its link to `joint_face_angle` when the
  rounds were added; the link was set again.
- Every changed sketch is fully constrained. Each body shows only its Tip. The parts and the
  assembly were saved in the FreeCAD window (FreeCAD 26.3), and the three fingerprints were
  written from the saved documents in that window.
- `validate_assembly.py` and `doqs.sh check --solve` pass.
- The STEP export of the assembly (`compact-stage.step`) was not made again.
- `cad_sync_params.sync_active()` stops with "Invalid cell specifier", because the Params sheet
  of each part holds only some of the aliases. The sheet values were set by hand.

</details>
