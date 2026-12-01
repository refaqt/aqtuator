# 2026-12-01 — Drive search under the relaxed requirements, with stock in Europe

**Role(s):** engineering, purchasing

## Goal

The drive requirements changed today
([decision](../decisions/2026-12-01_stage-targets-from-machining-cases.md)): a DC bus of 60 V is
enough (DRV-04), the peak current is 4.0 A rms (DRV-02), the frequency response may come from our
own recording (DRV-10, way b), and feedforward of velocity and acceleration is new and hard
(DRV-14). Niels asked for a new, wide search, with a preference for drives that are in stock.

Rules agreed for this search:

- "From stock" means shown in stock at a European shop or distributor, or a stated delivery of
  2 weeks or less.
- The encoder stays the RSF AK MC 15 B with BiSS-C (32 position bits, 2 status bits, 6-bit CRC).
  Drives that read only EnDat 2.2 fail DRV-08.
- Low-voltage drives (a bus between 60 V and about 150 V) count, with their own DC power supply.

## Work Done

### Short answer

- **No drive passes every hard requirement and ships within 2 weeks.**
- **In stock now, but not confirmed: the Festo CMMT-AS-C4-3A-MP-S1 (part number 8143164).**
  Klefinghaus (Germany) shows 4 units, "available immediately", € 980.93 excluding VAT. DigiKey
  has 2 units at € 1,569.52. Festo's catalogue confirms 4 A rms continuous, BiSS-C, a PTC input and
  STO SIL 3 / PL e from TÜV Rheinland. Festo's public documents do not confirm linear motors
  (DRV-05), the position loop rate (DRV-09), a Bode tool or a recorder (DRV-10), feedforward
  (DRV-14) or the 32-bit BiSS position. **Do not buy it before Festo answers these points.**
- **Passes every hard requirement on paper: the Kollmorgen AKD2G-SPE-6V03S-A1F3-0000-A.**
  DRV-14 is now confirmed in Kollmorgen's EtherCAT manual. Delivery is 4 to 9 weeks at Oxni
  (CHF 1,031.19). This is still the fastest drive that is known to pass.
- **Nearly passes: the Copley XEC-230-09.** All hard requirements pass in Copley's own documents,
  DRV-14 included (Vff and Aff gains). Only the longest BiSS-C frame the drive reads is not stated
  (DRV-08). Delivery: 18 weeks (Eltrex), not in stock at Mercateo.
- **The relaxed rules add no drive that passes.** Low-voltage drives now pass DRV-04, but each one
  still has open points. The best are the Copley BEL-090-06 and the Triamec TSD80 / TSD130. Neither
  is on the shelf in Europe.
- **One drive found on the shelf fails:** the Kollmorgen AKD-P00307 at Oxni ("on stock",
  CHF 988.07). Since 2026-10-01 its STO rests on a Kollmorgen self-assessment, not on a testing
  body (DRV-12).

### Drives that pass or nearly pass, ranked by delivery

NC means not confirmed in the maker's own document. NC is never a pass.

| Drive | Hard requirements | Still NC | Price (excl. VAT) and delivery seen 2026-12-01 |
| --- | --- | --- | --- |
| Festo CMMT-AS-C4-3A-MP-S1 (230 VAC) | DRV-01, 02, 04, 06, 07, 08 (BiSS-C named), 12 pass | DRV-05, 09, 10, 13, 14. 32-bit BiSS position (an older Festo document says 24 bits) | € 980.93, 4 in stock (Klefinghaus). € 1,569.52, 2 in stock (DigiKey) |
| Festo CMMT-AS-C2-3A-MP-S1 (230 VAC) | Same as above. 2 A rms continuous, 6 A peak for 2 s: DRV-01 passes with no margin | Same as above | € 880.41, 1 in stock (Klefinghaus) |
| Kollmorgen AKD2G-SPE-6V03S-A1F3-0000-A (230 VAC, or 17 to 370 V DC) | All pass, DRV-14 included | None | CHF 1,031.19, 4 to 9 weeks (Oxni) |
| Copley XEC-230-09 (230 VAC) | All pass except DRV-08 | Longest BiSS-C frame | About € 1,175, 18 weeks (Eltrex). € 2,883, not in stock (Mercateo) |
| Copley BEL-090-06 (14 to 90 V DC) | DRV-01 to 07, 09, 10, 11, 12, 14 pass | DRV-08 frame length, DRV-13 | No European seller found. One new unit on eBay US (US$ 960) |
| Triamec TSD80-06 / TSD130-10 (24 to 90 V / 137.5 V DC, two axes each) | DRV-01 to 05, 07, 09, 10, 13, 14 pass. DRV-11 partly | DRV-06 trip level, DRV-08 frame length, DRV-12 testing body | Sold direct by Triamec. Price and delivery not known |

