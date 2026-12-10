# 2026-12-10 — The 3D strip model looked wrong because it showed one line only, and a model with full-width rollers was used for edge rollers

## What happened

Niels Bosmans tested the seal strip path with a sheet of paper. Across the width, the sheet made
a bump up between the two rollers 1 (and 4) and went down between the two rollers 2 (and 3). The
models seemed to say the opposite.

There was no sign error. Two things were wrong:

1. **The picture showed the wrong place.** The 3D model of the wiper case reported and drew the
   strip only on the wiper line, 7 to 11 mm in front of rollers 1. There the strip middle hangs
   1.2 mm low. On the roller lines, the same model had the middle 0.7 mm high at rollers 1 and
   0.1 mm low at rollers 2: the same as the paper test. Nobody saw this, because these lines were
   not written out.
2. **The side-view model has rollers as wide as the strip.** The real rollers are 18.4 mm sleeves
   at the two strip edges. A side-view model has no shape across the width at all. The roller
   places, the pull and the fatigue check of the design came from this model.

The 3D model also forced the strip flat at the carriage middle and had no gravity.

A third thing cost runs later: the first grid of the new strip solver was 2 mm near the rollers.
The strip then cut through the round roller between two grid points, and the force on roller 2
changed by 26 % with a finer grid. A band of fine cells around each roller fixed this.

## Why it went wrong

- The output of the 3D model was made for one question (the wiper) and then read as "the shape
  of the strip".
- A model for one view was trusted for a question that needs the other view. Nobody wrote down
  that the side-view model assumes full-width rollers.
- No simple test of the real shape existed before the paper test.

## Prevention rule

**When a model result goes against a simple test, first print the model at the same places and in
the same way as the test, before you search for an error. And write the main simplification of a
model (here: rollers as wide as the strip) next to every result that depends on it.** For a contact
model, check the grid size at the contact first: the result must not change by more than a few
percent with a finer grid.

## Follow-up

The seal strip design tool (`modules/compact-stage/simulation/cases/strip-seal-design/`) shows the
whole strip in 3D and the shape across the width on three lines. It repeats the paper test as a
check on every run.
