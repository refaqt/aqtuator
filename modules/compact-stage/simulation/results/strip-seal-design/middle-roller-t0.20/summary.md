# Seal strip design: result

Design: strip 0.2 mm (301), pull 135 N, rollers 2/3 moved +0.50 mm along the travel and +0.44 mm in height. Rollers 1 and 4 have a third roller in the middle of the width. Room wanted to the carriage: 0.1 mm. This is the result of the optimization.

## Limits

| Limit | Value | Allowed | Result |
| --- | --- | --- | --- |
| Room to carriage-top | -0.000 mm | at least 0.1 mm | **FAIL** |
| Room to carriage-bottom | 0.106 mm | at least 0.1 mm | pass |
| Highest stress / yield strength | 0.356  | at most 1.0  | pass |
| Fatigue: Goodman amplitude / limit, with a margin of 1.1 | 1.000  | at most 1.0  | **FAIL** |
| Load per roller bearing / static rating (NSK F692ZZ, 98 N) | 0.220  | at most 1.0  | pass |
| Preload hole in 3D: largest permanent strain / 0.2 % (the measure of the proof strength) | 123.002  | at most 1.0  | **FAIL** |
| Preload hole, sheet model (2D): largest permanent strain / 0.2 % | 0.000  | at most 1.0  | pass |
| Wiper pushes the strip down | 0.018 mm | at most 0.1 mm | pass |

## Strip (3D model)

- Across the width, the strip middle is -0.02 mm against the roller line at rollers 1 and 4, and -0.21 mm at rollers 2 and 3. Between the middle roller and an edge roller the strip rises 0.12 mm at most above the edge roller line.
- Room to carriage-top -0.00 mm, to carriage-bottom 0.11 mm (0 means the strip touches). The smallest room to carriage-top is 70 mm from the carriage end face and 12 mm from the middle of the stage; to carriage-bottom 24 mm and 85 mm.
- Force per roller sleeve: 30 N (rollers 1, 4), 43 N (rollers 2, 3). 40 N (middle roller of rollers 1, 4). Per bearing: 22 N.
- Direction of the force of the strip on a sleeve: roller 1 -9°, roller 2 +13° from vertical (+: towards the carriage middle).
- Highest stress 702 MPa, 48.4 mm from the carriage end face and +16.5 mm from the inner end of the roller sleeve. Within 1 mm of a sleeve end 651 MPa, elsewhere 702 MPa. Sleeve ends rounded with 0.5 mm (not confirmed).
- Fatigue amplitude 753 MPa against a limit of 828 MPa, worst at y = 168 mm.
- On the wiper line the strip middle is 1.04 mm below the base top.

## Preload hole in 3D (countersunk screw)

- Highest stress under load 2497 MPa; yield strength 1975 MPa.
- Largest permanent strain 24.60 % (limit 0.2 %). The hole stays 12 µm longer after the load is taken away (86 µm under load).
- The hole edge at the screw goes down 549 µm under load and stays 217 µm down. The cone touches the edge over ±24°.
- Verdict: the hole deforms permanently.
- Why: the 45° cone pushes the edge outwards and down with the same force. Between the hole and the countersink edge in the base (4.61 mm from the screw axis) the strip has no support.
- Left out: the 7° slope of the ramp, the end clamp on top, the slots round the clamp bosses, friction.

## Preload hole, sheet model (2D)

- Highest contact pressure 1849 MPa (Hertz formula 1685 MPa); yield strength 1975 MPa.
- Largest permanent strain 0.000 % (limit 0.2 %). The hole stays 0.39 µm longer after the load is taken away.
- Verdict: no permanent deformation of the hole by the 0.2 % rule.
- The 45° cone first touches the top corner of the hole. Estimate: the corner is pressed flat over about 0.06 mm. This is a local mark, and only an estimate.

## Wiper

- felt-firm: pushes the strip down 0.018 mm at most; force 4.5 N and friction 1.3 N per wiper.

## Optimization

- 66 model runs. Search range: pull 80 to 470 N, rollers 2/3 along the travel -4.0 to +6.0 mm, in height -2.0 to +1.0 mm.
- The CAD geometry is not checked: check pockets and walls after the change.
- Limits still not met: gap_top, fatigue.

### Which limit blocks most

Miss at the best design: how far it misses the limit (mm for the room, a ratio for the others), and that miss as a share of the limit. Closest in the search: the smallest miss of any design the search ran, so 0 means some design met this limit on its own.

| Limit | Miss at the best design | Share of the limit | Closest in the search | Runs that fail it |
| --- | --- | --- | --- | --- |
| room to carriage-top | 0.100 | 100% | 0.100 | 66 of 66 |
| fatigue with a margin of 1.1 | 0.000 | 0% | 0.000 | 32 of 66 |
| room to carriage-bottom | 0.000 | 0% | 0.000 | 27 of 66 |
| stress / yield strength | 0.000 | 0% | 0.000 | 0 of 66 |
| load per roller bearing | 0.000 | 0% | 0.000 | 0 of 66 |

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

Run time 4583 s. Model: strip3d 1.2, grid [82, 67]; Gmsh 4.15.2, CalculiX 2.24.
