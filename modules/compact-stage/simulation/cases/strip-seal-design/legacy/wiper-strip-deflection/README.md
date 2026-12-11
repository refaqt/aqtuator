<!-- SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors -->
<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# wiper-strip-deflection

How far does a wiper at a carriage end push the seal strip down, across the width of the stage?
The decision of 2026-12-08 asks for no more than about 0.1 mm, so the gap under the brass scraper
does not open.

You choose the wiper (material and cross-section) and the strip (material, thickness and pull).
The model gives the push-down of the strip across the whole width at the wiper, how hard the wiper
presses and rubs, and whether the strip stays within 0.1 mm.

Results: [`results/wiper-strip-deflection/summary.md`](../../results/wiper-strip-deflection/summary.md)
and the figures next to it (`fig_cross_section.svg` is the main one).

## Two ways to run it

**The local page** (to try other wipers or strips). From the repository root, in PowerShell:

```
python modules/compact-stage/simulation/cases/wiper-strip-deflection/app.py
```

It opens `http://127.0.0.1:8765` in the browser. The page needs this program running: the
program runs Gmsh and CalculiX on your PC. It listens on your PC only. Opening `web/index.html`
straight from disk shows "Start app.py first". Stop it with Ctrl+C.

On the page: up to 4 wipers side by side, a progress bar with the CalculiX messages, and a
Cancel button that stops a long run (finished steps stay in the cache). The page keeps your last
inputs in the browser; "Defaults" brings back the values of `case.toml`. A result whose wiper
model stopped before the press-in needed shows an amber "extrapolated: not confirmed" verdict. When
CalculiX fails on a wiper section in all three jobs, the page shows the CalculiX message and the
path of its `wiper.log`, and nothing of that wiper is cached, so the next Run tries again.

Below the cross-section, **Strip in 3D** shows the strip as the model lays it in, under roller 1
and over roller 2 into the carriage (x −18 to 60 mm, both halves of the width). Choose a run and
direction. The colour is the push-down by the wiper, or the height of the strip above the base top.
The slider draws the push-down 1 to 1000 times larger; it starts at a factor that shows the
largest push-down as about 2 mm. The laid-in shape itself is true to scale. The buttons "3D",
"From the side" and "From above" set the camera. The view uses three.js from the internet
(jsDelivr); without it, the page shows a note and the 2D figures still work.

**The batch run** (the runs in `case.toml`, the checks and the report):

```
doqs sim run modules/compact-stage/wiper-strip-deflection
```

or `python modules/compact-stage/simulation/cases/wiper-strip-deflection/run.py` (it then reads the
parameters from `cad/params/default.csv`). Set `CHECK_MESH=1` to also run the mesh and front-length
checks (two more strip runs).

Needs Python 3.11 or newer with numpy (`pip install numpy`), and the programs `gmsh` and `ccx`
(CalculiX). They do not need FreeCAD itself, but FreeCAD of any version ships both. The case looks
for them in this order: the environment variables `GMSH` and `CCX`, the `PATH`, then the newest
FreeCAD, Gmsh or CalculiX in the usual install folders (for example
`C:/Program Files/FreeCAD 26.3/bin`). On Linux, run `bash setup-fem.sh` once. The page and the
summary show which versions run. The cache key holds the versions, so a new CalculiX runs the
stages again.

**Run times** (4 cores, measured on 2026-12-09): a wiper section takes about 5 minutes (three
CalculiX jobs at once). The strip takes about 12 minutes the first time for a new thickness, pull,
material or front length, with the load patches. Everything is cached in
`results/wiper-strip-deflection/work/` (not in git), so a new wiper on the same strip takes only
the wiper time. Delete `work/` to run everything again.

## How the model works

1. **Wiper section** (`wiper_fe.py`). A slice 1 mm deep of the cross-section (plane strain), large
   deflection, meshed by Gmsh, solved by CalculiX. A rigid flat (the strip) moves up into the
   wiper. Three jobs:
   - standing: pressed in, no sliding, no friction;
   - sliding along +u and along −u of the section: a staircase. The flat goes up one step, then
     slides 1 mm with friction, and so on. The force at the end of each slide is the force while
     the carriage moves. (Pressing while sliding was tried first. The lip tip can then move faster
     than the flat, and the friction changes sign. The staircase avoids that.)

   Each job gives the line force F (N per mm of wiper) against the press-in, the friction and the
   contact width. A lip pushed against its own direction can jam and fold over. The job then
   stops, and the result says how far it got.
