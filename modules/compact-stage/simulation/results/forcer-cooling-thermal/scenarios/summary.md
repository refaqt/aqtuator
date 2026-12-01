<!-- SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors -->
<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Forcer cooling: what happens when the water stops

Case: [`cases/forcer-cooling-thermal/`](../../../cases/forcer-cooling-thermal/), scenarios in
[`scenarios.toml`](../../../cases/forcer-cooling-thermal/scenarios.toml). Numbers: the
`thermal_<scenario>.json` files in this folder (full model) and `lumped.json` (simple model).
Interactive page, section "If the water stops": <https://refaqt.github.io/aqtuator/thermal/#nowater>.

All cases: MAXWELL MK21 at the drive setting of 1.96 A rms, still air and water at 20 °C, base on
the machine table, unless a case says otherwise.

## Short answer

- **With the coil sensor wired to the drive, a pump failure does no damage.** At 1.96 A the coil
  already sits at 118.9 °C with water. When the water stops, the coil reaches the 120 °C trip
  point after **3 minutes**. The drive stops the motor. Until then the cooling block warms to
  41 °C at most, and carriage-bottom to 40 °C.
- **The drive must read the coil sensor (DRV-06).** Its own current model (i²t) only counts the
  current. It cannot see that the water stopped.
- **If nothing stops the motor, the stage gets too hot.** The coil settles at 160 °C, 40 K over
  its limit. The whole carriage gets hot, not one spot: carriage-bottom 59 °C on average, 70 °C
  at most. All heat (122 W) leaves through the guide blocks and the base into the table (86 W)
  and the air (36 W).
- **Then the printed cooling block can deform permanently.** Its hottest point reaches 71.9 °C.
  That is at the heat deflection temperature (HDT, the temperature where a test bar bends under
  0.45 MPa) of every standard and tough SLA resin we listed: Grey V5 71 °C, Tough 2000 V2 70 °C,
  Tough 1500 V2 66 °C. 95 % of the block is above about 10 MPa of thermal stress if it is bonded
  to its pocket (highest 22 MPa). Grey V5 breaks at 62 MPa at room temperature; the data sheet gives
  no strength near the HDT.
- **The block head reaches 52 °C.** The Festo NPQH fittings are rated for water up to 50 °C.
- **In a warm room (30 °C) with poor joints, it is much worse:** coil 189 °C, block 97 °C, block
  head 75 °C (hose limit 60 °C), guide blocks up to 82 °C (HIWIN: 80 °C for blocks with plastic
  parts).
- **Below 1.75 A (162 N) the coil never reaches 120 °C without water,** so the sensor never
  trips. The stage then runs on with the block at 57 °C at most and its head at 43 °C: below the
  limits, but long hours this warm make a resin creep.
- **A weak pump (0.05 l/min) is not dangerous for the block** (36 °C). The coil reaches 129 °C,
  so the sensor trips.

## All cases (full model)

| Case | Coil | Carriage-bottom max | Cooling block max | Block head | Guide blocks max |
| --- | ---: | ---: | ---: | ---: | ---: |
| Water flows, 2.0 A (main case of the 2026-11-25 study) | 124.7 °C | 27.3 °C | 26.0 °C | 24.2 °C | 25.8 °C |
| Water flows, 1.96 A | 118.9 °C | 26.9 °C | 25.7 °C | 23.9 °C | |
| Weak pump, 0.05 l/min | 128.8 °C | 36.8 °C | 36.1 °C | 34.7 °C | |
| Pump stopped, motor keeps 1.96 A | 160.0 °C | 70.4 °C | 71.9 °C | 52.2 °C | 56.7 °C |
| Pump stopped, room 30 °C, table and balls 300 W/(m² K) | 188.9 °C | 95.4 °C | 96.9 °C | 74.9 °C | 82.2 °C |
| No water, highest current for 120 °C: 1.75 A | 120.0 °C | 56.0 °C | 57.1 °C | 43.0 °C | |
| Pump stops, sensor stops the motor after 180 s (highest values) | 120.1 °C | 40.1 °C | 41.2 °C | | |

## Thermal growth, pump stopped and motor running

Forcer tied to carriage-bottom / forcer free to slide on its screws. With water: the main case.

| Result | Water flows | Pump stopped |
| --- | ---: | ---: |
| Lift of carriage-top | 3.0 / 2.5 µm | 4.8 / 2.1 µm |
| Flatness change of the top face | 34.7 / 2.8 µm | 24.8 / 23.2 µm |
| Read head against the scale | 11.7 / 2.7 µm | 25.9 / 20.0 µm |
| Largest extra side load on a guide block | 643 / 226 N | 2 840 / 2 543 N |
| Thermal stress in the cooling block, highest | 2.2 MPa | 22.3 / 21.8 MPa |

The hot carriage grows wider than the cooler base and pushes the rails apart. The side load
stays below the static rating C0 = 8 790 N, but it shortens the life of the guides.

## What the coil sensor does not cover

- The trip point of 120 °C comes from the sensor name (SNM120). MAXWELL has not confirmed it. It
  equals the coil limit, so there is no margin.
- At full current with water, the coil is only 1.1 K under the trip point. Water a little warmer
  than 20 °C can trip the drive in normal work.
- The model gives the hottest point of the winding. If the sensor sits in a cooler spot, it trips
  later.
- A trip stops the axis in the middle of a job. A flow switch or a temperature sensor on the water
  return would warn earlier (suggestion, not checked).

## The simple model

`lumped.py`: three nodes (coil, carriage, base), seconds to run, no FreeCAD. It is fitted to two
full-model cases: the main case (water flows) and `pump-dead-motor-runs`. Against the 26 cooled
cases of the full model it is within 5 K for the coil and 3 K for the carriage average. It gives
the same highest current without water (1.75 A). It gives averages, not hot spots.

Fitted to the cooled case alone, it gave 130 °C for the coil and 33 °C for the carriage without
water, against 160 °C and 59 °C. See
[the mistake note](../../../../../../docs/mistakes/2026-12-01_simple-heat-model-fitted-to-one-case.md).

## Checks

- Heat balance of every case: within 0.0001 %. With no flow, the water takes 0.000 W.
- The `cooled-2.0A` scenario repeats the main case of the 2026-11-25 study: 124.74 °C.
- The derated current gives the coil at 120.00 °C.
- The page data passes `check_data.mjs`.

## Not known

- The real trip point and position of the coil sensor (ask MAXWELL).
- How firmly the block is held in its pocket (the stress above assumes it is bonded).
- The resin strength near its HDT, and its long-term creep in warm water.
- The temperature limit of the NBR O-rings: no data sheet in the repository.
- The contact to the machine table, and whether the table stays at the air temperature.
