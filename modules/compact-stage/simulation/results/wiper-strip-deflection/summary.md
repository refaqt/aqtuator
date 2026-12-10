# Seal strip and wiper: push-down across the width

Written by run.py. Do not edit by hand.

## Answer

- **Before any wiper**, the strip hangs low in the middle of the slot at the wiper line: its top is 1.23 mm below the base top at y 105 mm, and 0.43 mm below at y 185 mm. The rollers hold the strip edges down up to roller 1; the middle takes a shorter path up into the carriage, has length to spare and sags. So a wiper that reaches 0.5 mm below the nominal strip top only touches near the slot edges, and the brass scraper stands well above the strip in the middle.
- **felt-soft** (Rectangle 4 x 4 mm, Felt, soft end (about 6.9 kPa at 10 %), press-in 0.50 mm, friction 0.3): It touches the strip from y 182 to 198 mm (and the same on the other side). The wiper pushes the strip down by up to **0.001 mm** at y 185 mm (strip sliding along -u of the section): within the 0.1 mm limit. Wiper force 0.6 N per wiper. Gap under the brass 0.27 to 1.73 mm across the slot.
- **felt-firm** (Rectangle 4 x 4 mm, Felt, firm end (about 41 kPa at 10 %), press-in 0.50 mm, friction 0.3): It touches the strip from y 182 to 198 mm (and the same on the other side). The wiper pushes the strip down by up to **0.008 mm** at y 185 mm (strip sliding along -u of the section): within the 0.1 mm limit. Wiper force 3.6 N per wiper. Gap under the brass 0.27 to 1.74 mm across the slot.
- **hemw-b1-0.5** (Hennig HEMW B (shape estimated from the drawing), NBR, 70 Shore A (assumed), press-in 0.50 mm, friction 0.8): It touches the strip from y 182 to 198 mm (and the same on the other side). The wiper pushes the strip down by up to **0.017 mm** at y 185 mm (strip sliding along -u of the section): within the 0.1 mm limit. Wiper force 6.3 N per wiper. Gap under the brass 0.27 to 1.74 mm across the slot. This worst case is extrapolated: the wiper model of this direction stopped at 0.12 mm press-in (the lip jams), so treat it as a rough number.
- **hemw-b1-1.0** (Hennig HEMW B (shape estimated from the drawing), NBR, 70 Shore A (assumed), press-in 1.00 mm, friction 0.8): It touches the strip from y 171 to 198 mm (and the same on the other side). The wiper pushes the strip down by up to **0.080 mm** at y 183 mm (strip sliding along -u of the section): within the 0.1 mm limit. Wiper force 20.5 N per wiper. Gap under the brass 0.29 to 1.75 mm across the slot. This worst case is extrapolated: the wiper model of this direction stopped at 0.12 mm press-in (the lip jams), so treat it as a rough number.

## Every run and direction

| Run | Strip moves | Largest push-down (mm) | Where (y, mm) | Touches from y (mm) | Gap under the brass, smallest to largest (mm) | Wiper force per wiper (N) | Friction per wiper (N) | Roller 1 force, half model (N) | Note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| felt-soft | standing (no sliding, no friction) | 0.0013 | 185 | 182 | 0.265 to 1.735 | 0.60 | 0.00 | 75.5 |  |
| felt-soft | strip sliding along +u of the section | 0.0013 | 185 | 182 | 0.265 to 1.735 | 0.60 | 0.18 | 75.4 | wiper model stopped at 0.62 mm |
| felt-soft | strip sliding along -u of the section | 0.0014 | 185 | 182 | 0.265 to 1.735 | 0.61 | 0.18 | 75.5 | wiper model stopped at 0.62 mm |
| felt-firm | standing (no sliding, no friction) | 0.0076 | 185 | 182 | 0.268 to 1.736 | 3.51 | 0.00 | 75.4 |  |
| felt-firm | strip sliding along +u of the section | 0.0074 | 185 | 182 | 0.268 to 1.736 | 3.55 | 1.05 | 75.4 | wiper model stopped at 0.62 mm |
| felt-firm | strip sliding along -u of the section | 0.0084 | 185 | 182 | 0.268 to 1.736 | 3.60 | 1.06 | 75.4 |  |
| hemw-b1-0.5 | standing (no sliding, no friction) | 0.0031 | 185 | 182 | 0.266 to 1.735 | 1.12 | 0.00 | 75.4 |  |
| hemw-b1-0.5 | strip sliding along +u of the section | 0.0019 | 185 | 182 | 0.265 to 1.735 | 0.70 | 0.56 | 75.5 |  |
| hemw-b1-0.5 | strip sliding along -u of the section | 0.0172 | 185 | 182 | 0.272 to 1.737 | 6.33 | 5.07 | 75.3 | needs press-in beyond the wiper result (0.12 mm): extrapolated; wiper model stopped at 0.12 mm |
| hemw-b1-1.0 | standing (no sliding, no friction) | 0.0155 | 183 | 171 | 0.269 to 1.738 | 3.86 | 0.00 | 75.2 |  |
| hemw-b1-1.0 | strip sliding along +u of the section | 0.0101 | 183 | 171 | 0.268 to 1.736 | 2.59 | 2.07 | 75.3 |  |
| hemw-b1-1.0 | strip sliding along -u of the section | 0.0798 | 183 | 171 | 0.290 to 1.752 | 20.51 | 16.41 | 74.2 | needs press-in beyond the wiper result (0.12 mm): extrapolated; wiper model stopped at 0.12 mm |