2. **Strip** (`strip_fe.py`). A half model (the stage is symmetric across), from the middle of the
   carriage to 300 mm in front of it. Shell elements, large deflection, frictionless contact with
   the two top rollers, roller 2, carriage-top and carriage-bottom (rigid, from the CAD). Step 1: the
   pull. Step 2: roller 2 and carriage-bottom rise 12.5 mm into their places and lay the flat strip
   into the carriage path, with the strip edge in front of roller 1 held on the base by stiff springs. Step 3: the
   edge is let go: the hold springs soften to zero over the step. Under the edge (outside the open slot), springs stand for the base and the
   magnet strips: stiff when pressed down, and when lifted a pull of at most the magnet force,
   which fades to zero by 1 mm of lift. Then small line loads, one patch at a time, under the wiper: 3 rows along the travel and bands
   11 mm wide across. This gives how the strip answers to a push anywhere under the wiper.
3. **Coupling** (`couple.py`). The wiper force at each band depends on how far the strip there has
   moved down, and the strip moves down under all bands together. Python solves this (Newton
   method) in milliseconds, for each of the three wiper jobs.

`engine.py` runs these stages with the cache; `run.py` (batch) and `app.py` (page) both use it.
`figs.py` draws the figures as SVG (no plotting package). It now lives in the new case folder
(`../../figs.py`), next to the other models; the new tool shows the same figures.

## Inputs

All in `case.toml`, with a source for each value:

- `[settings.strip]`: material and thickness. The pull comes from the parameter `strip_pull`.
- `[settings.materials]`: the strip steels (Alleima 11R51 for 301), NBR and PU (E from Shore A with
  the Gent formula), and two felts (a soft and a firm end).
- `[settings.sections]`: the 4 × 4 mm felt, the Hennig HEMW B1, and an example of any shape
  (points and clamped edges). The mount: `x0` is where u = 0 sits, from the carriage end face;
  `dir` says whether u points into the carriage (+1) or out (−1).
- `[[settings.runs]]`: the runs of the batch: section, material, press-in, friction.
- `[settings.geometry]`: the carriage, rollers and base, read from the assembly STEP on 2026-12-09.

## Checks (in the summary)

1. Felt rectangle against the hand formula: width × stress from the felt table.
2. A tilted elastic lip against the cantilever formula 3 E′ I / L³.
3. The fast route (load patches added up) against one non-linear strip run with the same wiper
   loads. The plan aimed at 5 %; the default worst case gives 0.922, so the fast route
   overestimates the push-down by 8 % (on the safe side). On the page, choose a wiper in the list
   next to "Check (slow)" to run this check for it (about 15 minutes). It gives a ratio only; the
   result of Run stays as it is.
4. Optional (`CHECK_MESH=1`): strip mesh halved, and 600 mm of strip in front.

## Not confirmed

- **Felt stiffness.** MISUMI gives none for the FELHA4. The range comes from a distributor table for
  wool felt (McMaster-Carr F26 and F7). Measure the felt and put the table in `case.toml`.
- **HEMW B1 shape.** Only H 9.5, S 7.5, W 2.5 and T 5 mm come from the Hennig table (Wiper Systems
  USA, page 7). The drawing is not to scale: the lip and the steel insert are estimates. Check them
  on a real part.
- **NBR hardness.** Hennig gives none: 70 Shore A is assumed (60 and 80 are in the list).
- **Friction.** Felt on steel 0.3 and NBR on steel 0.8 are assumptions.
- **Magnet pull** (0.005 N/mm², the edge springs): an estimate from the seal strip designer page.

## Limits

- Quasi-static: no speed effects, no lip chatter, no wear, no set of the felt over time.
- The wiper is the same along the width (a 2D section, pressed on a 3D strip).
- The brass scraper is not in the model (it does not touch the strip).
- Model choices that made CalculiX converge: the rigid contact faces stay about 1 × 2 mm (CalculiX
  2.24 crashed with larger ones); the exponential contact law (the linear law pulls the strip at a
  distance); springs instead of contact under the strip edge (contact under the small magnet pull
  made CalculiX chatter); the edge held while the strip is laid in, and let go gradually after (a support taken
  away at once made CalculiX diverge; with only the weak magnet springs during the lay,
  CalculiX did not converge); no restart files (CalculiX 2.24 crashed reading the restart of
  this model), so each strip job lays the strip in again.
- The felt card is `*HYPERFOAM, N=2` with a second term of zero: the same law as N=1.
  CalculiX 2.22 and 2.23 for Windows (in FreeCAD 1.1 and 26.3) stop on `N=1` ("matrix found
  to be singular" in `spooles.out`).
