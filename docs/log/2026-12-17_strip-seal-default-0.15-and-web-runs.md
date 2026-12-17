# 2026-12-17 — Seal strip tool: the 0.15 mm, 170 N design is the default, and the web page is rebuilt for it

**Role(s):** engineering, simulation, software

## What happened

Niels Bosmans asked for two things: make the preset "0.15 mm - 170N - third roller 1/4 - R2/3
move up 0 mm" the default design of the seal strip tool, and rebuild the stored runs behind the web
page, so that its bolt travel is right.

- **New default design.** A 0.15 mm strip at 170 N. Rollers 1 and 4 are 0.6 mm higher and have a
  third roller in the middle. Rollers 2 and 3 are 6 mm further into the carriage, at their present
  height, with no middle roller. The CAD does not have all of this yet (it still has 270 N and the
  old roller places); see [the design log](2026-12-17_strip-seal-design-t0.15-and-carriage-bottom-groove.md).
- **Search ranges.** The optimization ranges are changes from the default, also in the stored
  presets. They are moved so that the search covers the same values as before: pull 80 to 470 N,
  rollers 2/3 −4 to +6 mm along, rollers 1/4 0 to 1 mm.
- **Web page.** The grid of full-model runs is built again round the new default, with the model
  of today (edge hold, magnet strips, the carriage of 2026-12-14). Before, the web page used runs of
  tool version 1.2, without the edge hold. Each run now also holds the bolt travel of the full
  model, so the web page reads it instead of estimating it. The stored runs of the preload bolt
  are built again for the new default as well.

**Result for the new default design:** each strip end is drawn in 1.487 mm (the 1.49 mm that Niels
Bosmans saw on the page), and each preload bolt must move its strip end **0.116 mm** to take the
pull from 0 N to 170 N: 0.232 mm for both ends, 15 % of the 0.8 mm bolt stroke. A 0.15 mm strip
needs more bolt travel than the 0.25 mm strip (0.071 mm at 270 N), because it is softer in bending.

## How exact the web page is

The grid: strip 0.15, 0.20, 0.25, 0.30 mm; pull 70, 110, 170, 230, 300, 430 N; rollers 2/3 0, 2,
4, 6 mm along and −0.5 to +0.5 mm up; middle roller at rollers 1/4 off or on. 960 runs and 54 test
points between them, which are not used for the fit. The build took 41 minutes on 4 processes.

| Result on the test points | Mean error | Worst error |
| --- | ---: | ---: |
| Bolt travel | 4.5 % | 16 % (0.016 mm) |
| Draw-in | 0.3 % | 1.0 % |
| Fatigue, middle roller on / off | 3.5 % / 1.6 % | 6.8 % / 4.0 % |

The other results are as exact as with the old grid.

## Checks

- No run of the grid or of the test points stopped with an error.
- The full model on the PC grid gives the same for the new default: 1.487 mm and 0.116 mm.
- The page checks (`web/check_model.mjs`) pass, with the new data. The page shows the tile with
  no script errors.
- The tool's own checks (`checks.py`) pass. The edge hold check now uses the old default (0.25 mm,
  270 N): the new default hardly lifts its strip edge without the hold (0.00 mm), so it cannot show
  what the hold does. On the old default the numbers are the same as before.
- The run folder now carries a short code of the default design, so a later change of the
  default never reuses these runs.

## Open points

- Rollers 1 and 4 are not an axis of the grid: the web page keeps them at 0.6 mm. The full model on
  the PC searches 0 to 1 mm.
- The stored runs hold the strip edge on the magnet strips, but the web page does not yet show the
  pull the magnets must give, nor check it; the full model does.
