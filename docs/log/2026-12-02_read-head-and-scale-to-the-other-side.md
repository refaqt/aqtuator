# 2026-12-02 — Read head and scale moved to the other side of the stage

**Role(s):** engineering, cad

## What happened

When the stage is mounted on its side, grease from the rails can run onto the linear encoder scale.
We moved the encoder to the other side of the carriage, so the scale is no longer under the rails
in that position.

The head position turns 180 degrees about the vertical axis through the centre of carriage-bottom
(x = 104 mm, y = 90 mm). It is not a mirror. Numbers in the carriage frame:

| Item | Before | After |
| --- | --- | --- |
| Head pocket (bottom face) | x 17 to 37, y 61 to 99 mm | x 171 to 191, y 81 to 119 mm |
| Screw holes (M3, from the top) | (20.1, 66) and (20.1, 92) mm | (187.9, 88) and (187.9, 114) mm |
| Cable slot on the top face | y = 124 mm | removed |
| Cavity through the carriage | x 20 to 41, y 95 to 119 mm | removed |
| Motor cable exit at the side face | y = 114.5 mm | y = 124.5 mm |
| Scale on the base | wall at y = 17 mm, starts at x = 356 mm | wall at y = 193 mm, starts at x = 84 mm |

Checked on the model: both screw holes and counterbores cut only empty space of the new design, the
old pocket place is solid again, and all edited sketches have zero free degrees.

The screw at y = 114 mm fell inside the motor cable slot and its deeper part. So the motor cable
slot moved up by 10 mm (the bend centre and the exit). The deeper part of the slot is now shorter,
because the cooling block pocket crosses the bend earlier. It starts at y = 81 mm and ends 23
degrees round the bend, with about 5 degrees of margin on each side of the crossing. The wall between the screw
counterbore and the slot is 2.75 mm. The cooling block pocket does not touch either screw.

### Assembly checked (second session, same day)

The assembly was opened with the full parts library, recomputed and saved.

- **The joints solved to a flipped position at first.** The read head and the scale kept their old
  rotation. The scale then ran from x = 84 mm towards −X, out of the base. The read head sat across
  the wall. The FreeCAD solver only checks that the frame axes are at right angles, and a 180 degree
  flip also passes that check. We turned both parts 180 degrees about Z by hand, close to the right
  answer, and solved again. The frames now relate as in the old, working layout.
- **Head and scale, measured in the assembly:**

  | Check | Result | Limit |
  | --- | --- | --- |
  | Cable direction of the head | +X (towards the start of the base) | +X |
  | Air gap, head face to tape | 0.65 mm (the same as in the old layout) | 0.55 ± 0.25 mm |
  | Sideways offset of the sensor from the tape centre | 0.00 mm | ± 1 mm |
  | Tape | x 84 to 334 mm | |
  | Measuring length | x 93.2 to 323.2 mm | |
  | Sensor path between the damper contacts | x 97.2 to 319.2 mm, 4 mm to spare at each end | inside the measuring length |
  | Smallest distance from the head to the rail, guide block, magnet strip, base | 4.15, 6.45, 1.45, 1.10 mm | no contact |

- **One overlap is left:** the 15 mm cable stub of the head model goes into solid carriage material
  after the end of the pocket (y = 81 mm, x 179.5 to 184.5 mm, z 6.7 to 11.8 mm in the carriage
  frame). The head body itself fits its pocket. The cable route from the head is still open.
- With the carriage moved to both damper contacts, the head overlaps the sealing strip. This is
  not real: the strip model is fixed in the shape it has with the carriage in the middle. In the
  stage, the rollers lift the strip over the carriage wherever it is.
- **Read head cable clamp:** a slot for it is now in carriage-bottom, at the side face (x = 208 mm),
  y = 70 mm. It is 6 mm wide, 5 mm deep and 10 mm long, and it ends inside the carriage with a half
  circle, so a milling cutter can make it. Every size comes from `Params`. The slot cuts only solid
  material, and no other cavity is within 4 mm. The clamp sits in it without overlap. Carriage-top
  presses it with the planned 0.2 mm squeeze.
- **Motor cable clamp:** no rebuild needed. Its sizes did not change, only its frame (now
  y = 124.5 mm). It sits in its slot without overlap, with the same 0.2 mm squeeze.
- The new pocket renamed edges of carriage-bottom. Three cooling block screw joints point at hole
  edges by name, and they broke. We linked them again to the edges with the same circle centre and
  radius.
- The carriage now stands at x = 308.7 mm instead of 310 mm. Its place along the rails is free, and
  the solver moved it a little. This changes nothing in the design.
- Fingerprints and the STEP file are written again. The STEP file has 100 solids, as before. Its
  volume grew by 17 799 mm³, the change of carriage-bottom (the cable cavity filled in, minus the
  new clamp slot).

## Decisions

- Rotate by 180 degrees, not mirror. The user asked for this.
- Keep the read head cable clamp in the assembly. We reuse it. It moves to the side face at y = 70 mm,
  on the side where the cable leaves the head. Its slot is not drawn yet.

## Open Questions

- Route of the read head cable from the end of the head (carriage y = 81 mm) to the clamp slot at
  y = 70 mm. Until then, the cable stub of the head model overlaps carriage-bottom.

## Next Steps

- Draw the cable route from the head to the clamp slot, then check the head again for overlap.