### Other drives with no confirmed fail

| Drive | Good | Still NC |
| --- | --- | --- |
| KEB COMBIVERT S6 size 07 | Manual names our exact BiSS-C frame (error and warning bits active low, CRC 0x43). 250 µs position loop. CSP with 0x60B1 and 0x60B2 | DRV-05, 10, 13. Longest BiSS position. A search snippet says size 07 is discontinued |
| Inovance SV680N-INT | BiSS-C up to 32 bits, CRC 0x43. Pole finding without Hall sensors. Feedforward from 0x60B1 and 0x60B2 with gains. Frequency analysis with open and closed loop | Whether the 32 bits include the 2 status bits. DRV-01, 02, 09, 11, 12. PTC trip level. No stock found |
| Nidec CT Digitax HD M753 | 250 µs position loop, linear motors, PTC, STO from TÜV | DRV-14 (no torque offset in CSP), DRV-08, 10, 13. On backorder (SDS Drives, UK) |
| LS Electric L7NHA004U | Feedforward gains and 0x60B1 / 0x60B2 | DRV-08 frame length, 09, 10, 11. STO has no testing body in the manual. Out of stock (goto.si) |
| AMC DPEANIU-015S400 and FlexPro FE100-25-EM | Vff and Aff. 100 µs position loop (FE100). STO from TÜV Rheinland | DRV-10 way (b): the generator gives one sine frequency at a time, scope rate not stated. FE100 is a 25 A board module. No European stock |
| HIWIN E2 ED2F | BiSS-C (snippet: up to 64 bits), linear motors | DRV-06, 09, 12, 14. No delivery in Europe (log of 2026-11-05) |
| Tsino-Dynatron CoolDrive D5 / S7L | 3 / 12 A rms, CiA 402 CSP, BiSS-C listed | Almost every point. No European seller |
| Beckhoff AX8108 with AX8620 | BiSS-C option for linear motors | CiA 402, loop rate, STO rating, two modules, price |
| Prodrive Cygnus D3 | 4 / 8 A rms, linear motors | Needs a 400 V DC supply, two axes, full CiA 402 |

### Rejected in the maker's own documents (new today)

| Drive | Fails | Why |
| --- | --- | --- |
| Kollmorgen AKD-P00306 / P00307 | DRV-12 | STO on a Kollmorgen self-assessment since 2026-10-01 |
| Technosoft iPOS8015 BZ-CAT, iPOS4850 BX-CAT, iPOS8020 | DRV-08 | At most 31 position bits. Our encoder sends 32 |
| Metronix BL 4104-C | DRV-10 | Scope saves only a picture. No own setpoint signal. Velocity feedforward also not found |
| AMC FE060 | DRV-04 | 10 to 55 V |
| Sanyo Denki SANMOTION G (linear) | DRV-08 | Linear serial encoder: EnDat 2.2 only |
| Omron 1S, Schneider Lexium 32i, Beckhoff AX1100, CKD Nikki Denso VPV | DRV-05 | Own motors or own encoders only |
| Shihlin SDP-E, HCFA SV760, Friendess BCD, Yaskawa Sigma-X, Moog DS2020 | DRV-08 | No BiSS-C |
| Syntec SVD, Unitek BAMOCAR-D3, Glentek Omega | DRV-07 | No EtherCAT CiA 402 |
| Zhensike C10-100-E | DRV-12 | No STO |
| Novanta Everest XCR | DRV-05 | Linear motors not supported (maker FAQ) |

