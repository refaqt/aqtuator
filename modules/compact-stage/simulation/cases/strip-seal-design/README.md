<!--
SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
SPDX-License-Identifier: CC-BY-SA-4.0
-->
# Seal strip design tool

One tool to design the seal strip of the compact stage and its rollers. It replaces six older
tools (see [`legacy/README.md`](legacy/README.md)).

It answers these questions for a strip thickness, a pull and a place of the rollers:

- **Shape in 3D.** The rollers are short sleeves at the two strip edges only. The tool shows how
  the strip bends between them, along the travel and across the width.
- **Room.** Does the strip keep room to carriage-top and carriage-bottom?
- **Strength.** Yield, fatigue (bending back and forth at each roller), load on the roller bearings.
- **Wiper.** How far does the wiper at the carriage end push the strip down? The page shows the
  cross-section across the width, the wiper section free and pressed in, and a table per
  direction of travel, as the old wiper tool did.
- **Preload screw.** Does the countersunk screw at the strip end deform the hole for good? The
  page shows the hole in 3D, under load and after unloading.
- **Forces.** A side drawing shows the rollers, carriage-top, carriage-bottom and the strip, with
  an arrow and a size for the force on each roller.

The default is the current design, but with a 0.25 mm strip (the CAD has 0.15 mm).

## Three ways to use it

| Way | How | Model |
| --- | --- | --- |
| On the PC | Double-click `start-strip-seal-design.bat` (Linux, macOS: `start-strip-seal-design.sh`). The page opens in the browser | Full model |
| On the web | <https://refaqt.github.io/aqtuator/strip-seal/> | Simplified model |
| Without a window (agents, CI) | `python run.py`, or `doqs sim run modules/compact-stage/strip-seal-design` | Full model |

GitHub Pages only sends files. It cannot run a solver. So the web page uses a **simplified
model**: it interpolates between runs of the full model on a grid of strip thickness, pull and
the place of rollers 2 and 3. The page shows how far the simplified model is from the full model
on test points that were kept apart. Outside the grid, and for inputs the grid does not cover,
the page says "first estimate".

A run on the PC shows how far it is in percent, with the stage and an estimate of the time
left. The **Stop** button ends a Calculate or Optimization run and puts back the inputs and
results from before the run. A stopped CalculiX run is not stored, so the next run starts it
again.

The PC needs Python 3.10 or newer with `numpy` and `scipy` (the `.bat` file installs them when
they are missing). The wiper and the preload hole also need Gmsh and CalculiX, which come with
FreeCAD 1.0. Without them, the page on the PC still runs the strip model and says what is missing.
The `.bat` file is not tested on Windows yet.

## For an agent

```bash
python modules/compact-stage/simulation/cases/strip-seal-design/run.py --optimize --out design.json
```

- `--set key=value` sets a design input. The keys, units and limits are in `params.json`.
- `--optimize` searches the pull and the place of rollers 2 and 3 (`pull`, `r2_dx`, `r2_dz`).
  `--range pull=-100,150` sets the search range around the current design. The search does not
  check the CAD geometry.
- `design.json` lists each input with its CAD parameter (or the CAD feature to move), the CAD
  value now, the design value and `change: true` or `false`. Copy the changed values into
  `modules/compact-stage/cad/params/default.csv`, run the parameter sync in FreeCAD, and check
  pockets and walls. Never edit a `.FCStd` file directly.
- The results are in `results/strip-seal-design/`: `summary.md`, `design.json`, `outputs.json`.

## The models

| File | What it does |
| --- | --- |
| `strip3d.py` | The strip in 3D: a thin sheet with large deflection, pulled over the roller sleeves, with contact to the carriage and the base, gravity and the magnets. Our own solver: about 1 minute for a first run, seconds for the next one |
| `life.py` | Fatigue of the strip (rainflow count, Goodman, Basquin) |
| `screw3d.py` | The hole for the preload screw in 3D (see below). About 5 minutes the first time, then stored |
| `screw_fe.py` | The hole for the preload screw as a sheet in 2D: contact model in CalculiX, steel with yield, load and unload. Kept as a check against the Hertz formula |
| `wiper_fe.py`, `wiper_link.py`, `engine.py`, `couple.py`, `sections.py`, `materials.py` | The wiper cross-section in CalculiX and its push on the strip |
| `figs.py` | The wiper figures (cross-section, section, push from above), moved here from the old wiper tool |
| `progress.py` | The percent of a run and the place where Stop stops it |
| `design.py` | All results and limits for one set of inputs; writes the design file |
| `optimize.py` | The search behind the "Optimization" button |
| `surrogate.py` | Runs the grid for the simplified model and writes `web/surrogate_data.js` |
| `checks.py` | Checks of the models (paper test, Hertz formula, grid size) |
| `app.py`, `web/` | The page and its local server |

`strip_fe.py` is the older CalculiX model of the strip. The wiper code still uses its load
patches. It also served as the reference for the new strip model.

## How we know the strip model is right

- **Paper test** (2026-12-10). A sheet of paper over rollers at the edges makes a bump up
  between the two rollers 1 and goes down between the two rollers 2. The model shows the same.
  `checks.py` repeats this on every run.
- **CalculiX.** On the same set-up, the heights of the two models differ by 0.06 mm (rms) over a
  range of 15 mm.
- **Grid size.** A finer grid changes the main results by a few percent (`python checks.py --grid`).

The steel strip itself is not measured yet.

## Refresh the simplified model

After a change to a model or to the geometry in `case.toml`:

```bash
python surrogate.py build --jobs 3
python surrogate.py export
```

The first command takes about one hour on four cores.

## Not confirmed

- Strengths and the fatigue limit of the strip: as in the old fatigue tool (Alleima 11R51 data).
  The plastic strain at the tensile strength (1 %) is an assumption.
- The magnet pull under the strip edges, the felt stiffness, the shape and hardness of the HEMW
  lip, and the friction values.
