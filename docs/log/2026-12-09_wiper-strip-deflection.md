# 2026-12-09 — Wiper and seal strip model: push-down across the width of the stage

**Role(s):** engineering, simulation, software

## Outcome

- **A new model calculates how far a wiper pushes the seal strip down**, across the full width of
  the compact stage. The inputs are the wiper material and cross-section, and the strip material,
  thickness and pull. The case is
  `modules/compact-stage/simulation/cases/strip-seal-design/legacy/wiper-strip-deflection/`.
- **The four default wipers all stay within the 0.1 mm limit** of the decision of 2026-12-08.
  The strip is 301 stainless steel, 0.25 mm, 270 N.

  | Wiper | Largest push-down | Wiper force | Touches the strip |
  | --- | --- | --- | --- |
  | Felt 4 × 4 mm, soft end of the range, 0.5 mm press-in | 0.001 mm | 0.6 N | from y 182 mm to the edge |
  | Felt 4 × 4 mm, firm end of the range, 0.5 mm press-in | 0.008 mm | 3.6 N | from y 182 mm to the edge |
  | Hennig HEMW B1, 0.5 mm press-in | 0.017 mm (extrapolated) | 6.3 N | from y 182 mm to the edge |
  | Hennig HEMW B1, 1.0 mm press-in | 0.080 mm (extrapolated) | 20.5 N | from y 171 mm to the edge |

- **The bigger finding is the sag before any wiper.** At the wiper line the strip already hangs
  1.23 mm below the base top in the middle of the slot. The rollers hold the strip edges down
  up to roller 1. The middle takes a shorter path up into the carriage, so it has length to spare
  and sags. A wiper set 0.5 mm below the nominal strip top therefore touches only near the two
  slot edges. In the middle, the gap under the brass scraper is about 1.7 mm, not 0.2 mm.
  Chips can pass there.
- **Gravity is not in the model.** A hand estimate gives 0.2 to 0.9 mm of extra sag across the
  slot. It makes the gap in the middle larger still.
- **The Hennig lip numbers are extrapolated.** When the strip slides against the direction of
  the lip, the lip model jams at 0.125 mm press-in. The push-down beyond that uses a straight
  line from the last points. The page and the summary flag this.
- **A local page runs the model.** Start it with
  `python modules/compact-stage/simulation/cases/strip-seal-design/legacy/wiper-strip-deflection/app.py`. It opens
  `http://127.0.0.1:8765` and only works on that PC. A new wiper on a known strip takes a few
  minutes. A new strip thickness, pull or material takes about 12 minutes the first time; after
  that it comes from the cache.

## How the model works

1. **The wiper section** (2D, CalculiX): a flat face presses into the section, then slides both
   ways with friction. This gives the line force against the press-in.
2. **The strip** (3D shells, CalculiX): the strip is pulled, laid into the carriage by the two
   real top rollers and the carriage faces, and then its edges are let go onto the magnet strips.
   Unit loads at points under the wiper give the response of the strip.
3. **The coupling** (Python): the wiper curve is solved against the strip response. A new wiper
   needs no new strip run.

## Checks

- Felt section against width × table stress: ratio 0.990.
- Rubber lip at small press-in against the cantilever formula 3EI/L³: ratio 1.000.
- Fast route against one full non-linear run (HEMW B1, 1.0 mm): ratio 0.922. The fast route
  gives 8 % more push-down, so it is on the safe side. The plan aimed at 5 %.
- Strip mesh halved, and 600 mm of strip in front instead of 300 mm: the push-down changes by
  less than 3 %, and the sag before the wiper by less than 0.5 %.

## Not confirmed

- The felt stiffness (a range from wool felt data, not the MISUMI FELHA4). Measure it.
- The HEMW B1 lip shape (read from a drawing not to scale) and the NBR hardness (70 Shore A
  assumed).
- The friction coefficients (felt 0.3, NBR 0.8) and the magnet pull (0.005 N/mm²).

## Next Steps

- Measure the felt stiffness and the real strip height across the slot on the stage.
- Decide whether the brass scraper and the wiper should follow the sag in the middle, or whether
  the strip must be held flatter there.
- Ask Hennig for the HEMW B1 drawing to scale and the NBR hardness.

## Related

- Mistake note: [CalculiX contact model of the seal strip: traps that cost runs](../mistakes/2026-12-09_calculix-contact-model-traps.md)
- Earlier log: [Soft wiper behind the brass scraper](2026-12-08_wiper-behind-the-brass-scraper.md)
