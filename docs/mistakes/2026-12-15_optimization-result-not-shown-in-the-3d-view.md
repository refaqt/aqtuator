# 2026-12-15 — After an optimization the 3D view showed an old picture, and drew a held strip edge above the base

## What happened

On 2026-12-15 the seal strip tool started to hold the strip edge on the magnet strips, and to
give the pull the magnets must give for it. Niels Bosmans then ran an optimization on his PC. The
3D view still showed a strip edge that seemed to lift off the magnets, and he found no number for
the magnet pull.

Two faults together:

1. **The page did not show the result of the optimization.** When the search was done, the page
   only filled the comparison table. The checks, the tiles (with the magnet pull), the 3D view and
   the charts kept the picture from before the search. That picture was often the simplified
   model, which was built without the edge hold. The table had no row for the magnet pull.
2. **The 3D view drew a held edge above the base.** The view draws the strip at true scale along
   the roller line and makes the height compared with that line larger (18 to 31 times). In
   front of the carriage the strip on the roller line dips up to about 0.6 mm into the open
   slot. So a strip edge that lay on the base, 0.6 mm above that line, was drawn 10 mm or more
   above the base. Even a correct full-model result looked as if the edge lifted.

## Why it went wrong

The log of 2026-12-15 checked the hold with numbers (`checks.hold()`: the edge lifts 0.003 mm).
Nobody looked at the page after an optimization, and nobody checked where the 3D view draws a
point that the model holds still. The magnet pull was added to the result of Calculate, not to
the result of the optimization.

## Prevention rule

**When a page action gives a new design, show the full result of that design in every figure,
or say on each figure which design it shows. In a view that draws heights larger, check that a
point the model holds still is drawn where it is held.** In `strip-seal-design`: after a new
result, run the page once in a browser (Calculate and Optimization), and check that the held
edge lies on the magenta magnet lines in the 3D view.

## Related

- [`strip-seal-design/app.py`](../../modules/compact-stage/simulation/cases/strip-seal-design/app.py): the optimization now ends with the full strip run of the optimised design
- [`strip-seal-design/web/view3d.js`](../../modules/compact-stage/simulation/cases/strip-seal-design/web/view3d.js): the reference line of the view
- [Log of 2026-12-15: the page shows the edge hold](../log/2026-12-15_strip-seal-page-shows-the-edge-hold.md)
- [Mistake of 2026-12-15: two figures with a different zero](2026-12-15_two-figures-with-different-zero.md)
