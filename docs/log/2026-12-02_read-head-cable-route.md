# 2026-12-02 — Read head cable route through carriage-bottom, for the RSF and the Lamotion head

**Role(s):** cad, engineering

## Goal

The read head moved to the other side of the carriage earlier today. Its cable had no route yet
from the head to the cable clamp at the side face. Niels Bosmans drew a rough route. We made it
parametric and sized it so the RSF cable and the Lamotion cable both fit.

## Short answer

- **The cable now has a full route.** It leaves the head and runs in a slot under the carriage,
  turning towards the cable column. It goes up the column, beside the motor cable, and runs along
  a slot in the top face to the clamp at the side face.
- **Slot under the carriage:** 5.2 mm wide (the 4.6 mm Lamotion cable plus 0.3 mm on each side)
  and 12.05 mm deep. The bend is 11 mm on the cable centre line, so it keeps to the 8 mm smallest
  bend of the RSF cable.
- **Wider at the head:** over the first 5 mm the slot is 6.5 mm wide. The two cables leave the
  head 1.1 mm apart, and the RSF cable has a 5 mm strain relief sleeve. Both fit with 0.3 mm of
  room on each side.
- **Top slot:** it runs from the wall of the motor cable slot to the side face (48.75 mm), so the
  read head cable does not cross the motor cable. The clamp is still 10 mm long.
- **Not confirmed:** the smallest bend radius of a fixed Lamotion cable. The data sheet gives
  45 mm next to "10 000 000" (cycles), so 45 mm is probably for a moving cable. Ask Lamotion.

## Work Done

- **Parameters** in `modules/compact-stage/cad/params/default.csv` and the `Params` sheet of
  carriage-bottom. Each has a source or a formula:

  | Parameter | Value | Where it comes from |
  | --- | --- | --- |
  | `read_head_cable_d_max` | 4.6 mm | Lamotion cable (stoq parts row, data sheet V1.44) |
  | `rsf_cable_exit_d` | 5 mm | RSF strain relief sleeve, measured on the RSF STEP model |
  | `rsf_cable_back`, `rsf_cable_drop` | 5.9 mm, 6.75 mm | RSF cable centre from the screw axis and from the mounting face (model) |
  | `lamotion_cable_back`, `lamotion_cable_drop` | 4.8 mm, 10.1 mm | The same for the Lamotion cable (model) |
  | `read_head_slot_gap` | 0.3 mm | Design: room on each side of a cable |
  | `read_head_cable_bend_min_r` | 8 mm | RSF, fixed cable (stoq parts row, RSF mounting instructions) |
  | `read_head_mouth_l` | 5 mm | Design: the wide part at the head |
  | `read_head_cable_slot_w` | 5.2 mm | Formula |
  | `read_head_mouth_w` | 6.5 mm | Formula |
  | `read_head_slot_l` | 48.75 mm | Formula: from the motor cable slot wall to the side face |

- **`cable_clamp_l` is back to 10 mm.** In the draft it was set to 50 mm to make the top slot
  longer. That would also have made both clamps 50 mm long. The top slot now has its own length,
  `read_head_slot_l`.
- **carriage-bottom:** the draft slot (`Sketch043`, `Pocket029`) is replaced by two pockets from
  the underside, `ReadHeadCableSlot` and `ReadHeadCableMouth`. Their sketches sit on the XY plane,
  not on a face, so a later feature cannot break them. Both sketches are fully constrained, and
  every size is a formula of `Params` or of the read head pocket. `ReadHeadClampSlotSketch` now
  takes its length from `read_head_slot_l`.
- **Assembly:** the new pockets renamed hole edges of carriage-bottom. The three cooling block
  screw joints pointed at the old names. They now point at the edges with the same centre and
  radius (2.95 mm). After the repair the solver ran without errors, no part moved, and all 17
  screws are still in the file.
- **Architecture:** the cable clamp interface is now version 3. It describes the whole route.
- Fingerprints and the STEP file are written again. The STEP file has 100 solids, as before. Its
  volume is 2 526 mm³ smaller, the material the new slots remove.

### Checks

