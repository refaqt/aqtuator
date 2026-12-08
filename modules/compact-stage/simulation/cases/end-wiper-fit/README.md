# end-wiper-fit

Sketches and fit checks for the scraper that Niels Bosmans drew on 2026-12-08. Each end of
carriage-top gets a flat brass scraper at the front and a felt strip behind it:

- the brass is 2 mm thick and 188 mm long. It sits 0.5 mm deep in a step in the end face and is
  held by four evenly spaced M3 button-head screws in round Ø3.8 holes. It has 0.5 mm of play
  upward, to set it 0.2 mm above the strip;
- behind it, a pocket 6 mm deep from the end face and 5 mm above the strip top holds a printed
  spacer and a MISUMI FELHA4 felt strip (polyamide, 4 mm, with adhesive);
- the felt reaches 0.5 mm below the strip top. Spacers of different thickness set this press-in.

The case reads the compact-stage CAD files (base, carriage-top, carriage-bottom, the preloaded
seal strip, the strip clamp and the assembly) and places each part where the assembly puts it. It
builds the new pocket, holes and parts in memory only. It does not need FreeCAD and it never
changes a CAD file. It reuses the CAD readers of [`scraper-fit`](../scraper-fit/).

The case reads the CAD as it was at commit `a6aefef`, before the scraper, the pocket, the holes
and the chamfer were modelled. The CAD on disk now holds those features, and the checks would
count them twice. Set the environment variable `FCSTD_CAD_REF` to read another commit.

## Running

Run from the repository root:

```bash
git lfs pull --include="modules/compact-stage/cad/**"
uv run --system-certs --python 3.12 --with cadquery-ocp --with shapely --with matplotlib --with numpy python modules/compact-stage/simulation/cases/end-wiper-fit/run.py
```

The run takes about 40 seconds. It stops with `FAILED` if the brass, the spacer, the pressed felt
or the screws overlap carriage-top, carriage-bottom, the base, the strip or a top roller, or if a
wall next to a new hole is thinner than 1 mm (0.5 mm for the M5 cross-table holes). It writes the
results to [`../../results/end-wiper-fit/`](../../results/end-wiper-fit/).

## Files

| File | What it does |
| --- | --- |
| `design.py` | All sizes, and the 3D shapes of the pocket, the step, the brass, the spacer, the felt and the screws |
| `checks.py` | The fit checks and the measured gaps and walls |
| `figs.py` | The dimensioned sketches |
| `run.py` | Runs the checks, writes `fit_checks.json`, then draws the figures |

## What is assumed

- Only the start end is built. The other end is the same, turned 180°.
- The strip top is at z 40.0 under the carriage end, as in the CAD strip shape.
- The felt is drawn free (4 mm) or pressed flat on the strip (3.5 mm). How it bulges is not
  modelled. The MISUMI page gives no stiffness for the felt.
- Screw sizes for ISO 7380-1 M3 (head Ø5.7, height 1.65) are from the ISO table, not from a
  supplier data sheet.
- The carriage end positions at the end of travel come from the log of the damper pockets: 5 mm,
  4 mm and −3 mm from the base end.
