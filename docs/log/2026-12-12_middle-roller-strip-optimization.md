# 2026-12-12 — Seal strip with a middle roller at rollers 1 and 4: the bump is gone, but the strip still touches the ceiling of carriage-top

**Role(s):** engineering, simulation, software

## Goal

Niels Bosmans asked for a new configuration in the seal strip design tool: a third roller at
rollers 1 and 4, in the middle of the width, between the two edge rollers. Same length as the edge
rollers. Rollers 2 and 3 stay as they are. Then a new optimization for a 0.25 mm and a 0.20 mm
strip, with 0.1 mm of room to the walls of the carriage. If no design meets every limit, name the
limit that blocks most.

## Outcome

- **No design meets every limit, for either strip.**
- **The room to carriage-top blocks most.** It is the only limit that no design in the search
  meets. In every run of both searches the strip touches the ceiling of carriage-top
  (room 0 mm against 0.1 mm wanted).
- **Why.** The strip climbs from roller 1 to roller 2 at about 17°. Rollers 2 and 3 hold only the
  strip edges, so the free middle of the width keeps climbing behind roller 2. Without the
  carriage in the model, the middle rises 3.8 mm above the ceiling at 80 N, and still 0.73 mm
  (0.25 mm strip) and 0.13 mm (0.20 mm strip) above it at 470 N, the top of the search range. A
  higher pull helps a little, but at 470 N the strip also cuts 0.5 mm into carriage-bottom.
- **The middle roller does what it was for.** At the default design (0.25 mm, 270 N) the bump at
  rollers 1 goes from +0.50 mm to -0.02 mm. The fatigue value with the 1.1 margin drops from 1.44
  to 1.13, and the highest stress from 986 to 771 MPa.

| Strip | Best design found | Room top / bottom (mm) | Fatigue with margin | Bearing / C0r | Limits met? |
| --- | --- | --- | --- | --- | --- |
| 0.25 mm | 80 N, rollers 2/3 0.12 mm towards the carriage end | 0 / 0 | 1.008 | 0.31 | no: room top and bottom, fatigue |
| 0.20 mm | 135 N, rollers 2/3 0.50 mm inward, 0.44 mm up | 0 / 0.106 | 1.000 | 0.22 | no: room top only (fatigue is on the limit) |

Force per sleeve at the best designs: 0.25 mm: 35 N on each edge roller 1, 61 N on the middle
roller, 44 N on rollers 2. 0.20 mm: 30 N, 40 N and 43 N.

**Which limit blocks most** (from the search itself; "runs that fail" counts every run):

| Limit | 0.25 mm: miss at the best design | runs that fail | 0.20 mm: miss at the best design | runs that fail |
| --- | --- | --- | --- | --- |
| Room to carriage-top | 0.100 mm (never met) | 50 of 50 | 0.100 mm (never met) | 66 of 66 |
| Room to carriage-bottom | 0.106 mm | 43 of 50 | 0 | 27 of 66 |
| Fatigue with a margin of 1.1 | 0.008 | 41 of 50 | 0.000 | 32 of 66 |

**Check: the same search with the room to carriage-top left out.** The strip may then touch
the ceiling, and the search no longer avoids the force on it. Pull 80 to 470 N, as before.

| Strip | Best design found | Room bottom (mm) | Fatigue with margin | Bearing / C0r | Force on the ceiling (whole carriage) | Other limits met? |
| --- | --- | --- | --- | --- | --- | --- |
| 0.25 mm | 80 N, rollers 2/3 0.50 mm towards the carriage end, 0.06 mm down | -0.004 | 1.000 | 0.30 | 55 N | no: room bottom (fatigue on the limit) |
| 0.20 mm | 80 N, rollers 2/3 0.50 mm up | 0.103 | 0.94 | 0.19 | 38 N | **yes** |

- This confirms that the room to carriage-top is the blocking limit. **For the 0.20 mm strip it is
  the only one:** every other limit passes once the strip may lie on the ceiling.
- For the 0.25 mm strip the ceiling is not the only problem. The strip also touches carriage-bottom,
  and fatigue is on the limit.
- Both best designs sit at the edge of the search range (pull 80 N; for 0.20 mm also rollers 2/3
  at +0.5 mm up). A wider range may give more margin. This was not run.
- The strip then presses on the ceiling with 38 N (0.20 mm) and slides on it. Wear and friction
  are not modelled.

**A separate check fails too, as before.** The 3D model of the preload hole (countersunk screw)
gives a permanent strain far above the 0.2 % rule: 75 times the limit for 0.25 mm at 80 N, 123
times for 0.20 mm at 135 N. The default design without the middle roller gave 195 times. The
optimizer does not search over this check. The sheet model of the same hole passes.

