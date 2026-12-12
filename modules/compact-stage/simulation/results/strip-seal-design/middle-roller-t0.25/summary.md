# Seal strip design: result

Design: strip 0.25 mm (301), pull 80 N, rollers 2/3 moved -0.12 mm along the travel and +0.00 mm in height. Rollers 1 and 4 have a third roller in the middle of the width. Room wanted to the carriage: 0.1 mm. This is the result of the optimization.

## Limits

| Limit | Value | Allowed | Result |
| --- | --- | --- | --- |
| Room to carriage-top | -0.000 mm | at least 0.1 mm | **FAIL** |
| Room to carriage-bottom | -0.006 mm | at least 0.1 mm | **FAIL** |
| Highest stress / yield strength | 0.354  | at most 1.0  | pass |
| Fatigue: Goodman amplitude / limit, with a margin of 1.1 | 1.008  | at most 1.0  | **FAIL** |
| Load per roller bearing / static rating (NSK F692ZZ, 98 N) | 0.312  | at most 1.0  | pass |
| Preload hole in 3D: largest permanent strain / 0.2 % (the measure of the proof strength) | 75.535  | at most 1.0  | **FAIL** |
| Preload hole, sheet model (2D): largest permanent strain / 0.2 % | 0.000  | at most 1.0  | pass |
| Wiper pushes the strip down | 0.011 mm | at most 0.1 mm | pass |

## Strip (3D model)

- Across the width, the strip middle is -0.02 mm against the roller line at rollers 1 and 4, and -0.15 mm at rollers 2 and 3. Between the middle roller and an edge roller the strip rises 0.12 mm at most above the edge roller line.
- Room to carriage-top -0.00 mm, to carriage-bottom -0.01 mm (0 means the strip touches). The smallest room to carriage-top is 75 mm from the carriage end face and 93 mm from the middle of the stage; to carriage-bottom 24 mm and 85 mm.
- Force per roller sleeve: 35 N (rollers 1, 4), 44 N (rollers 2, 3). 61 N (middle roller of rollers 1, 4). Per bearing: 31 N.
- Direction of the force of the strip on a sleeve: roller 1 -9°, roller 2 +13° from vertical (+: towards the carriage middle).
- Highest stress 698 MPa, 15.0 mm from the carriage end face and +31.5 mm from the inner end of the roller sleeve. Within 1 mm of a sleeve end 626 MPa, elsewhere 698 MPa. Sleeve ends rounded with 0.5 mm (not confirmed).
- Fatigue amplitude 710 MPa against a limit of 775 MPa, worst at y = 168 mm.
- On the wiper line the strip middle is 1.11 mm below the base top.

## Preload hole in 3D (countersunk screw)

- Highest stress under load 2147 MPa; yield strength 1975 MPa.
- Largest permanent strain 15.11 % (limit 0.2 %). The hole stays 0 µm longer after the load is taken away (18 µm under load).
- The hole edge at the screw goes down 179 µm under load and stays 12 µm down. The cone touches the edge over ±10°.
- Verdict: the hole deforms permanently.
- Why: the 45° cone pushes the edge outwards and down with the same force. Between the hole and the countersink edge in the base (4.56 mm from the screw axis) the strip has no support.
- Left out: the 7° slope of the ramp, the end clamp on top, the slots round the clamp bosses, friction.

## Preload hole, sheet model (2D)

- Highest contact pressure 1287 MPa (Hertz formula 1160 MPa); yield strength 1975 MPa.
- Largest permanent strain 0.000 % (limit 0.2 %). The hole stays 0.19 µm longer after the load is taken away.
- Verdict: no permanent deformation of the hole by the 0.2 % rule.
- The 45° cone first touches the top corner of the hole. Estimate: the corner is pressed flat over about 0.05 mm. This is a local mark, and only an estimate.

## Wiper

- felt-firm: pushes the strip down 0.011 mm at most; force 4.2 N and friction 1.2 N per wiper.

## Optimization

- 50 model runs. Search range: pull 80 to 470 N, rollers 2/3 along the travel -4.0 to +6.0 mm, in height -2.0 to +1.0 mm.
- The CAD geometry is not checked: check pockets and walls after the change.
- Limits still not met: gap_top, gap_bottom, fatigue.

### Which limit blocks most

Miss at the best design: how far it misses the limit (mm for the room, a ratio for the others), and that miss as a share of the limit. Closest in the search: the smallest miss of any design the search ran, so 0 means some design met this limit on its own.

| Limit | Miss at the best design | Share of the limit | Closest in the search | Runs that fail it |
| --- | --- | --- | --- | --- |
| room to carriage-bottom | 0.106 | 106% | 0.000 | 43 of 50 |
| room to carriage-top | 0.100 | 100% | 0.100 | 50 of 50 |
| fatigue with a margin of 1.1 | 0.008 | 1% | 0.000 | 41 of 50 |
| stress / yield strength | 0.000 | 0% | 0.000 | 0 of 50 |
| load per roller bearing | 0.000 | 0% | 0.000 | 0 of 50 |

Blocking most: **room to carriage-bottom**.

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

Run time 3075 s. Model: strip3d 1.2, grid [82, 67]; Gmsh 4.15.2, CalculiX 2.24.
