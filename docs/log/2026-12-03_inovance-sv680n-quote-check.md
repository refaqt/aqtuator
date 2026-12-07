# 2026-12-03 — Inovance SV680N: Act in Time quote checked against the drive requirements

**Role(s):** engineering, purchasing

## Goal

Act in Time sent a quote for an Inovance drive. Niels Bosmans asked for an in-depth check against
our drive requirements, with the gaps. He also asked about feedforward, Bode plot identification,
loop filters, the control loop block diagram, the loop rates, the current measurement, and the
cables, plugs and extra electronics for the MK21 with the RSF or the LAMOTION read head.

## Work Done

### Short answer

- **The quote:** 1 × **SV680NS5R5I-GINT**, € 399.27 excl. VAT (€ 483.12 incl.), about 1 to 2
  weeks, payment in advance, valid until 2 January 2027 (Act in Time S11404, Ibe Bogaerts,
  2026-12-03). The 2.8 A model we also asked for is not on the quote. **None of our 5 questions
  of 2026-12-02 is answered.**
- **12 of the 14 hard requirements pass in Inovance's own User Guide.** Two are still not
  confirmed: **DRV-09** (position loop rate) and **DRV-12** (the testing body of the STO
  certificate). DRV-11 passes on CE, but we have not seen the Declaration of Conformity.
- **Correction: STO is on every SV680 model,** also on the "I" (standard) models. The guide says
  "SV680 is STO-only" with SIL 3, PL e, Cat. 3 (p. 30), and "STO (standard)" (p. 1401). The "S"
  models add SS1, SLS and other safety functions and FSoE. Our selection page said STO was only on
  the S models. That was wrong.
- **Feedforward: yes, both,** each with a gain and a filter. Velocity: H05.19, gain H08.19
  (0–100 %), filter H08.18. Acceleration (Inovance calls it torque feedforward): H06.11, gain
  H08.21, filter H08.20. In CSP the master can also send 0x60B1 and 0x60B2 (p. 270–272, 433, 846).
- **Bode plot identification: yes.** "Mechanical characteristic analysis" and "High-performance
  tuning" in InoDriverShop sweep the axis up to 8 kHz. They measure the mechanics, the current
  loop and the speed and position loops, open and closed loop. The tool also simulates the effect
  of new gains and filters before you write them (p. 293–296). Start frequency, stop frequency and
  amplitude are set in H09.7x (p. 893–894).
- **Filters: yes, a rich set.**
  - 5 notch filters, 50 Hz to 8 000 Hz, 2 of them adaptive. Each has a frequency, a width and a
    depth (p. 285–289, 1401).
  - One free **biquad** filter (H09.77–H09.81). Modes: 1st-order low-pass, 2nd-order low-pass,
    notch, lead-lag, or user-defined. Numerator and denominator frequency (up to 16 000 Hz) and
    damping are set separately (p. 895–896).
  - Notch 1 can also be a 1st-order low-pass, 2nd-order low-pass, lead-lag or custom biquad
    (p. 297).
  - Torque reference low-pass, 1st or 2nd order (H07.37). For linear motors (DDL) the 2nd-order
    filter is a biquad low-pass with its own damping (H07.42, p. 864–865). Two sets (H07.05,
    H07.06).
  - Speed feedback 1st-order low-pass (H08.23), position reference low-pass and moving average,
    disturbance observer, speed observer, model tracking, PDFF and low-frequency vibration
    suppression.
- **Loop rates (DRV-09 still not confirmed).**
  - Current loop: 16 kHz. The FPGA scheduling frequency H01.60 is 16 000 Hz and can be lowered
    to 8 000 Hz for long encoder frames (p. 202–203, 1306). Inovance's product page also says
    "625 kHz current loop" and "16 kHz carrier frequency".
  - Velocity loop: Inovance's product page says 3.5 kHz speed loop **bandwidth**. That is a
    bandwidth, not a loop rate. A loop of only 4 kHz could not reach it, so the speed loop is
    very likely faster. The User Guide does not give the period.
  - Position loop: not in the User Guide. The shortest EtherCAT cycle is 250 µs (4 kHz), the
    longest 20 ms (p. 1402).
  - The 62.5 µs position and speed loop period is printed only for the SV660N and SV670P, not
    for the SV680N.
- **Current measurement resolution: not stated** in the User Guide or on the product page. Ask
  Inovance. This matters more on the 5.5 A model: its full scale is 16.9 A rms, and the MK21 runs
  at 2.0 A rms. So we use about 12 % of the current range.
