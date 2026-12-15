# Seal strip design: result

Design: strip 0.25 mm (301), pull 470 N, rollers 2/3 moved +6.00 mm along the travel and -0.88 mm in height, rollers 1/4 0.47 mm above the base top. Rollers 1 and 4 have a third roller in the middle of the width. Rollers 2 and 3 have a third roller in the middle of the width. Room wanted to the carriage: 0.1 mm. This is the result of the optimization.

## Limits

| Limit | Value | Allowed | Result |
| --- | --- | --- | --- |
| Room to carriage-top | -0.005 mm | at least 0.1 mm | **FAIL** |
| Room to carriage-bottom | -0.022 mm | at least 0.1 mm | **FAIL** |
| Highest stress / yield strength | 0.300  | at most 1.0  | pass |
| Fatigue: Goodman amplitude / limit, with a margin of 1.1 | 0.764  | at most 1.0  | pass |
| Load per roller bearing / static rating (NSK F692ZZ, 98 N) | 0.269  | at most 1.0  | pass |
| Pull the magnets must give in front of the carriage / what the magnet strip gives (1.5 N/cm² on 3 mm: 0.045 N per mm) | 6.101  | at most 1.0  | **FAIL** |
| Strip edge under the carriage: lift above the base (it must not touch the magnet strips there) | 0.015 mm | at least 0.0 mm | pass |

## Strip (3D model)

- Across the width, the strip middle is -0.01 mm against the roller line at rollers 1 and 4, and +0.06 mm at rollers 2 and 3. Between the middle roller and an edge roller the strip rises 0.09 mm at most above the edge roller line.
- Room to carriage-top -0.00 mm, to carriage-bottom -0.02 mm (0 means the strip touches). The smallest room to carriage-top is 12 mm from the carriage end face and 30 mm from the middle of the stage; to carriage-bottom 58 mm and 88 mm.
- Force per roller sleeve: 38 N (rollers 1, 4), 0 N (rollers 2, 3). 53 N (middle roller of rollers 1, 4). 0 N (middle roller of rollers 2, 3). Per bearing: 26 N.
- The strip edge is held on the magnet strips from the end clamp to the carriage end face. For this the magnets must pull with up to 0.275 N per mm of strip length in front of the carriage, 6.1 times what the magnet strip gives (0.045 N per mm: 1.5 N/cm² on 3 mm), and 9 N in total for one edge at one carriage end.
- Under the carriage the strip edge is 0.015 mm above the base at the lowest place, 2.0 mm from the carriage end face (0 or less: it touches the magnet strips).
- Direction of the force of the strip on a sleeve: roller 1 -9°, roller 2 -0° from vertical (+: towards the carriage middle).
- Highest stress 592 MPa, 13.0 mm from the carriage end face and -53.9 mm from the inner end of the roller sleeve. Within 1 mm of a sleeve end 538 MPa, elsewhere 592 MPa. Sleeve ends rounded with 0.5 mm (not confirmed).
- Fatigue amplitude 538 MPa against a limit of 775 MPa, worst at y = 112 mm.
- On the wiper line the strip middle is 0.29 mm below the base top.

## Optimization

- 92 model runs, 18 of them with the full model (the others: the rough search on a coarse grid). Search range: pull 50 to 470 N, rollers 2/3 along the travel -4.0 to +6.0 mm, in height -2.0 to +1.0 mm, rollers 1/4 0.00 to 0.50 mm above the base top.
- The CAD geometry is not checked: check pockets and walls after the change.
- Limits still not met: gap_top, gap_bottom, magnet.

### Which limit blocks most

Miss at the best design: how far it misses the limit (mm for the room, a ratio for the others), and that miss as a share of the limit. Closest in the search: the smallest miss of any design the search ran, so 0 means some design met this limit on its own.

| Limit | Miss at the best design | Share of the limit | Closest in the search | Runs that fail it |
| --- | --- | --- | --- | --- |
| magnet pull in front of the carriage (miss: ln of needed / given) | 1.808 | 181% | 1.808 | 18 of 18 |
| room to carriage-bottom | 0.122 | 122% | 0.000 | 17 of 18 |
| room to carriage-top | 0.105 | 105% | 0.100 | 18 of 18 |
| fatigue with a margin of 1.1 | 0.000 | 0% | 0.000 | 1 of 18 |
| stress / yield strength | 0.000 | 0% | 0.000 | 0 of 18 |
| load per roller bearing | 0.000 | 0% | 0.000 | 0 of 18 |
| strip edge clear of the base under the carriage (miss: contact depth / 0.01 mm) | 0.000 | 0% | 0.000 | 1 of 18 |

Blocking most: **magnet pull in front of the carriage**, and no design in the search range meets it.

## Checks of the model


## Not confirmed

- The fatigue limit and the strengths are the values of the Alleima 11R51 data as used by the old fatigue tool. The plastic strain at the tensile strength (1 %) is an assumption.
- The magnet pull under the strip edges (1.5 N/cm² on a 3 mm magnet strip) is the value of Niels Bosmans (2026-12-15); no data sheet of the magnet strip is in the repository. The model holds the strip edge on the magnet strips in front of the carriage; under the carriage the magnets pull with this value, fading to nothing at 1 mm lift (an assumption).
- The steel strip itself is not measured yet. Only the paper test confirms the shape across the width.
- Wiper: felt stiffness, the HEMW lip shape and the friction values are not confirmed (see the README).
- The round edge at the ends of the roller sleeves (input roller_edge_r): the CAD sleeve is a plain cut tube. See the edge study in the README for how much it matters.
- Preload bolt: the head size and offset (NBK SLEC-M4-B, 7 mm, 0.4 mm) and the slot come from the CAD parameters; the cavity edge from the CAD log of 2026-11-24. The head is rigid and the slot side slides on it without friction.

Run time 656 s. Model: strip3d 1.5, grid [84, 67]; Gmsh 4.15.2, CalculiX 2.24.
