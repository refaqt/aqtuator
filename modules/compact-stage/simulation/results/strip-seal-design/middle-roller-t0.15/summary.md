# Seal strip design: result

Design: strip 0.15 mm (301), pull 70 N, rollers 2/3 moved +1.25 mm along the travel and +0.47 mm in height. Rollers 1 and 4 have a third roller in the middle of the width. Room wanted to the carriage: 0.1 mm. This is the result of the optimization.

## Limits

| Limit | Value | Allowed | Result |
| --- | --- | --- | --- |
| Room to carriage-top | -0.000 mm | at least 0.1 mm | **FAIL** |
| Room to carriage-bottom | 0.102 mm | at least 0.1 mm | pass |
| Highest stress / yield strength | 0.271  | at most 1.0  | pass |
| Fatigue: Goodman amplitude / limit, with a margin of 1.1 | 0.704  | at most 1.0  | pass |
| Load per roller bearing / static rating (NSK F692ZZ, 98 N) | 0.100  | at most 1.0  | pass |
| Preload hole in 3D: largest permanent strain / 0.2 % (the measure of the proof strength) | 22.659  | at most 1.0  | **FAIL** |
| Preload hole, sheet model (2D): largest permanent strain / 0.2 % | 0.000  | at most 1.0  | pass |
| Wiper pushes the strip down | 0.036 mm | at most 0.1 mm | pass |

## Strip (3D model)

- Across the width, the strip middle is -0.03 mm against the roller line at rollers 1 and 4, and -0.18 mm at rollers 2 and 3. Between the middle roller and an edge roller the strip rises 0.10 mm at most above the edge roller line.
- Room to carriage-top -0.00 mm, to carriage-bottom 0.10 mm (0 means the strip touches). The smallest room to carriage-top is 70 mm from the carriage end face and 0 mm from the middle of the stage; to carriage-bottom 24 mm and 85 mm.
- Force per roller sleeve: 14 N (rollers 1, 4), 20 N (rollers 2, 3). 19 N (middle roller of rollers 1, 4). Per bearing: 10 N.
- Direction of the force of the strip on a sleeve: roller 1 -9°, roller 2 +14° from vertical (+: towards the carriage middle).
- Highest stress 535 MPa, 49.0 mm from the carriage end face and +1.5 mm from the inner end of the roller sleeve. Within 1 mm of a sleeve end 506 MPa, elsewhere 535 MPa. Sleeve ends rounded with 0.5 mm (not confirmed).
- Fatigue amplitude 578 MPa against a limit of 903 MPa, worst at y = 168 mm.
- On the wiper line the strip middle is 0.96 mm below the base top.

## Preload hole in 3D (countersunk screw)

- Highest stress under load 2258 MPa; yield strength 1975 MPa.
- Largest permanent strain 4.53 % (limit 0.2 %). The hole stays 4 µm longer after the load is taken away (71 µm under load).
- The hole edge at the screw goes down 489 µm under load and stays 120 µm down. The cone touches the edge over ±20°.
- Verdict: the hole deforms permanently.
- Why: the 45° cone pushes the edge outwards and down with the same force. Between the hole and the countersink edge in the base (4.66 mm from the screw axis) the strip has no support.
- Left out: the 7° slope of the ramp, the end clamp on top, the slots round the clamp bosses, friction.

## Preload hole, sheet model (2D)

- Highest contact pressure 1540 MPa (Hertz formula 1401 MPa); yield strength 1975 MPa.
- Largest permanent strain 0.000 % (limit 0.2 %). The hole stays 0.28 µm longer after the load is taken away.
- Verdict: no permanent deformation of the hole by the 0.2 % rule.
- The 45° cone first touches the top corner of the hole. Estimate: the corner is pressed flat over about 0.04 mm. This is a local mark, and only an estimate.

## Wiper

- felt-firm: pushes the strip down 0.036 mm at most; force 4.7 N and friction 1.4 N per wiper.

## Optimization

- 19 model runs. Search range: pull 50 to 470 N, rollers 2/3 along the travel -4.0 to +6.0 mm, in height -2.0 to +1.0 mm.
- The CAD geometry is not checked: check pockets and walls after the change.
- Limits still not met: gap_top.

### Which limit blocks most

Miss at the best design: how far it misses the limit (mm for the room, a ratio for the others), and that miss as a share of the limit. Closest in the search: the smallest miss of any design the search ran, so 0 means some design met this limit on its own.

| Limit | Miss at the best design | Share of the limit | Closest in the search | Runs that fail it |
| --- | --- | --- | --- | --- |
| room to carriage-top | 0.100 | 100% | 0.100 | 19 of 19 |
| room to carriage-bottom | 0.000 | 0% | 0.000 | 8 of 19 |
| fatigue with a margin of 1.1 | 0.000 | 0% | 0.000 | 0 of 19 |
| stress / yield strength | 0.000 | 0% | 0.000 | 0 of 19 |
| load per roller bearing | 0.000 | 0% | 0.000 | 0 of 19 |

Blocking most: **room to carriage-top**, and no design in the search range meets it.

## Checks of the model

- Paper test: the middle is +0.31 mm against the roller line at rollers 1 (seen: up) and -0.31 mm at rollers 2 (seen: down): agrees.
- Preload hole without yield: model 2047 MPa, Hertz formula 2131 MPa, ratio 0.96.

## Not confirmed

- The fatigue limit and the strengths are the values of the Alleima 11R51 data as used by the old fatigue tool. The plastic strain at the tensile strength (1 %) is an assumption.
- The magnet pull under the strip edges (0.005 N/mm²) is an estimate.
- The steel strip itself is not measured yet. Only the paper test confirms the shape across the width.
- Wiper: felt stiffness, the HEMW lip shape and the friction values are not confirmed (see the README).
- The round edge at the ends of the roller sleeves (input roller_edge_r): the CAD sleeve is a plain cut tube. See the edge study in the README for how much it matters.
- Preload hole in 3D: the countersink (9.82 mm at the base top) and the cavity edge come from the CAD logs of 2026-11-20 and 2026-11-24; the cone slides without friction.

Run time 1817 s. Model: strip3d 1.2, grid [83, 67]; Gmsh 4.15.2, CalculiX 2.21.

## Note: the search ran in two parts (added by hand, 2026-12-13)

The first search started at 270 N and the CAD roller positions. A 2-hour time limit stopped it after
47 runs, before it wrote its results. Its best design then was 72 N, rollers 2/3 +1.25 mm along the
travel and +0.50 mm up, at the smallest steps. A second search started at that design with those
steps, and found the design above in 19 more runs. The table "Which limit blocks most" counts only
those 19 runs.

Over all 66 runs:

| Limit | Runs that fail it |
| --- | --- |
| room to carriage-top | 61 of 66 |
| room to carriage-bottom | 30 of 66 |
| fatigue with a margin of 1.1 | 6 of 66 |
| stress / yield strength | 0 of 66 |
| load per roller bearing | 0 of 66 |

The 5 runs that keep 0.1 mm of room to carriage-top all have rollers 2/3 at the CAD height (150 to
310 N). In those runs the strip touches carriage-bottom. So no run keeps 0.1 mm of room to both
carriage halves at once. At the best design the strip lies on carriage-top with 9.6 N (whole carriage).

The wiper model in CalculiX 2.21 stopped its two sliding jobs at a press-in of 0.625 mm. The felt is
pressed 0.5 mm, so the wiper result is inside the range that was solved.
