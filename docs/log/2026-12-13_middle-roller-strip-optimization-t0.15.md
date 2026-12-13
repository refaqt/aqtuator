# 2026-12-13 — Seal strip 0.15 mm with a middle roller: every strip limit passes except the room to carriage-top

**Role(s):** engineering, simulation

## Goal

Niels Bosmans asked for a new optimization of the seal strip: a 0.15 mm strip, with the third roller
in the middle of the width at rollers 1 and 4, and the pull allowed down to 50 N. The rest is as in
the runs for 0.25 mm and 0.20 mm of
[2026-12-12](2026-12-12_middle-roller-strip-optimization.md): 0.1 mm of room wanted to both
carriage halves.

## Outcome

- **The 0.15 mm strip does much better than the thicker strips.** At the best design, fatigue,
  stress, bearing load, the room to carriage-bottom and the wiper all pass, with a clear margin.
- **One limit of the strip still fails: the room to carriage-top.** The strip touches carriage-top
  in the middle of the width, about 70 mm from the carriage end face. It presses on it with
  9.6 N for the whole carriage.
- **No design in the search keeps 0.1 mm of room to both carriage halves at once.** With rollers 2
  and 3 at their CAD height, the strip clears carriage-top but touches carriage-bottom. Raised by
  about 0.5 mm, it clears carriage-bottom but touches carriage-top. This held in all 66 runs.
- **The preload hole in 3D still fails**, but much less than before: 23 times the 0.2 % rule,
  against 76 (0.25 mm) and 123 (0.20 mm). The optimizer does not search over this check.

Best design found: **pull 70 N**, rollers 2 and 3 moved **1.25 mm towards the carriage middle** and
**0.47 mm up**.

| Strip | Best design found | Room top / bottom (mm) | Fatigue with margin | Highest stress / yield | Bearing / C0r | Limits of the strip met? |
| --- | --- | --- | --- | --- | --- | --- |
| 0.25 mm | 80 N, rollers 2/3 -0.12 mm, 0 mm up | 0 / 0 | 1.008 | 0.35 | 0.31 | no: room top and bottom, fatigue |
| 0.20 mm | 135 N, rollers 2/3 +0.50 mm, 0.44 mm up | 0 / 0.106 | 1.000 | 0.36 | 0.22 | no: room top |
| **0.15 mm** | **70 N, rollers 2/3 +1.25 mm, 0.47 mm up** | **0 / 0.102** | **0.70** | **0.27** | **0.10** | **no: room top only** |

At the 0.15 mm design: force per sleeve 14 N on each edge roller 1, 19 N on the middle roller,
20 N on rollers 2. Highest stress 535 MPa. The wiper (firm felt) pushes the strip down 0.036 mm
(limit 0.1 mm). The middle roller keeps the strip at the roller line at rollers 1 (-0.03 mm).

**Check: the same search with the room to carriage-top left out.** The strip may then touch the
ceiling. The best design above meets every other limit in this search too. So the room to
carriage-top is the only limit of the strip that blocks. The window is narrow: at 67 N and at 80 N,
or with rollers 2/3 0.25 mm lower, the strip comes too close to carriage-bottom. Raising rollers
2/3 to 0.72 mm, or moving them 0.75 mm instead of 1.25 mm, still meets every other limit.

## Ways out (not modelled yet)

The same three ways as on 2026-12-12 still apply. For the 0.15 mm strip the gap to close is small:

- **More room under carriage-top.** The strip needs 0.1 mm more room at the ceiling of carriage-top,
  in the middle of the width.
- **A middle roller at rollers 2 and 3 as well**, or a hold-down roller behind rollers 2.
- **Let the strip slide on the ceiling on purpose.** It presses with about 10 N. Wear and friction
  are not modelled.

## Not confirmed

- The same items as in the summary of the run: the fatigue data of the strip steel, the magnet
  pull, the round sleeve ends, the wiper data. The steel strip is not measured yet.
- The pull window is narrow. With the rollers at the best design, the strip comes too close to
  carriage-bottom at 67 N and at 80 N. A real strip pull must be set to a few newtons of 70 N.
  How well the preload screw can set it is not known.
- The middle pocket in carriage-top and the moved pockets of rollers 2 and 3 are not in the CAD.
  The CAD geometry was not checked.
- The solver versions differ from the runs of 2026-12-12: CalculiX 2.21 here, 2.24 then. The strip
  model is our own solver and does not use CalculiX; the wiper and the preload hole do.

## Next Steps

1. Niels Bosmans chooses a way out for the room to carriage-top.
2. If the 0.15 mm strip is kept: set the pull to about 70 N and move the pockets of rollers 2 and 3
   in carriage-bottom (1.25 mm, 0.47 mm). Check pockets and walls in the CAD.
3. Look at the preload hole in 3D separately: it still fails.

<details>
<summary>Technical notes</summary>

- Results: `modules/compact-stage/simulation/results/strip-seal-design/middle-roller-t0.15/`
  (`summary.md`, `design.json`, `outputs.json`). Tool version strip3d 1.2, grid 83 × 67; Gmsh 4.15.2,
  CalculiX 2.21 (Ubuntu package `calculix-ccx`, installed in the cloud session).
- Command, from the repository root:
  `DOQS_RESULTS_DIR=modules/compact-stage/simulation/results/strip-seal-design/middle-roller-t0.15 python3 modules/compact-stage/simulation/cases/strip-seal-design/run.py --optimize --set r1_middle=true --set t=0.15 --set gap_min=0.1 --range pull=-220,200`.
  `--range pull=-220,200` around the CAD pull of 270 N gives 50 to 470 N. No code was changed.
- The search ran in two parts. The first part was stopped at the 2-hour limit of the cloud session
  after 47 runs, at its smallest steps (best: 72 N, +1.25 mm, +0.50 mm). The second part started at
  that design with `optimize.STEP0` set to the steps reached (2.5 N, 0.25 mm, 0.0625 mm) and ran 19
  runs plus the wiper, the preload hole and the model checks (1817 s). The summary has a note with the
  counts over all 66 runs, because its generated table counts only the second part.
- Runs that fail each limit, over 66 runs: room top 61, room bottom 30, fatigue 6, stress 0,
  bearing 0. The 5 runs that keep the room to carriage-top are at rollers 2/3 dz 0 and 150 to 310 N;
  all of them miss the room to carriage-bottom by about 0.10 mm.
- Model checks: paper test agrees (+0.31 mm at rollers 1, -0.31 mm at rollers 2). Preload hole
  without yield against the Hertz formula: ratio 0.96.
- Wiper: in CalculiX 2.21 the two sliding jobs stopped at a press-in of 0.625 mm (no convergence).
  The felt press is 0.5 mm (`felt_press`), so the result is inside the solved range.
- Check without the room to carriage-top: a scratch copy of the cost of `optimize.py` without this
  limit and without the force on carriage-top. It started at the best design with steps of 20 N,
  0.5 mm and 0.25 mm. Not in the repository. It was stopped after 10 runs, because it had answered
  the question: no run had a lower cost than the start design (cost 0.100, the bearing load only).
  Runs that met every other limit: 70 N with dx +1.25 / dz +0.47, dx +0.75 / dz +0.47, and
  dx +1.25 / dz +0.72. Runs that came too close to carriage-bottom: 50, 60, 80 and 90 N; dx +1.50
  and +1.75; dz +0.22.

</details>
