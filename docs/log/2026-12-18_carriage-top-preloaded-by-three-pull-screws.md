# 2026-12-18 — Compact stage: carriage-top is preloaded by three pull screws

**Role(s):** engineering, cad

## What happened

This branch went back to the carriage-top and carriage-bottom of commit 961e6cc (the state of
`main` when PR 274 was merged), with the compact-stage assembly of that commit. The joint of
2026-12-16 and 2026-12-17 (pull screws at one end only, one 45° face, 146 mm strips) is no longer
in the parts.

In that design each of the four strip ends of carriage-bottom has a 45° face at its inner corner,
and carriage-top has a matching face. All four touched, so carriage-top was held by four faces
where three are enough. Niels Bosmans changed it:

- **One face set back.** The +X/+Y 45° face of carriage-top is set back 0.2 mm. It no longer
  touches carriage-bottom. The other three (−X/+Y, −X/−Y, +X/−Y) still touch. Axes are those of
  carriage-top: X along the travel, towards the start of the carriage.
- **Three pull screws.** Niels added three counterbored holes for M4 x 25 cap screws (ISO 4762),
  along X through the end walls of carriage-top, near the three faces that touch: two at the −X
  end (one per strip) and one at the +X end in the −Y strip. Each axis is 5 mm from the side face
  and 5 mm above the carriage-top underside. Counterbore 8 mm, 4.4 mm deep; clearance hole 4.5 mm.
- **Threads in carriage-bottom.** Each strip end got a matching M4 thread, 6 mm long, with a tap
  drill 7 mm deep (PullThreadHoles and PullThreadHoleMY). Niels chose 6 mm thread.
- **Vertical joint holes moved.** The outer vertical M4 joint holes were 5.9 mm from the strip
  ends, right across the new thread axes. Niels chose to move them. Their pitch is now 68 mm (was
  74.1 mm), in both parts. The end holes are now 12 mm from the strip ends, and the tip of each
  tap drill keeps 2.39 mm to them.

**How to fit carriage-top:** the three pull screws preload carriage-top onto the three 45° faces.
Tighten the three bolts gently, in small steps, one after the other, until all three are tight.
Do not tighten one screw fully before the others.

All new sizes come from parameters in `cad/params/default.csv` (the `joint_*` rows), and every
new sketch is fully constrained.

Checked:

- carriage-bottom: there is at least 1 mm of material around each new thread and around each moved
  vertical hole. carriage-top: 1 mm of material around each moved counterbore.
- In the assembly, carriage-top and carriage-bottom do not overlap. Measured gaps: the three 45°
  faces 0.0 mm, the set-back face 0.2 mm, the flat strip ends 0.1 mm.
- The assembly in a fresh FreeCAD 26.3 session: all 111 joints resolve, it solves, and the FreeCAD
  window marks no joint as redundant. The new holes changed the numbers of three edges that the
  cooling-block screw joints use (now Edge1007, Edge1009 and Edge573). FreeCAD followed them, and
  the saved assembly uses the new numbers.
- `doqs check`: all gates pass.

## Decisions

- Pull screw thread 6 mm in carriage-bottom (Niels Bosmans).
- Vertical joint holes moved inward (Niels Bosmans). Pitch 68 mm, so 2.39 mm of material stays
  between each tap drill tip and the nearest vertical hole.

## Open Questions

The first two questions are answered later the same day, in [carriage-top follows the shorter strips](2026-12-18_carriage-joint-follows-shorter-strips.md).

- With the 4.4 mm counterbore, the head of an M4 x 25 seats 20.6 mm from the strip end. So only
  about 4.4 mm of the screw goes into the 6 mm thread. A deeper counterbore (about 6 mm) would use
  the whole thread. An M4 x 30 is too long for a 6 mm thread.
- Four small side faces also touch: the inner side faces of the strips at both ends (12.8 mm²
  each, x 61.7 to 70.2 mm, y ±93 mm). They come from the design of 961e6cc. Together with the
  three 45° faces they may hold carriage-top twice in Y. Check whether they should get a gap.
- With FreeCAD 1.1 the assembly check returns −1; with 26.3 it solves (see the log of
  2026-12-16). `doqs check --solve` takes FreeCAD 1.1 first on this computer.
- The six vertical joint screws (M4 x 12) still have no BOM row.

## Next Steps

1. Niels checks the model in FreeCAD and answers the open questions.
2. Remove the `joint_*` parameters of the dropped joint of 2026-12-16 and 2026-12-17 (for example
   `joint_strip_l`, `joint_face_angle`) if they stay unused.

<details>
<summary>Files and model features</summary>

- carriage-top: Sketch011 / Pocket008 (set-back face), Sketch012 / Hole002 and Sketch013 / Hole003
  (pull screw holes), Sketch004 (vertical holes, now bound to `joint_hole_pitch`).
- carriage-bottom: PullThreadSketch / PullThreadHoles (two threads at the y = 170 mm strip ends),
  PullThreadSketchMY / PullThreadHoleMY (one thread at the y = 10 mm end), Sketch032 (vertical
  holes, now bound to `joint_hole_pitch`).
- Interface: `CarriageJointInterface_v4` in `modules/compact-stage/architecture/compact-stage.sysml`.
- BOM: MEC-023 Carriage Pull Screw, now 3 pieces.
- New or changed parameters: `joint_hole_pitch` 68, `joint_pull_thread` 6, `joint_pull_inset` 5,
  `joint_pull_z` 5, `joint_pull_d` 4, `joint_pull_drill_depth` 7, `joint_pull_clear_d` 4.5,
  `joint_pull_hole_depth` 30, `joint_face_setback` 0.2 (all mm).

</details>
