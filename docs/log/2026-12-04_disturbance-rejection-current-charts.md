# 2026-12-04 — Disturbance Rejection page: measured and actual current

**Role(s):** engineering, simulation, software

## What happened

The [Disturbance Rejection](https://refaqt.github.io/aqtuator/disturbance-rejection/) page showed
the measured and actual position and speed for the circle and the straight line. It now shows the
motor current in the same way, in three new charts: X and Y of the circle, and the line.

- **Current loop on (page default):** the actual current is the coil current of the model. The
  measured current is what the PI current loop reads: rounded to the current resolution (4.39 mA
  at ±9 A and 12 bits) and clipped at the range. Both are kept at every current sample, so 4 values
  in each sample of the position loop at 16 kHz and 4 kHz.
- **Current loop off:** the drive is ideal and nothing measures a current. The charts show only the
  force command divided by Kf.

The charts start zoomed in on 20 samples of the position loop. A button shows the whole run, and a
slider moves the window.

## Results, page defaults

- Measured − actual current is at most half a step (2.2 mA), as expected from the rounding.
- On the circle (50 mm, 3000 mm/min) the current of the ball screws is about 80 mA peak. For the
  linear motor the current is mostly noise from the encoder rounding: about 150 mA peak, while the
  path itself needs only about 2 mA (mass times acceleration over Kf).
- On the slow line the mean current is 0, because the model has no friction.

The ±9 A range and 12 bits are still assumed values (see the log of 2026-12-01).

## Checks

`node simulation/cases/disturbance-rejection/check_model.mjs` passes, with one new check: with
the current loop off, the peak current on the circle equals m·a/Kf and nothing is measured; with
it on, there are N values per sample, measured equals actual without rounding, and at 12 bits they
differ by at most half a step. The page was opened from disk in Chromium, with the current loop on
and off: no errors, all three charts draw.
