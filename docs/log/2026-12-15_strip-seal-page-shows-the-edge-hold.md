# 2026-12-15 — Seal strip tool: the page shows the edge hold and the magnet pull after an optimization

**Role(s):** engineering, simulation, software

## Goal

Niels Bosmans ran the strip seal optimization on his PC with the newest version. The 3D view
still showed a strip edge that did not stay on the magnet strips, and he found no number for the
pull the magnets must give. He asked what went wrong, and to fix it.

## Outcome

- **The model did hold the edge. The page did not show it.** In the full model the strip edge in
  front of rollers 1 lifts 0.009 mm (default design, full grid). The magnets must pull with up
  to 0.94 N per mm of strip length for this, and 28 N in total for one edge at one carriage end.
  The estimate of the magnet strip is 0.015 N per mm (not confirmed), so the hold needs about
  63 times the estimate.
- **Two faults on the page**
  ([mistake note](../mistakes/2026-12-15_optimization-result-not-shown-in-the-3d-view.md)):
  1. After an optimization the page only filled the comparison table. The 3D view, the tiles and
     the checks kept the picture from before the search, often the simplified model. That model
     has no edge hold and no magnet pull.
  2. The 3D view drew the strip from the roller line. In front of the carriage that line dips up
     to 0.62 mm into the open slot, so a held edge was drawn far above the base.
- **Fixed:**
  - When an optimization is done, the page shows the full strip result of the optimised design:
    checks, tiles, 3D view and charts. The comparison table has two new rows: the magnet pull at
    the worst place and in total.
  - The 3D view uses a reference line that never goes below the base top. A held edge now lies on
    the base. Magenta lines show the magnet strips where the edge is held.
  - A new chart shows the pull the magnets must give along the strip, from the end clamp to the
    front of rollers 1, against the estimate of the magnet strip.
  - Two tiles give the pull at the worst place and in total. On the simplified model, the page
    says that only the full model gives the pull.

![](images/2026-12-15-01.png)
The 3D view of the default design after the change (full model). The magenta lines are the
magnet strips, and the strip edge lies on them.

![](images/2026-12-15-02.png)
The pull the magnets must give along one strip edge, default design (full model).

## Not confirmed

- The page was tested in Chromium on Linux with a full-model result of the default design, and
  with a stand-in for the search. A real optimization on the page was not run again (about
  10 minutes).
- The page on Windows was not tested.
- The magnet pull itself is still not confirmed: no data sheet of the magnet strip and no pull
  test.
- The peak of the pull at the end of the hold, next to rollers 1, depends on the grid (4.5 N per
  mm on the full grid). It counts in the total of 28 N, so the total is not exact.

## Next Steps

1. Niels Bosmans: run the optimization again on the PC and look at the 3D view and the new chart.
2. Find the pull of the magnet strip (data sheet or pull test) and compare it with 0.94 N per mm.

<details>
<summary>Technical notes</summary>

- `app.py`: after `optimize.optimise`, one `design.evaluate(best inputs, parts=("strip",))`. It
  starts from the strip of the last run (warm start), so it takes seconds. The preload bolt and
  the wiper of the optimised design still need "Use the optimised design".
- `design.py`: `field_for_page` now carries `hold` (where the edge is held, the magnet band and
  the pull per mm along the travel). `checks.hold()` checks that the page gets it.
- `web/view3d.js`: `reference()` = the roller line, at least the base top (z 40).
- Full run of the default design for the numbers above: grid 82 × 67, 396 s in a cloud container
  with four cores. The old view with this result gave heights from −0.75 to +0.62 mm compared
  with the roller line; the new view gives −1.26 to +0.37 mm, and 0.000 mm on the held band.
- The screenshot of Niels Bosmans gave −0.57 to +0.84 mm. The simplified model gives −0.54 to
  +0.93 mm at the default design, and its edge lifts 0.08 mm at 40 mm in front of the carriage.
  So the screenshot was most likely the simplified model, which the page kept after the search.

</details>