Leaning to fail, not confirmed: Panasonic MINAS A6BL/A6BM (BiSS-C not named in the EtherCAT
specification), Delta ASDA-A3-E, E3 and B3 (BiSS-C status), JAT ECOVARIO 214 and LinMot C1250
(DRV-10), SEW CES11A, Lenze 9400, Allient H-Drive (no BiSS-C), RS Automation CSD7 (21-bit BiSS).

### Power supply for a low-voltage drive

- At 10 m/min the carriage stores only about 0.35 J, so no brake resistor is needed. A blocking
  diode keeps returned energy away from the supply.
- A 72 V supply fits a 90 V drive (Copley BEL, Triamec TSD80). 72 V meets DRV-04, but gives a
  smaller peak force than 120 V (DRV-P10). Candidates: TDK-Lambda DRB480-72 (needs 3-phase
  input, 40 at DigiKey), TRACO TIS 600-172, Bel LDC480-72P. European stock for single-phase
  units was not confirmed.
- A 100 V supply fits the Triamec TSD130: Mean Well HEP-1000-100 (17 weeks at DigiKey), or the
  Triamec TP130.

### New Israeli link (not confirmed)

A search snippet gives the title of the HIWIN D1 user guide as "mega-fabs D1 Drive User Guide".
The HIWIN PDF itself now returns 404. If this holds, the HIWIN D1, D1-N and D2 drives are
Mega-Fabs designs and are excluded. For the E1 and E2 drives no design origin was found.

## Decisions Made

No purchase decision. Niels must choose between:

1. Ask Festo the open questions today, and buy the CMMT-AS-C4-3A-MP-S1 from Klefinghaus only if
   all answers pass.
2. Order the Kollmorgen AKD2G-SPE-6V03S-A1F3-0000-A now and accept 4 to 9 weeks.

## Open Questions

1. **Festo** (CMMT-AS-C4-3A-MP-S1): linear motor with a 30 mm pole pitch, commutation without Hall
   sensors; the position loop cycle time in CSP mode; velocity and acceleration feedforward with
   gains, or 0x60B1 and 0x60B2 in CSP; a Bode plot in the Festo Automation Suite, or a trace at the
   loop rate with export and our own current setpoint; a 32-bit BiSS-C position with 2 status bits
   and a 6-bit CRC; following error, encoder fault and software limit stops; the EU Declaration of
   Conformity.
2. **Oxni:** which 3 AKD2G items does the filter "from stock (3)" show? Is one of them a single-axis
   `-A1F3-` or `-A1DX-` unit?
3. **Copley / Eltrex:** the longest BiSS-C frame the XEC and the BEL read; a European seller of the
   BEL-090-06 with stock; does an XEC come sooner than 18 weeks from Maccon or Servo Components &
   Systems?
4. **Triamec:** the STO testing body and certificate; the 32-bit BiSS-C frame; the PTC-1K trip
   resistance; soft limits without homing on an absolute encoder; price and delivery.

## Next Steps

- Send question 1 and 2 first. They decide between buying Festo from stock and waiting for
  Kollmorgen.
- Retry the pages under "Needs a browser" below when the Claude in Chrome extension is connected.

<details>
<summary>Sources, method and pages that need a browser</summary>

Method: four parallel searches on 2026-12-01 (the open 230 VAC drives, the low-voltage drives,
makers not reached before, European stock), plus checks by hand. Each search stopped a drive at
the first hard fail in the maker's own document. Key claims were checked by hand in the files
named below. The Claude in Chrome extension was not connected, so blocked pages were not read.

Checked by hand:

- Kollmorgen AKD2G EtherCAT and CANopen manual 907-200004-00 Rev A: CSP with velocity and torque
  offset as feedforward (section on Cyclic Synchronous Position mode), objects 0x60B1 and 0x60B2
  (sections 5.4.34 and 5.4.35, p. 487 and 488), IL.KACCFF acceleration feedforward gain. AKD2G-S
  installation manual FS1 Rev G section 6.5.1.3: 17 to 370 V DC operation for the 6V03S. Local
  copies in `modules/stoq/modules/kollmorgen/modules/akd2g/docs/datasheets/`.
