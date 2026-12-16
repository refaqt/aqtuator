# Seal strip design: result

Design: strip 0.25 mm (301), pull 450 N, rollers 2/3 moved +4.62 mm along the travel and -0.50 mm in height, rollers 1/4 0.53 mm above the base top. Rollers 1 and 4 have a third roller in the middle of the width. Room wanted to the carriage: 0.1 mm. This is the result of the optimization.

## Limits

| Limit | Value | Allowed | Result |
| --- | --- | --- | --- |
| Room to carriage-top | 0.306 mm | at least 0.1 mm | pass |
| Room to carriage-bottom | -0.005 mm | at least 0.1 mm | **FAIL** |
| Highest stress / yield strength | 0.334  | at most 1.0  | pass |
| Fatigue: Goodman amplitude / limit, with a margin of 1.1 | 1.000  | at most 1.0  | **FAIL** |
| Load per roller bearing / static rating (NSK F692ZZ, 98 N) | 0.288  | at most 1.0  | pass |
| Pull the magnets must give in front of the carriage / what the magnet strip gives (1.5 N/cm² on 3 mm: 0.045 N per mm) | 5.894  | at most 1.0  | **FAIL** |
| Strip edge under the carriage: lift above the base (it must not touch the magnet strips there) | 0.018 mm | at least 0.0 mm | pass |

## Strip (3D model)

- Across the width, the strip middle is -0.00 mm against the roller line at rollers 1 and 4, and -0.29 mm at rollers 2 and 3. Between the middle roller and an edge roller the strip rises 0.16 mm at most above the edge roller line.
- Room to carriage-top 0.31 mm, to carriage-bottom -0.01 mm (0 means the strip touches). The smallest room to carriage-top is 105 mm from the carriage end face and 0 mm from the middle of the stage; to carriage-bottom 57 mm and 0 mm.
- Force per roller sleeve: 56 N (rollers 1, 4), 56 N (rollers 2, 3). 53 N (middle roller of rollers 1, 4). Per bearing: 28 N.
- The strip edge is held on the magnet strips from the end clamp to the carriage end face. For this the magnets must pull with up to 0.265 N per mm of strip length in front of the carriage, 5.9 times what the magnet strip gives (0.045 N per mm: 1.5 N/cm² on 3 mm), and 9 N in total for one edge at one carriage end.
- Under the carriage the strip edge is 0.018 mm above the base at the lowest place, 2.0 mm from the carriage end face (0 or less: it touches the magnet strips).
- Direction of the force of the strip on a sleeve: roller 1 -9°, roller 2 +9° from vertical (+: towards the carriage middle).
- Highest stress 659 MPa, 13.0 mm from the carriage end face and +2.1 mm from the inner end of the roller sleeve. Within 1 mm of a sleeve end 607 MPa, elsewhere 659 MPa. Sleeve ends rounded with 0.5 mm (not confirmed).
- Fatigue amplitude 705 MPa against a limit of 775 MPa, worst at y = 168 mm.
- On the wiper line the strip middle is 0.28 mm below the base top.

## Optimization

- 150 model runs, 59 of them with the full model (the others: the rough search on a coarse grid). Search range: pull 50 to 470 N, rollers 2/3 along the travel -4.0 to +6.0 mm, in height -2.0 to +1.0 mm, rollers 1/4 0.00 to 1.00 mm above the base top.
- The CAD geometry is not checked: check pockets and walls after the change.
- Limits still not met: gap_bottom, fatigue, magnet.

### Which limit blocks most

Miss at the best design: how far it misses the limit (mm for the room, a ratio for the others), and that miss as a share of the limit. Closest in the search: the smallest miss of any design the search ran, so 0 means some design met this limit on its own.

| Limit | Miss at the best design | Share of the limit | Closest in the search | Runs that fail it |
| --- | --- | --- | --- | --- |
| magnet pull in front of the carriage (miss: ln of needed / given) | 1.774 | 177% | 1.765 | 59 of 59 |
| room to carriage-bottom | 0.105 | 105% | 0.000 | 58 of 59 |
| fatigue with a margin of 1.1 | 0.000 | 0% | 0.000 | 20 of 59 |
| room to carriage-top | 0.000 | 0% | 0.000 | 1 of 59 |
| stress / yield strength | 0.000 | 0% | 0.000 | 0 of 59 |
| load per roller bearing | 0.000 | 0% | 0.000 | 0 of 59 |
| strip edge clear of the base under the carriage (miss: contact depth / 0.01 mm) | 0.000 | 0% | 0.000 | 1 of 59 |

Blocking most: **magnet pull in front of the carriage (miss: ln of needed / given)**, and no design in the search range meets it.

## Checks of the model


## Not confirmed

- The fatigue limit and the strengths are the values of the Alleima 11R51 data as used by the old fatigue tool. The plastic strain at the tensile strength (1 %) is an assumption.
- The magnet pull under the strip edges (1.5 N/cm² on a 3 mm magnet strip) is the value of Niels Bosmans (2026-12-15); no data sheet of the magnet strip is in the repository. The model holds the strip edge on the magnet strips in front of the carriage; under the carriage the magnets pull with this value, fading to nothing at 1 mm lift (an assumption).
- The steel strip itself is not measured yet. Only the paper test confirms the shape across the width.
- Wiper: felt stiffness, the HEMW lip shape and the friction values are not confirmed (see the README).
- The round edge at the ends of the roller sleeves (input roller_edge_r): the CAD sleeve is a plain cut tube. See the edge study in the README for how much it matters.
- Preload bolt: the head size and offset (NBK SLEC-M4-B, 7 mm, 0.4 mm) and the slot come from the CAD parameters; the cavity edge from the CAD log of 2026-11-24. The head is rigid and the slot side slides on it without friction.

Run time 770 s. Model: strip3d 1.6, grid [84, 67]; Gmsh 4.15.2, CalculiX 2.24.