## Checks

- Felt felt-soft: at 0.50 mm the section model gives 0.0367 N/mm, width x table stress gives 0.0371 N/mm (ratio 0.990).
- Lip check (elastic lip 10 x 1 mm, tilted 3 degrees, pressed 0.05 mm at the tip): section model 0.00276 N/mm per mm, 3 E' I / L^3 = 0.00276 (ratio 1.000).
- Full check (hemw-b1-1.0, strip sliding along -u of the section): largest push-down 0.0798 mm by the fast route, 0.0736 mm in one non-linear run with the same wiper loads (ratio 0.922).
- Strip with mesh halved: felt-soft push-down 0.0014 mm against 0.0014 mm (ratio 1.000).
- Strip with mesh halved: felt-firm push-down 0.0084 mm against 0.0084 mm (ratio 1.005).
- Strip with mesh halved: hemw-b1-0.5 push-down 0.0177 mm against 0.0172 mm (ratio 1.028).
- Strip with mesh halved: hemw-b1-1.0 push-down 0.0790 mm against 0.0798 mm (ratio 0.989).
- Strip with mesh halved: lowest point of the strip before the wiper (any direction of travel) 1.314 mm below the base top against 1.318 mm (ratio 0.997).
- Strip with 600 mm in front: felt-soft push-down 0.0014 mm against 0.0014 mm (ratio 0.996).
- Strip with 600 mm in front: felt-firm push-down 0.0083 mm against 0.0084 mm (ratio 0.996).
- Strip with 600 mm in front: hemw-b1-0.5 push-down 0.0171 mm against 0.0172 mm (ratio 0.996).
- Strip with 600 mm in front: hemw-b1-1.0 push-down 0.0796 mm against 0.0798 mm (ratio 0.997).
- Strip with 600 mm in front: lowest point of the strip before the wiper (any direction of travel) 1.323 mm below the base top against 1.318 mm (ratio 1.004).

## Inputs

- Strip: 301 (E 185000 MPa, nu 0.3), t 0.25 mm, pull 270 N, 300 mm in front of the carriage.
- Parameters: strip_pull = 270, scraper_gap = 0.2, felt_press = 0.5.
- Strip model: {'front': 300.0, 'h_far': 10.0, 'h_fine': 1.0, 'h_y': 2.0, 'contact_c0': 0.02, 'contact_p0': 0.5, 'lay_inc0': 0.01, 'lay_incmax': 0.03}, 705 s.

- Wiper of felt-soft: Rectangle 4 x 4 mm; felt, Hyperfoam mu 27.3 kPa, alpha -1.31 (small-strain E 55 kPa); 1024 elements; 288 s.
- Wiper of felt-firm: Rectangle 4 x 4 mm; felt, Hyperfoam mu 164.1 kPa, alpha -1.31 (small-strain E 328 kPa); 1024 elements; 294 s.
- Wiper of hemw-b1-0.5: Hennig HEMW B (shape estimated from the drawing); rubber, neo-Hooke, E 5.52 MPa from 70 Shore A (Gent); 2004 elements; 292 s.
- Wiper of hemw-b1-1.0: Hennig HEMW B (shape estimated from the drawing); rubber, neo-Hooke, E 5.52 MPa from 70 Shore A (Gent); 2004 elements; 292 s.

## Not confirmed

- Felt stiffness: a range from distributor data for wool felt, not for the MISUMI FELHA4. Measure it.
- HEMW B1: only H, S, W and T are from the Hennig table. The lip and insert are read from a drawing that is not to scale. The NBR hardness is not given by Hennig (70 Shore A assumed; 60 and 80 in the material list).
- Friction coefficients (felt 0.3, NBR 0.8) are assumptions.
- The magnet pull under the strip edge (0.005 N/mm²) is an estimate from the seal strip designer page. The edge springs use it.

## What the model does not check

- Wear, the felt taking a set over time, chips under the wiper, temperature.
- Dynamics: speed effects, lip chatter. A lip pushed against its own direction can jam and fold over; the model then stops and says so.
- The brass scraper itself (its underside is 0.2 mm above the base top; it does not touch the strip here).
- Gravity. Across the 176 mm open slot the strip bends like a thin plate under its own weight: a hand estimate gives about 0.2 mm more sag with the edges held flat, up to 0.9 mm with the edges free to turn. The real strip in the middle is lower than shown.
- Any set or curl the strip has from the roll.

<!-- sim-results:start (generated by doqs sim run) -->

Run: 2026-12-10T10:06:04Z, stage `all`, model `default`, commit `d0fc8b838d`.

| Criterion | Result | Limit | Requirement | Pass |
| --------- | ------ | ----- | ----------- | ---- |
| Felt, soft end: strip push-down under the wiper | 0.00145 | max 0.1 |  | yes |
| Felt, firm end: strip push-down under the wiper | 0.00837 | max 0.1 |  | yes |
| HEMW B1 at 0.5 mm: strip push-down under the wiper | 0.01718 | max 0.1 |  | yes |
| Fast route (strip response) against the full run with springs | 0.9218 | min 0.95, max 1.05 |  | **no** |
| Felt section against the hand formula (width x stress) | 0.99 | min 0.97, max 1.03 |  | yes |

| Parameter | Value | Unit |
| --------- | ----- | ---- |
| strip_pull | 270 | N |
| scraper_gap | 0.2 | mm |
| felt_press | 0.5 | mm |

<!-- sim-results:end -->
