# 2026-12-01 — Disturbance Rejection page: current measurement resolution

**Role(s):** engineering, simulation, software

## What happened

The current loop on the [Disturbance Rejection](https://refaqt.github.io/aqtuator/disturbance-rejection/)
page read the coil current exactly. A real drive measures the current with an ADC
(analog-to-digital converter), so the reading has steps. The page now has two new inputs:

- **Current measurement range**, default ±9 A (full span 18 A).
- **Current measurement resolution**, default 12 bits. One step is 18 A / 4096 = 4.39 mA. 0 bits
  means no rounding.

The current loop reads the rounded current. A current beyond the range reads as ±9 A. The step acts
on the model current (A rms, one equivalent phase). Like the encoder resolution, the rounding acts
in the time simulations only. The tuning and the frequency charts leave it out.

## Results, cascade, page defaults

- The vibration under the cutting force hardly changes (below 3 %).
- On the slow line and the circle, the ball-screw error grows three to four times (for example
  0.0048 → 0.0164 µm rms on the line), but it stays far below one encoder count (0.1 µm).
- At 4 bits (1.1 A steps) the errors grow to several µm, so the resolution does matter when it is
  coarse.

The 9 A range and 12 bits are assumed values. Check them in the drive maker's data sheet before
using the results for a choice.

## Checks

`node simulation/cases/disturbance-rejection/check_model.mjs` passes, with two new checks: the
rounding itself, and the steady state at 0, 12 and 4 bits.
