# 2026-12-18 — Compact stage: carriage-top follows the shorter strips; M4 x 30 pull screws

**Role(s):** engineering, cad

## What happened

This follows the entry of the same morning,
[carriage-top is preloaded by three pull screws](2026-12-18_carriage-top-preloaded-by-three-pull-screws.md).

Niels Bosmans changed carriage-bottom:

- **Shorter strips.** The through notch at each strip end now cuts the strip back further, so an
  R4 round joins the slope and the strip. Before, the slope met the strip in a sharp edge that is
  hard to make. Each strip is now about 149.3 mm long (y 15.33 to 164.67 mm; was 160 mm).
- **Narrower strips.** Each side strip is 0.1 mm narrower: 10.9 mm (was 11 mm). The outer face
  stays where it was.
- **Deeper counterbore.** The counterbore of the pull screws in carriage-top is 6 mm deep (was
  4.4 mm).

After this, carriage-top no longer fitted the strips: there were gaps of about 5.4 mm at the strip
ends, and the pull screw threads started in air.

Then the model was changed to follow:

- **carriage-top follows the strips.** The side pockets of carriage-top (Sketch002) now take the
  strip length from carriage-bottom. Pocket end walls, 45° faces and pocket walls keep 0.1 mm to
  the strips. The three 45° contact faces touch; the +X/+Y face keeps its 0.2 mm set-back. The
  corner reliefs and the set-back pocket follow by themselves.
- **Threads follow the strip ends.** The three M4 pull screw threads in carriage-bottom now start
  at the new strip ends.
- **Vertical holes.** The vertical M4 joint holes moved inward: pitch 62 mm (was 68 mm; 56 mm
  for a short time), in both parts. Their row also moved 0.05 mm outward, to stay in the middle of the narrower strip.
  The pull screws are standard ISO 4762 M4 x 30. The head sits 2 mm below the end face of
  carriage-top, 5.7 mm of the screw goes into a 7 mm thread (tap drill 8 mm), and the tip stays
  1.3 mm short of the thread end. An M4 x 35 in a 12 mm thread would give 10.7 mm; Niels chose
  the M4 x 30 and accepts the 5.7 mm.
- **Read head kept in place.** The narrower strips also moved the lower body step face of
  carriage-bottom 0.1 mm outward (x = 191.1 mm, was 191 mm), because the step is measured from the
  strip. The read head holes, the inner walls of the read head pocket and the read head cable slot
  followed it, by 0.1 mm towards the scale. They are now measured from a fixed reference plane at
  x = 191 mm (new parameter `readhead_face_from_edge`), so they are back where they were. The
  pocket stays open to the step face.
- **Deeper read head pocket.** The read head pocket is 0.3 mm deeper (20.3 mm from the reference
  plane, was 20 mm), so the Lamotion head is free over its whole gap range.

Checked in the model:

- **Only the three 45° faces locate carriage-top in X and Y.** Moving carriage-top 0.02 mm in
  +X, −X, +Y or −Y makes it overlap carriage-bottom only at the 45° faces that should block that
  direction. Every other side face keeps at least 0.1 mm, including the four small side faces at
  y = ±93 mm that touched before. The parts do not overlap.
- **Material.** At least 1 mm of material around every pull screw thread, every vertical hole and
  every counterbore. 2.05 mm between each tap drill tip and the nearest vertical hole. At least
  1 mm of solid material behind the deeper read head pocket wall.
- **Read heads.** The read head holes are at x = 187.9 mm again (Ø 3.6 mm, so the head can move
  0.3 mm each way). Both heads reach their gap to the scale: at the hole centre the gap is
  0.65 mm, and the play gives 0.35 to 0.95 mm. RSF (0.55 mm) is free over the whole range.
  Lamotion (0.8 ± 0.15 mm) is now free over the whole range too, up to a gap of about 1.05 mm.
  Before the deeper pocket, its square corners touched the R4 corners of the pocket from a gap of
  about 0.8 mm. The cables of both head models are straight and run into
  the carriage beyond the pocket; the real cables bend into the slot.
- The lower body step face now keeps 0.45 mm to the scale tape (was 0.55 mm). Niels keeps it.
- The clearance path and the counterbore of each pull screw in carriage-top are free.
- **Model tree.** Each Body shows only its Tip; frames are hidden and inside the Part.
- **Assembly.** In a fresh FreeCAD 26.3 session all 111 joints resolve, the assembly solves, and
  no joint is redundant. The cooling-block screw joints follow the renumbered edges (now Edge1015,
  Edge1017 and Edge491).

## Decisions

- Vertical hole pitch 62 mm and M4 x 30 pull screws with 5.7 mm engagement in a 7 mm thread
  (Niels Bosmans).
- The read head holes and pocket walls do not follow the strips (Niels Bosmans: the read head
  screws should not move).
- Read head pocket 0.3 mm deeper for the Lamotion head (Niels Bosmans).
- The lower body step face stays at x = 191.1 mm, 0.45 mm from the scale tape (Niels Bosmans).
- `CarriageJointInterface_v4` changed in place, not as a new v5: v4 exists only on this branch.

## Open Questions

- Property class 12.9 for the pull screws is still a first choice.
- The six vertical joint screws (M4 x 12) still have no BOM row.

## Next Steps

1. Niels checks the model in FreeCAD.
2. Remove the `joint_*` parameters of the dropped joint of 2026-12-16 and 2026-12-17 (for example
   `joint_face_angle`, `joint_end_flat`) if they stay unused.

<details>
<summary>Files and model features</summary>

- carriage-top Sketch002: constraints `pocket_l`, `face_inner_x` and `face_reach` now come from
  carriage-bottom Sketch011 (strip ends) and the parameters `joint_end_gap`, `joint_side_gap` and
  `joint_face_leg`. Sketch004 `joint_hole_inset` = `joint_strip_w / 2`. Hole002 counterbore from
  `joint_pull_cbore_d` and `joint_pull_cbore_depth`; Hole003 follows Hole002.
- carriage-bottom: Pad001 (strip width) = `joint_strip_w`; Sketch012 `face_leg` =
  `joint_face_leg`; PullThreadSketch and PullThreadSketchMY now attach at the strip ends of
  Sketch011. Sketch031 `readhead_hole_x` and Sketch026 `readhead_pocket_w` now use
  `readhead_face_from_edge` instead of the notch width.
- Parameters (mm): `joint_hole_pitch` 62, `readhead_pocket_w` 20.3, `joint_pull_thread` 7, `joint_pull_drill_depth` 8,
  `joint_pull_screw_l` 30, `joint_pull_hole_depth` 31, `joint_strip_l` 149.33, `joint_hole_y`
  98.55; new `joint_face_leg` 4, `joint_pocket_w` 11, `joint_strip_w` 10.9,
  `joint_pull_cbore_d` 8, `joint_pull_cbore_depth` 6, `readhead_face_from_edge` 17.
- BOM: MEC-023 Carriage Pull Screw is now ISO 4762 M4 x 30.

</details>
