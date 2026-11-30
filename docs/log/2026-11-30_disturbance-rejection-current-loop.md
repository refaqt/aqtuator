# 2026-11-30 — Disturbance Rejection page: current loop and measured path error

**Role(s):** engineering, simulation, software

## What happened

The [Disturbance Rejection](https://refaqt.github.io/aqtuator/disturbance-rejection/) page now has
a current loop. Both controllers, the single loop and the cascade, can drive the motor through it. It
is on by default, with a switch.

- **Structure, as in the Copley drives.** A PI controller: the current error times Cp, plus the sum
  of the error times Ci, gives the voltage. It runs at 16 kHz; the position and velocity loops run at
  4 kHz (Copley CME User Guide 16-01157 §12.1, Xenus Plus XEC data sheet 16-01435).
- **Coil.** The MAXWELL MK21 from its data sheet: 92.5 N/A rms, 13.8 Ω at 25 °C and 19.0 Ω at
  120 °C, 64.0 mH, all line to line. The back EMF is in the model. The ball screw uses the same coil
  as a placeholder, because its BLDC motor has no data sheet yet.
- **Automatic tuning.** Ci/Cp = R/L. Cp is the highest gain that meets the same robustness rules as
  the other loops (sensitivity peak at most 6 dB), with the coil cold and hot. Result: 1.16 kHz loop
  bandwidth with one sample of computation delay. Copley calls 1.2 kHz ± 200 Hz typical.
- **The outer loops are tuned on the plant with the current loop in it.**

The path charts now also show, dashed, the error the controller measures: from the position
rounded to encoder counts.

Results at the page defaults (4 kHz, 20 kg, 0.1 µm encoder):

- **The linear motor loses about half its stiffness.** Its loops are limited by lag, and the current
  loop adds about 0.4 samples of it. Single loop 115 → 62 Hz, cascade velocity loop 271 → 197 Hz.
  The lowest stiffness of the cascade falls from 21.3 to 11.0 N/µm, the chatter floor from 96 to
  52 N/µm.
- **The ball screw changes by 3 to 10 %.** Its resonances set the limit.
- **The linear motor cascade needs a 242 V peak line-to-line voltage, of a 325 V bus**, mostly from
  encoder noise through the velocity loop. The model does not limit the voltage.
- **The collocated ball screw measures a contour error of about −0.08 to +0.08 µm while the stage is
  off by +0.05 to +0.09 µm.** The motor encoder does not see the springs.

Details, sources and all numbers:
[`simulation/cases/disturbance-rejection/README.md`](../../simulation/cases/disturbance-rejection/README.md).

## Decisions

- The current loop uses the same robustness rules as the other loops, not a separate rule.
- The computation delay of one current sample is on by default: it is usual for digital drives, and
  it gives the bandwidth Copley calls typical. It is **not confirmed** for Copley.

## Open Questions

- Does the Copley current loop have one sample of computation delay? A measured current loop Bode
  plot in CME would answer it.
- Which BLDC motor drives the ball screw, and what are its torque constant, resistance and
  inductance?
- How does CME "Calculate" set Cp and Ci, and in which units?

## Next Steps

- Measure the current loop of the XEC drive with the MK21 and compare it with the page.
- Add a voltage limit, if the cascade of the linear motor comes near the bus voltage on the machine.