- **Cabling:** see the new page [MK21 to Inovance SV680N Cabling](../sv680n-mk21-cabling.html).
  Most plugs come in the box. We buy a 15-pin high-density D-sub plug for CN7. No 24 V supply
  and no brake resistor are needed. We need a 12 A fuse and an EMC filter (Schaffner
  FN2090-8-06).
- **New gap for the LAMOTION head:** CN7 gives 5 V at less than 200 mA (p. 128). The LAMOTION
  head can draw up to 350 mA. It needs its own 5 V supply, or Inovance must confirm more current.
  The RSF head (100 mA) is fine.

### Control loop block diagram

The full diagram is Figure 11-14, "Block diagram of position control", on p. 328 of the User
Guide. The CSP mode diagram, with 0x60B1 and 0x60B2, is on p. 433. Screenshots were sent to Niels
in the chat. They are not copied into the repository because the figures are Inovance's work. Open
the pages in the User Guide.

The loop is a cascade: position P-regulator (H08.02) → speed PI-regulator (H08.00, H08.01) →
torque reference low-pass → 4 notches → torque limit → current control. Speed feedforward joins
after the position regulator, torque feedforward after the speed regulator. The disturbance
observer adds its output to the torque reference.

### Check against the hard requirements

Pages are the numbers printed in the SV680N-INT User Guide EN B00. NC means not confirmed in the
maker's own document.

| Req. | What we need | SV680NS5R5I-GINT | Result |
| --- | --- | --- | --- |
| DRV-01 | ≥ 2.0 A rms continuous | 5.5 A rms (p. 1395). The 2R8 model: 2.8 A rms | Pass |
| DRV-02 | ≥ 4.0 A rms for 1 s | Below the 5.5 A continuous rating. Max 16.9 A rms (p. 1395). For the 2R8 model (10.1 A max), the time at 4 A is NC | Pass (5R5) |
| DRV-03 | Peak current limit and motor thermal model | Torque limits; motor overload protection set by the rated motor current, 100 % advised for third-party motors (p. 191, 466–467, 900) | Pass |
| DRV-04 | Bus 60–600 V | 1 phase 200–240 VAC, about 325 V DC (p. 1395) | Pass |
| DRV-05 | Linear motor, 30 mm period, no Hall | Linear (DDL) motors, pole pitch N–S H00.48 from 0.01 to 655.35 mm (set 15 mm), pole finding without Hall sensors (p. 205, 794) | Pass |
| DRV-06 | Reads 3 PTC in series | CN8 pin 1, switching PTC, trips 1.8–3.85 kΩ (p. 132–134), inside 1 650–3 990 Ω | Pass |
| DRV-07 | EtherCAT CiA 402 | CSP, CSV, CST, PP, PV, HM, distributed clocks (p. 1400, 1402) | Pass |
| DRV-08 | BiSS-C, ≥ 26-bit position with status and CRC | CN7, data length up to 40 bits (H00.43), status bits H00.44, CRC 0x43, error bit alarm (p. 193–195, 793) | Pass. 32 bits (DRV-P11) also pass |
| DRV-09 | Position loop ≥ 4 kHz | Not in the guide. EtherCAT cycle from 250 µs. Speed loop bandwidth 3.5 kHz (product page) | **NC** |
| DRV-10 | Bode plots (way a) or raw data (way b) | Way (a): sweep up to 8 kHz, open and closed loop (p. 293–296) | Pass (way a) |
| DRV-11 | CE, DoC, EMC category | CE: EMC 2014/30/EU (EN IEC 61800-3), LVD, RoHS (p. 29). For the first and second environment with the filter (p. 1555). EMC category not named | Pass on CE. DoC and category NC |
| DRV-12 | STO, SIL 2 / PL d, certified by a testing body | STO on all SV680 models, SIL 3, PL e, Cat. 3, PFH 0.73 × 10⁻⁹/h (p. 30, 1401). The product page says the same. No testing body named | **NC (body)** |
| DRV-13 | Stops on following error, encoder fault, soft limits | Position deviation fault, encoder faults (740.x), software limits ([log 2026-12-01](2026-12-01_drive-search-relaxed-requirements-from-stock.md)) | Pass |
| DRV-14 | Velocity and acceleration feedforward with gains | H05.19 + H08.19; H06.11 + H08.21; or 0x60B1 / 0x60B2 (p. 270–272, 846) | Pass |

### Preferences

