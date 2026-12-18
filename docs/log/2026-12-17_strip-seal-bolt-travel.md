# 2026-12-17 — Seal strip tool: each preload bolt needs about 0.07 mm of travel for 270 N

**Role(s):** engineering, simulation, software

## What happened

Niels Bosmans asked what the tile "strip end drawn in by the carriage path" means, and how far the
preload bolts must move from 0 N to the set pull. The tool did not give that travel. It does now:
a new tile on the page and a line in the report.

**Result for the default design** (0.25 mm strip, 270 N): each bolt must move its strip end
**0.071 mm**, so 0.142 mm for both ends. One bolt gives 0.8 mm, so this is 9 % of its stroke:
about 10° of turn near mid-stroke.

| Pull | Each strip end drawn in, from the flat strip |
| --- | ---: |
| 0 N | 2.073 mm |
| 10 N | 2.070 mm |
| 100 N | 2.046 mm |
| 270 N | 2.002 mm |

### Draw-in and bolt travel are two different things

- **Draw-in, about 2 mm.** The rollers push the strip into an S-shaped path. That path is longer
  than a straight line, so the free strip ends slide towards the carriage. This happens when the
  strip is laid in, at almost no force (2.070 mm at 10 N already). It tells where the slot must
  be in the flat strip. The bolt does not give this travel.
- **Bolt travel, about 0.07 mm.** Once the strip lies in its path, the bolt pulls it tight. The
  strip only wraps a little tighter round the rollers and stretches a little (the stretch of the
  steel alone is about 0.007 mm).

The tile of the draw-in now says "from the flat strip (mostly when it is laid in)", so the two
numbers are not confused.

### How the tool calculates it

- **Full model (PC page, `run.py`).** After the strip is solved at the set pull, a copy is solved
  again at 0 N, from the solved shape. The bolt travel is the difference of the two draw-ins
  (`design.bolt_travel`). It takes about 15 to 40 s and runs with the preload bolt, not in the
  optimization.
- **Web page.** It cannot run the full model. It takes the draw-in along the pull axis of the
  stored runs, and goes on in a straight line below 70 N. Those runs are of an older design
  without the edge hold. They give 0.041 mm for the default design, so the tile says that this
  number is rough and that the PC page gives the right one.

## Checks

- The 0 N solve from the solved shape gives the same draw-in at 10 N as a solve from the flat
  strip (2.0701 mm both).
- The solved strip is not changed by the 0 N solve (the wiper model uses it afterwards).
- The page checks (`web/check_model.mjs`) pass, with two new ones: the travel is positive and
  inside the bolt stroke, and it grows with the pull.

## Open points

- **The pull is very sensitive to the travel:** about 4 N per µm at one end. The first pull dents
  the slot edge by about 0.04 mm at each end ([log](2026-12-14_seal-tool-eccentric-bolt.md)); that
  alone would lose about 150 N. Setting the bolts again after the first pull is needed.
- Friction of the strip on the base and the magnets is left out.
- Not measured on real parts.
