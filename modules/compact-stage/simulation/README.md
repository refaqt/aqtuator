# Simulation

Design-time analysis of the compact stage: models that predict how its parts behave before we
build them. Studies that are not about one stage family stay in the repository-wide
[`simulation/`](../../../simulation/) folder.

| Case | Tool | Question |
| --- | --- | --- |
| [`brass-tpu-scraper`](cases/brass-tpu-scraper/) | Python with cadquery-ocp (no FreeCAD) | Does the brass block with height adjustment and the TPU wiper fit at each end of carriage-top, and does it clear the strip corner screws? |
| [`end-wiper-fit`](cases/end-wiper-fit/) | Python with cadquery-ocp (no FreeCAD) | Does the flat brass scraper with a felt strip behind it fit at each end of carriage-top, and where are its screws? |
| [`carriage-bottom-deflection`](cases/carriage-bottom-deflection/) | FreeCAD 1.1 (Gmsh, CalculiX) | How much does the bottom carriage bend under a load on its top, and how high is the stress? (Blocks taken as rigid, one load case.) |
| [`end-stop-crash`](cases/end-stop-crash/) | FreeCAD 1.1 (Gmsh, CalculiX), numpy | What does a crash into the end stops at 2 m/s and full motor force do to the base, the guide blocks, the read head and the screw joints, for payloads up to 20 kg and a second stage on top? |
| [`forcer-cooling-thermal`](cases/forcer-cooling-thermal/) | FreeCAD 1.1 (Gmsh), numpy, scipy, pyamg | How hot does the stage get with the MK21 at rated current and 20 °C water, does the printed cooling block stay below its heat limit, which pump suits six axes and a spindle, and how much does the stage grow? What happens when the water stops (`scenarios.toml`, simple model `lumped.py`)? |
| [`scraper-fit`](cases/scraper-fit/) | Python with cadquery-ocp (no FreeCAD) | Does a printed scraper with M3 countersunk screws fit at each end of carriage-top, and how close does it come to the seal strip? |
| [`strip-end-insert`](cases/strip-end-insert/) | Python with cadquery-ocp (no FreeCAD) and scipy | Does the corner insert concept for the strip ends fit the base and the carriage (with corner pockets and a spring end), and how does its pull spread across the strip? |
| [`strip-seal-design`](cases/strip-seal-design/) | Python with numpy and scipy (own 3D strip solver); Gmsh and CalculiX (from FreeCAD) for the wiper and the screw hole; page on the PC (`start-strip-seal-design.bat`) and on GitHub Pages | One design tool for the seal strip: 3D bending over the roller sleeves at the strip edges, room to the carriage, yield and fatigue, bearing load, the wiper, and the hole of the preload screw. It has an optimiser and writes a design file for the CAD. Replaces `strip-pull`, `strip-seal-fit`, `wiper-strip-deflection` and three tools from `simulation/cases/` (now in its `legacy/` folder) |

Results summaries belong in `results/<case-slug>/summary.md`. Heavy outputs
(`results/<case>/exports/`) are gitignored.

## Running

Run from the repository root:

```bash
"C:/Program Files/FreeCAD 1.1/bin/freecadcmd.exe" modules/compact-stage/simulation/cases/carriage-bottom-deflection/run_fem.py
```

On Linux and in the cloud environment, run `bash setup-fem.sh` from the repository root once. It
installs FreeCAD 1.1 with Gmsh and CalculiX, and puts `freecadcmd`, `gmsh` and `ccx` on the path.
Then use `freecadcmd` in place of the Windows path.

FreeCAD cases run with `freecadcmd`, the FreeCAD program without a window. They read the part file
and never change it. Do not put an analysis inside a part file in `cad/`. Paths in a case are
relative to this module folder, so a case still works if the module moves to its own repository.
