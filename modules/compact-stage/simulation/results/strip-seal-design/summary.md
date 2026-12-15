# Seal strip design: result

Design: strip 0.25 mm (301), pull 270 N, rollers 2/3 moved +0.00 mm along the travel and +0.00 mm in height. Rollers 1 and 4 have a third roller in the middle of the width. Room wanted to the carriage: 0.2 mm. 

## Limits

| Limit | Value | Allowed | Result |
| --- | --- | --- | --- |
| Room to carriage-top | -0.000 mm | at least 0.2 mm | **FAIL** |
| Room to carriage-bottom | 1.030 mm | at least 0.2 mm | pass |
| Highest stress / yield strength | 0.420  | at most 1.0  | pass |
| Fatigue: Goodman amplitude / limit, with a margin of 1.1 | 1.282  | at most 1.0  | **FAIL** |
| Load per roller bearing / static rating (NSK F692ZZ, 98 N) | 0.402  | at most 1.0  | pass |
| Preload bolt slot in 3D: largest permanent strain / 0.2 % (the measure of the proof strength) | 297.927  | at most 1.0  | **FAIL** |
| Preload bolt slot, sheet model (2D): largest permanent strain / 0.2 % | 6.619  | at most 1.0  | **FAIL** |
| Wiper pushes the strip down | 0.010 mm | at most 0.1 mm | pass |

## Strip (3D model)

- Across the width, the strip middle is -0.02 mm against the roller line at rollers 1 and 4, and -0.35 mm at rollers 2 and 3. Between the middle roller and an edge roller the strip rises 0.13 mm at most above the edge roller line.
- Room to carriage-top -0.00 mm, to carriage-bottom 1.03 mm (0 means the strip touches). The smallest room to carriage-top is 75 mm from the carriage end face and 22 mm from the middle of the stage; to carriage-bottom 58 mm and 71 mm.
- Force per roller sleeve: 64 N (rollers 1, 4), 79 N (rollers 2, 3). 63 N (middle roller of rollers 1, 4). Per bearing: 39 N.
- The strip edge is held on the magnet strips from the end clamp to the front of rollers 1. For this the magnets must pull with up to 0.94 N per mm of strip length in front of the carriage, and 28 N in total for one edge at one carriage end (with the peak near rollers 1). The estimate of the magnet strip is 0.015 N per mm (not confirmed).
- Direction of the force of the strip on a sleeve: roller 1 -9°, roller 2 +12° from vertical (+: towards the carriage middle).
- Highest stress 830 MPa, 47.7 mm from the carriage end face and +2.1 mm from the inner end of the roller sleeve. Within 1 mm of a sleeve end 770 MPa, elsewhere 830 MPa. Sleeve ends rounded with 0.5 mm (not confirmed).
- Fatigue amplitude 904 MPa against a limit of 775 MPa, worst at y = 168 mm.
- On the wiper line the strip middle is 1.02 mm below the base top.

## Preload bolt slot in 3D (eccentric bolt)

- Head 7 mm at a turn of 90° from mid-stroke; slot 7.4 mm along the strip; 4.28 mm of strip between the strip end and the slot.
- Highest stress under load 2500 MPa; yield strength 1975 MPa.
- Largest permanent strain 59.59 % (limit 0.2 %). The slot stays 42 µm longer after the load is taken away (68 µm under load).
- The slot edge at the head lifts 23 µm under load and stays 17 µm up. The head touches the slot side over 1.10 mm.
- Verdict: the slot deforms permanently.
- Why the edge lifts: the strip slopes about 20° at the head, so the upright head pushes on its lower corner. Over the counterbore (4.20 mm round the screw axis) the strip has no support.
- Left out: friction, the end clamp on top (loose while the bolt is set), the stress of bending the strip onto the ramp.

## Preload bolt slot, sheet model (2D)

- Highest contact pressure 2697 MPa (Hertz formula for a cylinder on a flat edge 3258 MPa); yield strength 1975 MPa.
- Largest permanent strain 1.324 % (limit 0.2 %). The slot stays 2.14 µm longer after the load is taken away.
- Verdict: the slot deforms permanently.
- The sheet model has no slope: the load is spread evenly over the thickness. The 3D model has the slope, so its contact is on the lower corner only.

