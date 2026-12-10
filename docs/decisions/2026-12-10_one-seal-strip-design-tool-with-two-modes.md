# One seal strip design tool, with a full model on the PC and a simplified model on the web

- **Date:** 2026-12-10
- **Status:** Accepted

## Context

Six tools described the seal strip of the compact stage, with different strip thicknesses and
some old values. Niels Bosmans asked for one tool with a web page as output, all parameters open,
an optimization button, a 3D view, the wiper and the hole of the preload screw. An agent must be
able to run it in a cloud session.

GitHub Pages only sends files. It cannot run a solver such as CalculiX.

## Decision

- **One tool**, in `modules/compact-stage/simulation/cases/strip-seal-design/`. The six old tools
  moved into its `legacy/` folder.
- **Two modes, one page.** On a PC, a small local server runs the full model (start with one
  double-click). On GitHub Pages, the same page uses a simplified model: it interpolates between
  340 runs of the full model, for small changes around the current design. The page shows the
  measured error of the simplified model and marks the results that are only a first estimate.
- **A third way without a window**, for agents and for `doqs sim run`. It writes `design.json`:
  the CAD parameters to change, with the old and the new value.
- **Our own solver for the strip in 3D** (`strip3d.py`), not CalculiX. The plan was a corrected
  CalculiX model. CalculiX needed 9 minutes to lay the strip into the carriage and about one hour
  with the wiper response. Our solver needs about 1 minute for a first run and seconds for a
  changed design. Without that speed there is no optimization button and no grid of runs for the
  web page. The solver was checked against CalculiX on the same set-up (heights within 0.06 mm
  rms) and against the paper test.
- CalculiX stays for the wiper cross-section and for the preload hole (contact with yield).

## Consequences

- The strip solver is our own code. We must keep its checks (`checks.py`) alive. It is not
  checked against a measurement on the steel strip yet.
- After a change to a model or to the geometry, the grid of runs must be made again (about one
  hour on four cores), or the web page shows old results.
- The simplified model is within 10 % for the stresses, the fatigue check, the bearing load and
  the wiper. It is only a first estimate for the forces of the strip on the carriage faces and
  for the room to them, because these switch on and off with contact.
- The old tools stay readable in `legacy/`, but they are no longer checked, except the old page
  model (`check_model.mjs`).
