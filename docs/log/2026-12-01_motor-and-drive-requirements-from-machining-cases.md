# 2026-12-01 — Motor and drive requirements set from the machining cases

**Role(s):** engineering, purchasing

## Goal

Niels asked to set the motor and drive requirements from the machining cases in the sheet
"System model" (Google Sheets, tab "System model"). He also asked for three drive features:
velocity and acceleration feedforward; a frequency response measurement or an export of data
sampled at the loop rate; and, as a preference, control from a script on a laptop.

## Work Done

### Short answer

- **At 10 m/min or less, the drive voltage sets the peak force, not the speed.** The MK21 makes
  at most 9 V of counter-voltage at these speeds. Almost all of the bus voltage pushes current
  through the coil. Each 10 V more gives about 36 N more.
- **A lower bus does not lower the cutting force above about 60 V.** The motor heat limits the
  continuous force to 181 N anyway. It also does not limit the feed speed or the rapid speed.
- **A lower bus lowers the acceleration in corners and on rapid moves.** So the feed through a
  0.5 mm corner drops, or the smallest corner radius must grow.
- **Niels chose 60 V as the lowest bus.** Steel and titanium cases are met in full. Aluminium cuts
  and rapid moves get about half the corner acceleration (about 10 m/s²), and about 70 % of the
  corner feed. 120 V or more meets every case.
- **The requirements are changed in the SysML model.** See the
  [decision](../decisions/2026-12-01_stage-targets-from-machining-cases.md) for the full list.

### The cases in the sheet

Per motor, as the sheet gives them. The worst axis is X (19 kg moving load).

| Case | Feed speed | Corner acceleration (feed) | Cutting force (resultant) |
| --- | ---: | ---: | ---: |
| Aluminium roughing | 5,869 mm/min | 19.1 m/s² | 114 N |
| Aluminium finishing | 5,386 mm/min | 16.1 m/s² | 27 N |
| Stainless steel roughing | 3,937 mm/min | 8.6 m/s² | 227.7 N |
| Stainless steel finishing | 2,183 mm/min | 2.6 m/s² | 83 N |
| Titanium roughing | 3,319 mm/min | 6.1 m/s² | 111 N |
| Titanium finishing | 2,728 mm/min | 4.1 m/s² | 54 N |
| Rapid moves | 5,000 mm/min | 13.9 m/s² | — |

Peak force X: 19 kg × 19.1 m/s² = 363.6 N (3.93 A rms). Continuous: 227.7 N (2.46 A rms); the
MK21 gives 181 N (2.0 A rms). Y has two motors, 277 N peak each. Z needs 268 N peak.

### Largest force against the bus voltage

Coil hot (120 °C), capped at the MK21 peak of 512 N.

| Case | Speed | 48 V | 60 V | 80 V | 100 V | 120 V | 150 V | 325 V |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Aluminium roughing | 5.87 m/min | 142 N | 185 N | 256 N | 328 N | 399 N | 506 N | 512 N |
| Stainless roughing | 3.94 m/min | 152 N | 195 N | 266 N | 338 N | 409 N | 512 N | 512 N |
| Rapid moves | 10 m/min | 121 N | 164 N | 235 N | 306 N | 377 N | 484 N | 512 N |

### What each bus allows on the X axis

Corner acceleration (m/s²) / feed through a 0.5 mm corner (mm/min). The corner speed is √(a·r).

| Case | Sheet asks | 48 V | 60 V | 80 V | 100 V | 120 V |
| --- | --- | --- | --- | --- | --- | --- |
| Aluminium roughing | 19.1 / 5,869 | 7.5 / 3,669 | 9.7 / 4,185 | 13.5 / 4,928 | 17.2 / 5,572 | full |
| Aluminium finishing | 16.1 / 5,386 | 7.6 / 3,700 | 9.9 / 4,213 | 13.6 / 4,951 | full | full |
| Stainless roughing | 8.6 / 3,937 | 8.0 / 3,793 | full | full | full | full |
| Stainless finishing | 2.6 / 2,183 | full | full | full | full | full |
| Titanium roughing | 6.1 / 3,319 | full | full | full | full | full |
| Titanium finishing | 4.1 / 2,728 | full | full | full | full | full |
| Rapid moves | 13.9 / 5,000 | 7.7 / 3,725 | 10.0 / 4,235 | 13.7 / 4,970 | full | full |

Other points: 180 N without a time limit needs 59 V at 6 m/min and 65 V at 10 m/min. 363.6 N
needs 110 V with a hot coil and 82 V with a cold coil. 512 N at 10 m/min needs about 158 V.

### Drive features added

- **DRV-10 widened.** It passes with a Bode plot in the maker's software, or with our own
  measurement: recording at the loop rate (at least 4 kHz), export of the data, and our own current
  setpoint signal (sweep, noise, any signal).
- **DRV-14 (new, hard).** Velocity and acceleration feedforward, each with a gain we set.
- **DRV-P7 widened.** A laptop script can set up, enable, command, read and record. Best with a
  published Python library or an open protocol.
- **DRV-P8, DRV-P9, DRV-P10 (new preferences).** Raw loop data also with a Bode tool; the full
  MK21 peak of 5.9 A rms; a bus of 120 V or more.

## Decisions Made

See [the decision of 2026-12-01](../decisions/2026-12-01_stage-targets-from-machining-cases.md).

## Open Questions

1. The sheet's peak force for X is mass times acceleration only. The sheet's own note says the
   cutting force adds in an outside corner. With the feed force of aluminium roughing (70 N), the
   peak is about 434 N, which needs about 130 V.
2. The sheet gives the Y axis the full 227.7 N continuous force per motor. Split over two motors
   it is about 114 N each.
3. No drive is checked yet against DRV-14 or the new way of DRV-10.

## Next Steps

- Check the open drive candidates (Copley XEC, Kollmorgen AKD2G, Triamec TSD130) for DRV-14 and
  DRV-10 in the makers' manuals.
- Check low-voltage drives between 60 V and 320 V again, now that they may pass DRV-04.

<details>
<summary>Method and calculation</summary>

Hand calculation, not a measurement. Values from the MAXWELL MK2 data sheet: force constant
92.5 N per A rms, back EMF 53.4 V rms per m/s (line to line), 19.0 Ω and 64 mH line to line at
120 °C (13.8 Ω at 25 °C), 30 mm pole pitch. Sine commutation, 90 % use of the bus. Same method as
the [log of 2026-11-30](2026-11-30_low-voltage-drives-for-slower-targets.md).

```python
import math
def bus(force_n, speed_m_s, r_ll=19.0):
    i = force_n / 92.5                                # A rms
    w = 2 * math.pi * speed_m_s / 0.030               # electrical rad/s
    vd = i * r_ll / 2 + 53.4 / math.sqrt(3) * speed_m_s
    vq = w * 0.064 / 2 * i
    return math.hypot(vd, vq) * math.sqrt(6) / 0.9    # V DC
```

The largest force at a bus voltage is found by bisection on this function. The sheet values were
read with the Google Sheets connector on 2026-12-01.

</details>
