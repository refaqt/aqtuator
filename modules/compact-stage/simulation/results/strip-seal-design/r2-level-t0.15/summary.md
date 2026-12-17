# Seal strip design: result

Design: strip 0.15 mm (301), pull 170 N, rollers 2/3 moved +6.00 mm along the travel and +0.00 mm in height, rollers 1/4 0.60 mm above the base top. Rollers 1 and 4 have a third roller in the middle of the width. Room wanted to the carriage: 0.2 mm. 

## Limits

| Limit | Value | Allowed | Result |
| --- | --- | --- | --- |
| Room to carriage-top | 0.324 mm | at least 0.2 mm | pass |
| Room to carriage-bottom | 0.118 mm | at least 0.2 mm | **FAIL** |
| Highest stress / yield strength | 0.323  | at most 1.0  | pass |
| Fatigue: Goodman amplitude / limit, with a margin of 1.1 | 0.792  | at most 1.0  | pass |
| Load per roller bearing / static rating (NSK F692ZZ, 98 N) | 0.133  | at most 1.0  | pass |
| Pull the magnets must give in front of the carriage / what the magnet strip gives (1.5 N/cm² on 3 mm: 0.045 N per mm) | 0.883  | at most 1.0  | pass |
| Strip edge under the carriage: lift above the base (it must not touch the magnet strips there) | 0.019 mm | at least 0.0 mm | pass |

## Strip (3D model)

- Across the width, the strip middle is -0.00 mm against the roller line at rollers 1 and 4, and -0.37 mm at rollers 2 and 3. Between the middle roller and an edge roller the strip rises 0.13 mm at most above the edge roller line.
- Room to carriage-top 0.32 mm, to carriage-bottom 0.12 mm (0 means the strip touches). The smallest room to carriage-top is 85 mm from the carriage end face and 0 mm from the middle of the stage; to carriage-bottom 58 mm and 0 mm.
- Force per roller sleeve: 20 N (rollers 1, 4), 26 N (rollers 2, 3). 14 N (middle roller of rollers 1, 4). Per bearing: 13 N.
- The strip edge is held on the magnet strips from the end clamp to the carriage end face. For this the magnets must pull with up to 0.040 N per mm of strip length in front of the carriage, 0.9 times what the magnet strip gives (0.045 N per mm: 1.5 N/cm² on 3 mm), and 1 N in total for one edge at one carriage end.
- Under the carriage the strip edge is 0.019 mm above the base at the lowest place, 2.0 mm from the carriage end face (0 or less: it touches the magnet strips).
- Direction of the force of the strip on a sleeve: roller 1 -10°, roller 2 +8° from vertical (+: towards the carriage middle).
- Highest stress 638 MPa, 54.3 mm from the carriage end face and +1.5 mm from the inner end of the roller sleeve. Within 1 mm of a sleeve end 603 MPa, elsewhere 638 MPa. Sleeve ends rounded with 0.5 mm (not confirmed).
- Fatigue amplitude 650 MPa against a limit of 903 MPa, worst at y = 168 mm.
- On the wiper line the strip middle is 0.15 mm below the base top.

## Checks of the model


## Not confirmed

- The fatigue limit and the strengths are the values of the Alleima 11R51 data as used by the old fatigue tool. The plastic strain at the tensile strength (1 %) is an assumption.
- The magnet pull under the strip edges (1.5 N/cm² on a 3 mm magnet strip) is the value of Niels Bosmans (2026-12-15); no data sheet of the magnet strip is in the repository. The model holds the strip edge on the magnet strips in front of the carriage; under the carriage the magnets pull with this value, fading to nothing at 1 mm lift (an assumption).
- The steel strip itself is not measured yet. Only the paper test confirms the shape across the width.
- Wiper: felt stiffness, the HEMW lip shape and the friction values are not confirmed (see the README).
- The round edge at the ends of the roller sleeves (input roller_edge_r): the CAD sleeve is a plain cut tube. See the edge study in the README for how much it matters.
- Preload bolt: the head size and offset (NBK SLEC-M4-B, 7 mm, 0.4 mm) and the slot come from the CAD parameters; the cavity edge from the CAD log of 2026-11-24. The head is rigid and the slot side slides on it without friction.

Run time 0 s. Model: strip3d 1.6, grid [84, 67]; Gmsh 4.15.2, CalculiX 2.23.