| Check | Result |
| --- | --- |
| Head, sleeve and the first 5 mm of cable against carriage-bottom, RSF (in the assembly) | 0 mm³ overlap |
| The same for the Lamotion head, placed on the same screw holes | 0 mm³ overlap |
| Room for the RSF sleeve and the Lamotion cable in the wide part | 0.3 mm on each side |
| Thinnest wall next to the new slots | 5.3 mm (wide part to the step face) |
| Wall to the guide block pocket / up to the cooling block pocket | 9.4 mm / 10.45 mm |
| Bend under the carriage, cable centre line | 11 mm (smallest allowed: 8 mm) |
| Sketches with free degrees, sizes without a formula, in the new features | none |

## Open Questions

- What is the smallest bend radius of a fixed Lamotion cable? Until Lamotion answers, it is
  "not confirmed".
- The turn up the cable column is not modelled. It is a hand estimate only. The free part of the
  column beside the motor cable is 9 mm wide (x 156.25 to 165.25). The cable rises about 16 mm,
  from under the carriage to the top slot. That gives two bends of about 8 mm. That is the
  smallest the RSF allows, and only if the cable lies low in the slot under the carriage.

## Next Steps

1. Ask Lamotion for the fixed-cable bend radius of the ABS head.
2. Check the turn in the cable column with a real cable, or model the cable path.
3. For a Lamotion head, make a cable clamp for the 4.6 mm cable. The present clamp groove fits the
   3.7 mm RSF cable.

<details>
<summary>Technical notes</summary>

- Cable exit positions in the carriage frame. RSF: x = 182.0, z = 9.25. The sleeve runs from
  y = 82 (head end) to y = 80 and is Ø 4.7 to 5.0 mm. Lamotion: x = 183.1, z = 5.9, Ø 4.6 to
  4.7 mm. Measured on `AK-MC15-B-0.5M-SUBD15.FCStd` (in the assembly) and on
  `AL32B050-30MUL.FCStd` (stoq). The Lamotion head was placed with its `IF_mount_side` on the hole
  axis (187.9, 101, 16): rotation 90° about Z, offset (190.9, 100, 7.75).
- The model cable stubs run straight (RSF) or curve sideways (Lamotion) past the bend, into the
  slot wall: 77 mm³ and 86 mm³. A real cable follows the slot, so these overlaps do not count.
  Up to y = 76 (the end of the wide part), the overlap is 0.
- Slot depth: `Pocket015.Length - rsf_cable_drop + rsf_cable_exit_d / 2 + read_head_slot_gap`
  = 12.05 mm. The Lamotion cable sits lower: its top is at 8.5 mm with the gap.
- Bend radius on the centre line = read head pocket end (y = 81) − `read_head_cable_y` (70).
  Slot end: half circle centred on the wall of the motor cable slot plus half the slot width
  (x = 158.85). The space it reaches into was already empty (the cable column).
- Edge names of the cooling screw holes: Edge960, Edge962, Edge898 before; Edge987, Edge989,
  Edge922 now (radius 2.95 mm, centres (128, 89.5, 20.3), (140, 89.5, 20.3), (198, 100.5, 16.8)).
- STEP export: the 57 visible parts of the assembly. The seal strip is exported as its visible
  shape. Its link also carries a hidden helper solid, which made 101 solids in a first try.
- FreeCAD 1.1.4. carriage-bottom was edited in the open window through the MCP server. The
  assembly repair, the fingerprints and the STEP file were done headless (`FreeCADCmd`) after
  FreeCAD was closed. In the open window the assembly joints could not recompute: their view
  providers had not loaded (`'int' object has no attribute 'redrawJointPlacements'`).
- The headless save left out `GuiDocument.xml`, so the assembly opened with every part hidden.
  It was copied back from the file before the save, and the assembly was checked in FreeCAD with
  a window: all 57 parts visible. See
  [the mistake note](../mistakes/2026-12-02_headless-save-hid-every-part.md).
- Mistake rules checked: [new pocket broke edge joints](../mistakes/2026-12-02_new-pocket-broke-edge-joints.md)
  (found and repaired), [milled pocket with sharp corners](../mistakes/2026-11-09_milled-pocket-with-sharp-corners.md)
  (slot ends are half circles, the inside walls are arcs), [raw shape](../mistakes/2026-11-09_cooling-block-built-as-a-raw-shape.md)
  (PartDesign pockets only), [assembly flipped](../mistakes/2026-12-02_assembly-solved-to-a-flipped-position.md)
  (no frame changed, no part moved).

</details>
