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

## Decisions

- Rotate by 180 degrees, not mirror. The user asked for this.
- Keep the read head cable clamp in the assembly. We reuse it. It moves to the side face at y = 70 mm,
  on the side where the cable leaves the head. Its slot is not drawn yet.

## Open Questions

- The assembly file (`cad/assemblies/compact-stage`) is not changed. Its parts library (`stoq`) was not
  available in this session, and a save without it would break the links. Someone with access must open it,
  check the joints Fixed_readhead and Fixed_scale, and place the read head cable clamp.
- Slot and route of the read head cable under and beside the carriage.
- The air gap of 0.55 mm and collisions must be checked in the full assembly.

## Next Steps

- Open the assembly with the parts library and recompute.
- Draw the slot for the cable clamp at the side face (y about 70 mm).