## Ways out (not modelled yet)

- **A middle roller at rollers 2 and 3 as well**, or a hold-down roller above the strip behind
  roller 2. Either one turns the middle of the strip level. The edge rollers 2 alone cannot.
- **More room under carriage-top.** The ceiling is at z 53.5, 2 mm above the top of rollers 2.
  A free strip at 470 N needs about 0.8 mm more (0.25 mm strip) or 0.25 mm more (0.20 mm strip).
- **Let the strip slide on the ceiling on purpose.** For the 0.20 mm strip this passes every
  other limit (see the check above). It is outside the 0.1 mm rule asked for, and wear and
  friction are not modelled.

## Work done

- The 3D strip model has an optional third sleeve at rollers 1 and 4 (input "Rollers 1 and 4: a
  third roller in the middle of the width"). Carriage-top gets a pocket for it like the edge
  pockets. Rollers 2 and 3 are unchanged.
- The optimizer reports, for each limit, the miss at the best design, the smallest miss of any
  run, and how many runs fail it. The page names the limit that blocks most.
- The pull search now starts at 80 N instead of 150 N.
- The simplified model of the web page has the middle roller as one more input.
- Results: `modules/compact-stage/simulation/results/strip-seal-design/middle-roller-t0.25/` and
  `middle-roller-t0.20/` (`summary.md` in each).

## Not confirmed

- The same items as in the summary of each run: the fatigue data of the strip steel, the magnet
  pull, the round sleeve ends, the wiper data. The steel strip is not measured yet.
- The middle pocket in carriage-top is taken as 26 mm wide, like the edge pockets. It is not in
  the CAD yet.
- The search is a local pattern search. It ran 80 to 310 N and moved rollers 2/3 by up to 2 mm.
  The free-strip runs at 470 N show that the far end of the pull range does not meet the room to
  carriage-top either. Roller positions at the far corners of the range were not run.

## Next Steps

1. Niels Bosmans chooses a way out: a middle roller at rollers 2 and 3, a hold-down roller, or
   more room under carriage-top.
2. Add the chosen one to the tool and optimize again.
3. Look at the preload hole in 3D separately: it fails at every pull tried.

<details>
<summary>Technical notes</summary>

- Case: `modules/compact-stage/simulation/cases/strip-seal-design/`. Tool version 1.2.
- Commands (from the repository root, with `DOQS_RESULTS_DIR` set to the results folder):
  `python modules/compact-stage/simulation/cases/strip-seal-design/run.py --optimize --set r1_middle=true --set t=0.25 --set gap_min=0.1`,
  and the same with `t=0.2`. Run times 3075 s and 4583 s on four cores.
- The quarter model holds half of the middle sleeve on the symmetry cut. Its force is doubled.
- Check without the middle roller, default design: the same numbers as the committed
  `results/strip-seal-design/summary.md` (bump +0.499 mm, stress 986 MPa, fatigue 1.312 without margin).
- Free-strip runs: the carriage contact switched off, best inputs otherwise. 0.25 mm, 80 N: the
  middle top reaches z 57.29 at the carriage middle. 470 N: 0.25 mm z 54.23 at x 85, 0.20 mm z
  53.63 at x 80 (x from the carriage end face; the middle is at x 105).
- Web model: grid pull 70 to 430 N (6 values), middle roller off and on. Build 8750 s with two
  workers. On the 54 test points: without the middle roller the fatigue value is 1.1 % off on
  average and 2.6 % at worst (as before). With it 4.3 % and 11 %. `node web/check_model.mjs`
  passes, with two new checks for the middle roller (77.1 N on the middle sleeve, bump -0.017 mm;
  the full model gives 79.3 N and -0.019 mm). The page opens in Chromium with no errors, with the
  middle roller off and on.
- Grid check, middle roller on, default design: mesh 2.0 (grid 82 × 67) against 1.5 (110 × 68).
  Fatigue value -1.5 %, highest stress +2.0 %, bearing load -2.6 %, force on the middle roller
  -2.6 %, on rollers 2 +4.1 %, bump at rollers 1 changes by 0.004 mm. The main results change by
  4 % or less, so mesh 2.0 is fine. The carriage forces change more (top -4.8 %, bottom -14 %).
- Check without the room to carriage-top: a copy of the optimizer that drops this limit and the
  force on carriage-top from the cost. Otherwise the same search. 53 runs (0.25 mm) and 47 runs
  (0.20 mm). The script is not in the repository.

</details>
