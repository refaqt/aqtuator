<!-- SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors -->
<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# eccentric-insert-preload

This case holds three concepts to fix the guides sideways, so they do not micro-slip.

1. **Rail pins (current design).** DIN 7 pins (Ø3 × 8 mm, one at each rail screw) push the rails sideways. The 90° cone of an
   ISO 10642 M4 countersunk screw pushes each pin. The reference rail rests on a full-length
   shoulder in the base; the second rail gets pins on both sides. Hand model: `rail_pin.py`, inputs
   in `[settings.rail_pin]` of `case.toml`. Run `python rail_pin.py --check` for the hand-worked
   point. Layout B (the THK needle roller layout) is the one to use.
2. **Eccentric clamping screw (not used, decision of 2026-12-14: too risky, and no room under the base).** One NBK SLEC-B screw in place of each
   pin and its screw. Its off-centre head pushes the rail like a cam; a guide in an H8 bore takes
   the side force. Hand model: `eccentric_screw.py`, inputs in `[settings.eccentric_screw]`.
   Run `python eccentric_screw.py --check` for the hand-worked point. The friction values are
   estimates: NBK gives no torque or force data.
3. **Eccentric insert (not feasible, result of 2026-12-03).** It lines up the block, but gives no
   real preload. The rest of this README describes it.

A concept to push each QEH15SA guide block sideways against its reference shoulder in
carriage-bottom. An ISO 10642 M4 countersunk screw, property class 12.9, sits in an insert. The
insert sits in a normal counterbore. Its 90° countersink is off-centre by `e`. When the screw is
tightened into the block thread, the cone of the insert must centre on the screw head. This pulls
the carriage sideways by `e`. Once the block touches the shoulder, the rest of `e` (called `delta`)
bends the screw and presses the block against the shoulder.

The case answers:

- Does it work with a 12.9 screw, and for which `delta`?
- Do the screw, the screw head or the thread in the block get damaged?
- Does the joint creep or settle, and how much sideways force is left?
- What other problems are there (insert turning, short thread, tolerances)?

Results: [`results/eccentric-insert-preload/summary.md`](../../results/eccentric-insert-preload/summary.md).
Interactive results page, with sliders for the analytical model and a 3D view of the finite
element runs: <https://refaqt.github.io/aqtuator/preload/> (folder
[`simulation/cases/eccentric-insert-preload-results/`](../../../../../simulation/cases/eccentric-insert-preload-results/)).

## Two models

- **Analytical model** (`model.py`, plain Python): preload from the tightening torque (VDI 2230
  formula), the screw as a beam clamped in the thread and guided at the head, the carriage and
  insert as a spring. It checks the stress in the screw, the cone pressure, the thread shear, the
  settling loss and the slip capacity. It sweeps `delta` from 0 to 0.1 mm and the floor thickness
  under the insert from 1 to 15 mm.
- **Finite element model** (`fea.py`, `post.py`): Gmsh builds and meshes a half model (cut on the
  plane of the eccentricity). CalculiX solves it with friction contact at the head, the block top
  and the block side, a pre-tension section in the screw, and elastic-plastic materials. It runs
  the points in `[fea] runs` of `case.toml`, and one run with a finer mesh. The results set the
  stiffness `k_struct` of the analytical model and check it.

All inputs, with their sources, are in `case.toml`. Values that are not from a maker's own
document say "not confirmed" there.

## Tools

Python 3 with numpy, Gmsh 4 and CalculiX 2.2x. On Linux and in the cloud environment, run
`bash setup-fem.sh` from the repository root once: it installs them in `/opt/freecad`. The case
finds `gmsh` and `ccx` on the `PATH`, in the FreeCAD folder, or from the variables `GMSH` and `CCX`.

## Run it

From the repository root:

```bash
bash doqs.sh sim run modules/compact-stage/eccentric-insert-preload
```

The finite element runs take a long time (about 30 minutes each on 2 cores; the finer mesh check takes about 2 hours). Their results are kept
in `results/eccentric-insert-preload/work/` (not in Git) and are used again while the geometry and
the code do not change. Set `FEA_FORCE=1` to run them again.

Then write the data of the web page and check it:

```bash
python3 modules/compact-stage/simulation/cases/eccentric-insert-preload/export_web.py
```

```bash
node simulation/cases/eccentric-insert-preload-results/check_data.mjs
```
