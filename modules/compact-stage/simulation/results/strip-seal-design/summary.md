# Seal strip design: result

Design: strip 0.15 mm (301), pull 170 N, rollers 2/3 moved +6.00 mm along the travel and +0.00 mm in height, rollers 1/4 0.60 mm above the base top. Rollers 1 and 4 have a third roller in the middle of the width. Room wanted to the carriage: 0.2 mm. 

## Limits

| Limit | Value | Allowed | Result |
| --- | --- | --- | --- |
| Room to carriage-top | 0.324 mm | at least 0.2 mm | pass |
| Room to carriage-bottom | 0.214 mm | at least 0.2 mm | pass |
| Highest stress / yield strength | 0.323  | at most 1.0  | pass |
| Fatigue: Goodman amplitude / limit, with a margin of 1.1 | 0.792  | at most 1.0  | pass |
| Load per roller bearing / static rating (NSK F692ZZ, 98 N) | 0.133  | at most 1.0  | pass |
| Pull the magnets must give in front of the carriage / what the magnet strip gives (1.5 N/cm² on 3 mm: 0.045 N per mm) | 0.883  | at most 1.0  | pass |
| Strip edge under the carriage: lift above the base (it must not touch the magnet strips there) | 0.019 mm | at least 0.0 mm | pass |
| Preload bolt slot in 3D: largest permanent strain / 0.2 % (the measure of the proof strength) | 367.352  | at most 1.0  | **FAIL** |
| Preload bolt slot, sheet model (2D): largest permanent strain / 0.2 % | 12.516  | at most 1.0  | **FAIL** |
| Wiper pushes the strip down | 0.243 mm | at most 0.1 mm | **FAIL** |

## Strip (3D model)

- Across the width, the strip middle is -0.00 mm against the roller line at rollers 1 and 4, and -0.37 mm at rollers 2 and 3. Between the middle roller and an edge roller the strip rises 0.13 mm at most above the edge roller line.
- Room to carriage-top 0.32 mm, to carriage-bottom 0.21 mm (0 means the strip touches). The smallest room to carriage-top is 85 mm from the carriage end face and 0 mm from the middle of the stage; to carriage-bottom 59 mm and 0 mm.
- Force per roller sleeve: 20 N (rollers 1, 4), 26 N (rollers 2, 3). 14 N (middle roller of rollers 1, 4). Per bearing: 13 N.
- The strip edge is held on the magnet strips from the end clamp to the carriage end face. For this the magnets must pull with up to 0.040 N per mm of strip length in front of the carriage, 0.9 times what the magnet strip gives (0.045 N per mm: 1.5 N/cm² on 3 mm), and 1 N in total for one edge at one carriage end.
- Under the carriage the strip edge is 0.019 mm above the base at the lowest place, 2.0 mm from the carriage end face (0 or less: it touches the magnet strips).
- Direction of the force of the strip on a sleeve: roller 1 -10°, roller 2 +8° from vertical (+: towards the carriage middle).
- Highest stress 638 MPa, 54.3 mm from the carriage end face and +1.5 mm from the inner end of the roller sleeve. Within 1 mm of a sleeve end 603 MPa, elsewhere 638 MPa. Sleeve ends rounded with 0.5 mm (not confirmed).
- Fatigue amplitude 650 MPa against a limit of 903 MPa, worst at y = 168 mm.
- On the wiper line the strip middle is 0.15 mm below the base top.
- Each strip end is drawn in 1.49 mm from the flat strip, mostly when the strip is laid into the carriage.
- Bolt travel from 0 N to 170 N: 0.116 mm at each strip end, 0.232 mm for both ends. One bolt gives 0.80 mm, so this is 14 % of its stroke. Left out: friction of the strip on the base and the magnets.

## Preload bolt slot in 3D (eccentric bolt)

- Head 7 mm at a turn of 90° from mid-stroke; slot 7.4 mm along the strip; 4.28 mm of strip between the strip end and the slot.
- Highest stress under load 2552 MPa; yield strength 1975 MPa.
- Largest permanent strain 73.47 % (limit 0.2 %). The slot stays 38 µm longer after the load is taken away (68 µm under load).
- The slot edge at the head lifts 46 µm under load and stays 25 µm up. The head touches the slot side over 1.10 mm.
- Verdict: the slot deforms permanently.
- Why the edge lifts: the strip slopes about 20° at the head, so the upright head pushes on its lower corner. Over the counterbore (4.20 mm round the screw axis) the strip has no support.
- Left out: friction, the end clamp on top (loose while the bolt is set), the stress of bending the strip onto the ramp.

## Preload bolt slot, sheet model (2D)

- Highest contact pressure 2596 MPa (Hertz formula for a cylinder on a flat edge 3338 MPa); yield strength 1975 MPa.
- Largest permanent strain 2.503 % (limit 0.2 %). The slot stays 3.03 µm longer after the load is taken away.
- Verdict: the slot deforms permanently.
- The sheet model has no slope: the load is spread evenly over the thickness. The 3D model has the slope, so its contact is on the lower corner only.

## Wiper

- felt-firm: pushes the strip down 0.243 mm at most; force 16.9 N and friction 5.0 N per wiper.

## Checks of the model

- Page server: a second server on the same port did not start; the ping gives the code on disk (stale: False).
- Search with a trap: one start stops in the trap (cost 0.70); the scan and 4 starts find the deeper best (cost 0.40, 331 runs).
- Paper test: the middle is +0.31 mm against the roller line at rollers 1 (seen: up) and -0.31 mm at rollers 2 (seen: down): agrees.
- Strip edge in front of the carriage (coarse grid, 0.25 mm at 270 N): held, it lifts 0.002 mm and the magnets must pull up to 0.74 N per mm in front of the carriage; not held, it lifts 0.16 mm. Lowest point under the wiper: 0.956 mm in the figure across the width, 0.956 mm as key number: agrees. The page gets the hold data: yes.
- Preload bolt without yield: model 3176 MPa, Hertz formula 3338 MPa, ratio 0.95.

## Not confirmed

- The fatigue limit and the strengths are the values of the Alleima 11R51 data as used by the old fatigue tool. The plastic strain at the tensile strength (1 %) is an assumption.
- The magnet pull under the strip edges (1.5 N/cm² on a 3 mm magnet strip) is the value of Niels Bosmans (2026-12-15); no data sheet of the magnet strip is in the repository. The model holds the strip edge on the magnet strips in front of the carriage; under the carriage the magnets pull with this value, fading to nothing at 1 mm lift (an assumption).
- The steel strip itself is not measured yet. Only the paper test confirms the shape across the width.
- Wiper: felt stiffness, the HEMW lip shape and the friction values are not confirmed (see the README).
- The round edge at the ends of the roller sleeves (input roller_edge_r): the CAD sleeve is a plain cut tube. See the edge study in the README for how much it matters.
- Preload bolt: the head size and offset (NBK SLEC-M4-B, 7 mm, 0.4 mm) and the slot come from the CAD parameters; the cavity edge from the CAD log of 2026-11-24. The head is rigid and the slot side slides on it without friction.

Run time 1311 s. Model: strip3d 1.6, grid [84, 67]; Gmsh 4.15.2, CalculiX 2.23.