| Pref. | Result |
| --- | --- |
| DRV-P1 free biquad | Pass: H09.77–H09.81 and notch 1 |
| DRV-P2 block diagram | Pass: p. 328 and p. 433 |
| DRV-P3 loop > 4 kHz | NC (see DRV-09) |
| DRV-P4 STO SIL 3 / PL e | Pass on paper (body NC) |
| DRV-P5 SS1, brake output, dynamic brake | Brake output on CN8 and dynamic brake (product page): yes. SS1: only the S models |
| DRV-P8 raw data at the loop rate, own current setpoint | NC. The scope and the black box sample at 16, 4 or 0.5 kHz (p. 479). Export and an own excitation signal are not described. Over EtherCAT, CST mode with 0x60B2 at 4 kHz is likely possible |
| DRV-P9 5.9 A rms for 1 s | Pass (5R5 continuous rating is 5.5 A, max 16.9 A; the time at 5.9 A is NC but short) |
| DRV-P10 bus ≥ 120 V | Pass |
| DRV-P11 32-bit BiSS-C | Pass |

### 5.5 A or 2.8 A model?

- The **5R5** (quoted) has a brake resistor inside (50 Ω, 50 W) and passes DRV-02 with margin.
  Its weak point: the current range is 8 times larger than the MK21 needs. The current resolution
  is not known.
- The **2R8** matches the motor better (10.1 A max), but has no brake resistor inside. Its
  capacitor takes 18.6 J (p. 1395). The time at 4 A (143 %) is NC.
- For a first prototype the 5R5 is the safer choice. Both are in the same price class; the Belgian
  shop price of the 2R8**S** was € 597.96 on 2026-11-30.

## Decisions Made

No purchase decision. `docs/servo-drive-selection.md` is corrected: STO is on all SV680 models.

## Open Questions

To ask Act in Time / Inovance (the open questions of 2026-12-02, made sharper):

1. The position loop and speed loop period of the SV680N in CSP mode with a BiSS-C linear encoder
   on CN7 (DRV-09). Please from an Inovance document.
2. The resolution of the current measurement (bits or A per step) on the S5R5 and S2R8.
3. The STO certificate: which testing body, and the certificate number (DRV-12). The EU
   Declaration of Conformity and the EMC category C2 or C3 (DRV-11).
4. Can CN7 give 350 mA at 5 V (LAMOTION head), or is 200 mA the limit?
5. Can InoDriverShop export oscilloscope data at 16 kHz, and can we inject our own current
   setpoint (DRV-P8)?
6. A price for the SV680NS2R8I-GINT, and how long it gives 4.0 A rms.
7. Is InoDriverShop free, and does it need a login?

## Next Steps

1. Niels decides whether to order the 5R5 now (1 to 2 weeks) or to wait for the answer on DRV-09.
2. Send the questions above to Act in Time (draft in the chat, not sent).
3. If ordered: buy the CN7 plug, the 9W4 socket, the cables, the 12 A fuse and the FN2090-8-06
   filter from the [cabling page](../sv680n-mk21-cabling.html).
4. No interface was added to the SysML model: the drive is not chosen yet.

<details>
<summary>Sources and method</summary>

- Gmail: Act in Time thread "Act In Time Offerte (Ref S11404)" (2026-12-03) with
  `Offerte - S11404.pdf`, and our mail of 2026-12-02 to Pieter Van Overbeke.
- Inovance SV680N-INT Series Servo Drive User Guide EN B00, PS00021314, 1 571 pages, created
  2026-09-02, downloaded from portal-file.inovance.com and read with `pdftotext`. Pages cited are
  the printed page numbers (the PDF page number is 2 higher).
- Inovance product page "SV680N – single-axis servo drive" on inovance.eu, read on 2026-12-03:
  3.5 kHz speed loop bandwidth, 16 kHz carrier, 625 kHz current loop, STO standard SIL 3 PL e.
- Not found in any Inovance document: position loop period, speed loop period, current
  measurement resolution, STO testing body, peak time of the drive at a given current.
- Mistake rules applied: pass or fail only from the maker's own document
  ([loop rate mistake](../mistakes/2026-09-29_loop-rate-from-a-trade-article.md)); hard
  requirements in rms with their short names
  ([price request mistake](../mistakes/2026-11-25_price-request-listed-a-current-we-do-not-need.md));
  the encoder is the RSF AK MC 15 B of the current design, with the LAMOTION head as the other
  option ([old encoder mistake](../mistakes/2026-11-04_drive-check-used-the-old-encoder.md)).

</details>