## Wiper

- felt-firm: pushes the strip down 0.010 mm at most; force 4.7 N and friction 1.4 N per wiper.

## Checks of the model

- Paper test: the middle is +0.31 mm against the roller line at rollers 1 (seen: up) and -0.31 mm at rollers 2 (seen: down): agrees.
- Strip edge in front of rollers 1 (coarse grid): held, it lifts 0.003 mm and the magnets must pull up to 0.72 N per mm in front of the carriage; not held, it lifts 0.17 mm. Lowest point under the wiper: 0.955 mm in the figure across the width, 0.955 mm as key number: agrees.
- Preload bolt without yield: model 3139 MPa, Hertz formula 3258 MPa, ratio 0.96.

## Not confirmed

- The fatigue limit and the strengths are the values of the Alleima 11R51 data as used by the old fatigue tool. The plastic strain at the tensile strength (1 %) is an assumption.
- The magnet pull under the strip edges (0.005 N/mm²) is an estimate. The model holds the strip edge on the magnet strips in front of rollers 1; whether the real magnets give the pull named above is not confirmed.
- The steel strip itself is not measured yet. Only the paper test confirms the shape across the width.
- Wiper: felt stiffness, the HEMW lip shape and the friction values are not confirmed (see the README).
- The round edge at the ends of the roller sleeves (input roller_edge_r): the CAD sleeve is a plain cut tube. See the edge study in the README for how much it matters.
- Preload bolt: the head size and offset (NBK SLEC-M4-B, 7 mm, 0.4 mm) and the slot come from the CAD parameters; the cavity edge from the CAD log of 2026-11-24. The head is rigid and the slot side slides on it without friction.

Run time 1146 s. Model: strip3d 1.4, grid [82, 67]; Gmsh 4.15.2, CalculiX 2.24.

<!-- sim-results:start (generated by doqs sim run) -->

Run: 2026-12-15T11:32:47Z, stage `all`, model `default`, commit `5e29580d96`.

| Criterion | Result | Limit | Requirement | Pass |
| --------- | ------ | ----- | ----------- | ---- |
| Room between the strip and carriage-top | -0.0002 | min 0.2 |  | **no** |
| Room between the strip and carriage-bottom | 1.03 | min 0.2 |  | yes |
| Highest stress / yield strength | 0.4205 | max 1.0 |  | yes |
| Fatigue: Goodman amplitude / limit, with a margin of 1.1 | 1.2825 | max 1.0 |  | **no** |
| Load per roller bearing / static rating | 0.4018 | max 1.0 |  | yes |
| Preload bolt slot in 3D: largest permanent strain / 0.2 % | 297.927 | max 1.0 |  | **no** |
| Preload bolt slot, sheet model (2D): largest permanent strain / 0.2 % | 6.6191 | max 1.0 |  | **no** |
| Wiper pushes the strip down (mm) | 0.0097 | max 0.1 |  | yes |
| Paper test: strip middle above the roller line at rollers 1 (mm) | 0.3099 | min 0.0 |  | yes |
| Paper test: strip middle below the roller line at rollers 2 (mm) | -0.3115 | max 0.0 |  | yes |
| Preload bolt sheet model without yield / Hertz formula | 0.9633 | min 0.9, max 1.1 |  | yes |

| Parameter | Value | Unit |
| --------- | ----- | ---- |
| strip_pull | 270 | N |
| strip_t | 0.15 | mm |
| roller_d | 10 | mm |
| sleeve_l | 18.4 | mm |
| scraper_gap | 0.2 | mm |
| felt_press | 0.5 | mm |
| preload_head_d | 7 | mm |
| preload_head_e | 0.4 | mm |
| strip_preload_slot_gap | 0.2 | mm |
| preload_screw_x | 8.25 | mm |
| preload_head_h | 3 | mm |
| preload_cbore_gap | 0.3 | mm |
| strip_end_gap | 1 | mm |
| ramp_r | 15 | mm |
| ramp_x | 10 | mm |
| preload_bulge_t | 3.5 | mm |
| preload_bulge_flat | 4 | mm |
| preload_bulge_r | 4 | mm |

<!-- sim-results:end -->