- Kollmorgen AKD STO product notice of 2026-10-01 (self-assessment, SIL 2 PL d).
- Copley CME User Guide 16-01157 Rev05: Vff and Aff (Gains, section 12.6.4); frequency analysis
  section 18.4: current and velocity closed loop modes on "Plus" drives from firmware 2.28; open
  loop and position modes from 4.92. Copley downloads page, read in the built-in browser on
  2026-12-01: newest XEC and BEL EtherCAT firmware is 4.60. So DRV-10 passes with the closed loop
  modes. Local copies in `modules/stoq/modules/copley/docs/datasheets/`.
- Festo CMMT-AS catalogue 2026/03 (copy on RS): 2 / 4 A rms nominal (C2 / C4), 6 / 12 A rms peak
  for 2 s, "Sampling rate 16 kHz" (loop not named), PTC input, BiSS-C on both encoder inputs, STO
  SIL 3 / PL e Cat 4 with TÜV Rheinland certificate 01/205/5640.01/23.
- KEB F6/S6 programming manual 20294260 EN V3.0: p. 164 to 165 (CSP, 0x60B1, 0x60B2, 250 µs grid),
  p. 222 to 223 (BiSS-C frame, CRC 0x43, linear encoders BiSS-C unidirectional only).
- Inovance SV680N-INT User Guide EN B00: p. 185 (BiSS-C up to 32 bits, switching PTC), p. 270 to
  272 (feedforward sources and gains).
- Technosoft iPOS4850 and iPOS8015 technical references and BX-CAN data sheet P029.026.E201:
  "max 31 bits resolution".
- Triamec Servo Drive Setup Guide EP031 (2026-11-06): FeedForwardVelocity and
  FeedForwardAcceleration.

Read by the helpers from makers' documents (not repeated by hand): Copley XEC data sheet 16-01435
Rev04 and BEL data sheet 16-01438 Rev04; Triamec data sheet EP001, hardware manual EP003, EtherCAT
guide EP021, AN107; Nidec Digitax HD M753 Control User Guide 0478-0461-03 Issue 3; LS L7NH user
manual (IP Systèmes copy, covers the 400 V L7NHB); Metronix BL 4000-C manual V2.0; AMC DriveWare 7
User Guide and FE100 data sheet (2026-06-23); Panasonic SX-DSV03306 R13.2; Sanyo Denki M0020420F;
Omron 1S data sheet; HCFA SV760 manual V2.0; Friendess BCD manual V1.0; Zhensike C-series
hardware description; Syntec 1 kW drive manual; Tsino-Dynatron catalogue 2025; Prodrive Cygnus
leaflet 2026. The Moog, Unitek and Glentek fails rest on manual excerpts on third-party sites. The
Yaskawa Sigma-X fail rests on the maker's web page.

Stock pages opened on 2026-12-01: Klefinghaus (Festo C4 and C2), DigiKey Belgium (Festo,
Panasonic, TDK-Lambda, Mean Well), Oxni (Kollmorgen AKD and AKD2G), Mercateo (Copley), goto.si
(LS). RS, esd.equipment and SDS Drives values come from search snippets and are not confirmed.

Needs a browser (blocked or behind JavaScript): Festo product page 8143164 (Festo delivery time);
RS 193-551 stock; Nidec M753 parameter reference and Connect help; KEB COMBIVIS 6 manual; LS
Electric 200 V manual, Drive CM and STO certificate; Inovance hardware guide and STO certificate;
Panasonic A6 BiSS-C option; Delta A3-E encoder FAQ 2151; ABB MicroFlex e190 manual; Parker P
series; ESA MiniECO; JAT ECOVARIO portal; Allient Pyxmos manual (gated); Galil EDD manual
(sign-in); Copley AEV data sheet 16-01681 and BEL safety certificate (image); HIWIN E2 manual;
Tsino-Dynatron downloads; Beckhoff AX8000 manual (over 10 MB); EtherCAT Technology Group product
guide.

Mistake rules applied: pass or fail only from the maker's document
([loop rate mistake](../mistakes/2026-09-29_loop-rate-from-a-trade-article.md)); currents in rms
([price request mistake](../mistakes/2026-11-25_price-request-listed-a-current-we-do-not-need.md));
the encoder is the RSF AK MC 15 B of the current design
([old encoder mistake](../mistakes/2026-11-04_drive-check-used-the-old-encoder.md)).

</details>
