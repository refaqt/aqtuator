# The stage speed, force and drive voltage come from the machining cases

- **Date:** 2026-12-01
- **Status:** Accepted

## Context

The stage and drive requirements asked for 3 m/s, 500 N peak and a DC bus of 320 V. These numbers
did not come from a use case. Niels's sheet "System model" (Google Sheets) now gives the forces,
accelerations and speeds of the real machining cases: aluminium, stainless steel and titanium,
roughing and finishing, and rapid moves. The worst case per motor is:

- peak: 363.6 N (X axis, 19 kg, 19.1 m/s² in a 0.5 mm corner, aluminium roughing);
- continuous: 227.7 N (stainless steel roughing);
- speed: 5.87 m/min at feed, 5 m/min for rapid moves.

At these speeds the bus voltage of the drive mainly sets the peak force: about 36 N more for every
10 V more. The overview is in the
[log of 2026-12-01](../log/2026-12-01_motor-and-drive-requirements-from-machining-cases.md).

## Decision

1. Top speed STG-09: 10 m/min (was 3 m/s).
2. Continuous force STG-10 stays 180 N. The MAXWELL MK21 gives 181 N, not the 227.7 N of the worst
   case. We accept this and lower the depth of cut.
3. Lowest DC bus of the drive DRV-04: 60 V (was 320 V). Upper limit stays 600 V.
4. With 60 V, aluminium cuts and rapid moves get about half the corner acceleration of the sheet.
   We accept this. Steel and titanium cases are met in full. A bus of 120 V or more meets every
   case and is now a preference (DRV-P10).
5. Peak current DRV-02: 4.0 A rms for 1 s (was 5.9 A rms). The full MK21 peak is a preference
   (DRV-P9). Peak force STG-11: 160 N with a 60 V drive (was 500 N). Output power STG-12: 25 W
   (was 100 W).
6. New drive requirements: velocity and acceleration feedforward (DRV-14, hard); a frequency
   response either from a Bode tool or from our own data at the loop rate (DRV-10, widened); raw
   loop data even with a Bode tool (DRV-P8); full control from a laptop script (DRV-P7, widened).

## Consequences

- Low-voltage drives between 60 V and 600 V can pass DRV-04 now. Drives that failed only on the
  old 320 V must be checked again.
- No drive has been checked for DRV-14 yet. Earlier verdicts used the old requirements.
- The end stops (STG-15) are no longer the speed limit at 10 m/min. A drive on 230 VAC can still
  run the carriage faster, so its speed limit must be set and locked.
- Open: the sheet's peak force leaves out the cutting force in an outside corner (about 434 N in
  aluminium roughing). The sheet's continuous force for the Y axis is not split over its two
  motors.
