# 2026-12-01 — Compact stage without cooling water: pump failure

**Role(s):** simulation, engineering

## Goal

Niels asked what happens to the compact stage when the cooling water stops, for example because
the pump fails. Does the printed cooling block deform permanently or get damaged? He wanted a
simple model first for the order of size, then a deeper check, and a study he can run again by
changing parameters only. He also asked to show the cases on the results page, and whether the
coil temperature sensor stops the drive in time.

## Short answer

- **With the coil sensor wired to the drive, a pump failure does no damage.** At the drive setting
  of 1.96 A the coil already sits at 118.9 °C with water. Without water it reaches the 120 °C
  trip point after 3 minutes, and the drive stops the motor. The cooling block warms to 41 °C at
  most.
- **If nothing stops the motor, the cooling block can deform permanently.** The coil settles at
  160 °C. The whole carriage gets hot (carriage-bottom 59 °C on average). The block reaches
  71.9 °C: the heat deflection temperature of Grey V5 (71 °C) and Tough 2000 V2 (70 °C). Its head
  reaches 52 °C, over the 50 °C rating of the Festo fittings. In a warm room with poor joints:
  block 97 °C, coil 189 °C.
- **Below 1.75 A (162 N) the stage can run without water for good:** the coil stays at 120 °C at
  most, the block at 57 °C.
- **The drive must read the coil sensor** (requirement DRV-06). Its current model (i²t) cannot see
  that the water stopped.
- Full results: [summary](../../modules/compact-stage/simulation/results/forcer-cooling-thermal/scenarios/summary.md)
  and the page <https://refaqt.github.io/aqtuator/thermal/#nowater> (after merge).

## Work Done

- **The model of 2026-11-25 was still complete**, with every input in one file. Only the
  generated geometry had to be built again. The old results could not be stretched to "no water":
  the water took 64 % of the heat, so the heat paths change.
- **Scenarios in one file.** `scenarios.toml` names each case and the few inputs it changes:
  flow, current, room and water temperature, joints. Both models read it, so a new case is a new
  block of a few lines.
- **A simple model first.** `lumped.py` is a three-node network (coil, carriage, base). It runs in
  seconds without FreeCAD.
- **The full model now runs at any flow, also zero.**
  - At low flow the repeats of the solve are combined by Anderson acceleration.
  - With no flow, the still water is part of the linear system.
  - The old main case still gives 124.74 °C.
- **Full-model cases:**
  - water at 1.96 A and at 2.0 A;
  - a weak pump (0.05 l/min);
  - pump stopped, also in a warm room with poor joints;
  - the highest current without water;
  - the warm-up after the pump stops, until the coil sensor stops the motor;
  - the thermal growth with the pump stopped.
- **Results page.** New section "If the water stops", and the 3D view can show three of the
  cases. The data checks and the publish workflow include the new data file.
- **Resin strengths** read in the Formlabs data sheets: Grey V5 62 MPa, Tough 2000 V2 40.4 MPa,
  both at room temperature.

## What went wrong

- **The simple model, fitted to the cooled case only, was 30 K too cool without water.** My
  first answer, that the block stays well below its limit, came from it and was wrong. It is now
  fitted to a case with water and a case without water. It then gives the same highest current
  without water as the full model (1.75 A). See the
  [mistake note](../mistakes/2026-12-01_simple-heat-model-fitted-to-one-case.md).
- **Two faster solve methods for the water loop stalled at zero flow** (Aitken and Anderson
  repeats). The working fix makes the still water part of the linear system.

## Open Questions

- What is the real trip point of the SNM120 sensor, and where does it sit in the winding? Ask
  MAXWELL. The 120 °C point is the same as the coil limit, and at full current with water the coil
  is only 1.1 K under it.
- What temperature can the NBR O-rings take? There is no data sheet in the repository.
- How firmly is the printed block held in its pocket? The 10 to 22 MPa thermal stress assumes it
  is bonded.

## Next Steps

1. Confirm that the chosen drive reads the PTC sensor and stops on it (DRV-06).
2. Consider a flow switch or a return-water temperature sensor, so that a pump failure gives a
   warning before the coil sensor stops the axis.
3. Ask MAXWELL for the sensor trip point and its position.
4. If the stage must survive a pump failure with a motor that keeps running, print the block in a
   material with a higher HDT (Formlabs High Temp 120 °C, Rigid 10K 163 °C), and choose fittings
   rated above 50 °C.

<details>
<summary>Technical notes</summary>

- Case: `modules/compact-stage/simulation/cases/forcer-cooling-thermal/` (`scenarios.toml`,
  `lumped.py`, `export_scenarios.py`; `run_thermal.py` with `THERMAL_SCENARIO`). Results:
  `modules/compact-stage/simulation/results/forcer-cooling-thermal/scenarios/`.
- Page: `simulation/cases/forcer-cooling-thermal-results/` (`thermal_scenarios.js`).
- Run times on four cores: steady case with water 10 min, without water 15 min, warm-up 40 min,
  growth solve 10 min.
- `setup-fem.sh` was run to install scipy and pyamg in the FreeCAD Python of the cloud machine.

</details>
