# 2026-11-30 — Lower speed targets allow a low DC bus. Low-voltage drives checked

**Role(s):** engineering, purchasing

## Goal

Niels asked whether the drive really needs a DC bus of about 320 V, and what happens with a lower
one. He then set new motion targets and asked for every drive that meets them:

- rapid moves at 10,000 mm/min (10 m/min) with a payload of at least 20 kg;
- at least 180 N at 5,000 mm/min.

The mains supply stays at 230 VAC.

## Work Done

### Short answer

- **The 320 V came from the top speed of 3 m/s (STG-09), not from the motor.** The MK21 makes a
  counter-voltage of 53.4 V per m/s. The drive must push against it. At 3 m/s and 180 N with a
  hot coil, that takes about 320 V. 600 V is only the highest voltage the MK21 allows.
- **The new targets need about 60 V.** 180 N at 5,000 mm/min needs 57 V with a hot coil. Rapid
  moves at 10 m/min with 24.2 kg need 48 V at 5 m/s², 82 V at 10 m/s² and 154 V at 20 m/s².
  No acceleration has been set yet.
- **All 230 VAC drives still pass.** They have about 325 V, which is more than enough. So the
  Kollmorgen AKD2G and the Copley XEC stay in the running. The lower targets only add
  low-voltage drives. A low-voltage drive needs its own AC/DC power supply from 230 VAC.
- **No low-voltage drive passes every hard requirement in the maker's documents yet.**
- **Strongest new drive: Triamec TSD80 or TSD130, revision 6 (Switzerland).** Confirmed by hand
  in the hardware manual and the data sheet: a DC bus of 24 to 90 V (TSD80) or 24 to 137.5 V
  (TSD130), 100 kHz current and position loops, BiSS C and EnDat 2.2, and a Bode plot in the
  setup software. The helper also read: STO SIL 3 / PL e, phasing without Hall sensors, a
  following error trip, software limits and CiA 402 for EtherCAT. Open: which body certified the
  STO, the 32-bit BiSS position, the PTC trip level, price and delivery. Each unit has two axes.
- **New lead: the Kollmorgen AKD2G on a low DC bus.** Kollmorgen has an application note "AKD2G
  Low Voltage DC Operation". A search snippet gives 17 to 370 V DC for some models. Kollmorgen
  blocks this machine, so it needs Chrome. This matters little now, because the AKD2G also works
  from 230 VAC.
- **Near miss: Novanta (Ingenia) Everest XCR.** 80 V, a 25 kHz loop, the same BiSS-C frame as our
  encoder, a settable PTC trip and a TÜV STO certificate. But the maker's FAQ says linear motors
  are not supported (DRV-05).
- **Asian low-voltage drives do not fit.** Most are made for automated guided vehicles: they run
  only the maker's own rotary motors and encoders, at 48 to 60 V.
- **New Israeli link: HIWIN owns Mega-Fabs Motion Systems** in Yokneam, Israel, since 2009 or
  2010 (EtherCAT member page and company profiles). One profile says Mega-Fabs develops drives for
  the HIWIN group. It is not proven that the HIWIN E1 or ED1 drives are a Mega-Fabs design. The
  Mega-Fabs APOLLO drive is excluded.

### Bus voltage against speed and force

Hand calculation from the MK21 data sheet: back EMF 53.4 V per m/s, force constant 92.5 N per
A rms, 19.0 Ω and 64 mH line to line with the coil at 120 °C, 30 mm pole pitch, sine
commutation, 90 % use of the bus. Moving mass 24.2 kg: 20 kg payload plus about 4.2 kg for the
carriage, forcer and read head (an estimate from the CAD model, not weighed). Not a measurement.

| Case | Force | Current | DC bus needed |
| --- | ---: | ---: | ---: |
| 180 N at 5,000 mm/min | 180 N | 1.95 A rms | 57 V |
| Rapids at 10 m/min, 5 m/s² | 121 N | 1.31 A rms | 48 V |
| Rapids at 10 m/min, 10 m/s² | 242 N | 2.62 A rms | 82 V |
| Rapids at 10 m/min, 20 m/s² | 500 N | 5.4 A rms | 154 V |

Top speed against bus voltage, same model:

| DC bus | No load | 180 N | 500 N |
| ---: | ---: | ---: | ---: |
| 48 V | 0.57 m/s | not reached | not reached |
| 80 V | 0.95 m/s | 0.34 m/s | not reached |
| 95 V | 1.13 m/s | 0.51 m/s | not reached |
| 170 V | 2.0 m/s | 1.34 m/s | 0.32 m/s |
| 325 V | 3.9 m/s | 3.05 m/s | 1.67 m/s |

At 48 V, 180 N at 5,000 mm/min works only with a cold coil (44 V). So a drive must allow at least
60 V, and better 80 V or more.

### Low-voltage drives checked

NC means not confirmed in the maker's own document. NC is never a pass.

| Drive | Bus | A rms cont / peak | Verdict | Main point |
| --- | --- | --- | --- | --- |
| Triamec TSD80-06 / TSD130-10, rev 6 | 24–90 V / 24–137.5 V | 4.2 / 4.2; 10 / 14.1 | Open | Strongest. STO body, 32-bit BiSS, PTC, price NC |
| Copley Accelnet Plus BEL-090-06 | 14–90 V | 2.1 / 4.24 | Open | BiSS B and C, 4 kHz position loop, STO SIL 3 / PL e from TÜV. Data sheet from 2013. Still sold, Bode, EU seller NC |
| Copley AEP-180-09, AEV-180-10 | up to 180 V | NC | Open | Excerpts only |
| Kollmorgen AKD2G on DC | 17–370 V (snippet) | 3 A class | Open (lead) | Needs the application note |
| JAT ECOVARIO 214 | 24–150 V | 14 A max (rms NC) | Open, leans fail DRV-10 | Software shows an oscilloscope only |
| Allient Pyxmos | 22–90 V | NC | Open | 20 kHz loops, BiSS-C. STO not mentioned |
| LinMot C1250-MI | 24–85 V | NC | Open, leans fail DRV-10 | Same software as the C1450, which failed DRV-10 |
| Galil EDD-37012 | 20–80 V | NC | Open | Listings only. STO probably missing |
| Novanta Everest XCR | 8–80 V | 31.8 / 42.4 | Fail DRV-05 | No linear motors (maker's FAQ) |
| Technosoft iPOS8020 BX-CAT | 12–80 V | 14.2 / 28.3 | Fail DRV-10 (provisional) | Scope and logger only. Owned by Moons' |
| AMC FlexPro FE100, DigiFlex DZEANTU | 18–90 V / 40–175 V | 25 / 35; 10 / 14 | Fail DRV-10 | DriveWare has an oscilloscope only |
| ETEL AccurET VHP | 15–100 V | NC | Fail DRV-07 | TransnET only |
| maxon EPOS4, EPOS3 | 10–70 V | NC | Fail DRV-09 | 2.5 kHz and 1 kHz position loops |
| Leadshine ELD3-EC | 24–70 V | 5 / 12.5 | Fail DRV-08 | Own encoder protocol only |
| Panasonic MINAS A6V linear | 24 or 48 V | 1.5–2.5 | Fail DRV-08, DRV-12 | No BiSS, no STO |
| Sanyo Denki R ADVANCED 48 V | 48 V | NC | Fail DRV-08 | Linear: A/B pulse only |
| Servoland MOVO | DC 24–310 V | NC | Fail DRV-07 | No CiA 402 |
| Kinco iSMK, Rtelligent D5V, Mitsubishi MR-MD, LS Mecapion Pegasus | 24–70 V | — | Fail DRV-05 or DRV-08 | Own motors or encoders only |

Marginal, because the bus is 60 V at most: Chieftek Will1-D (55 V, no STO), Synapticon SOMANET
Node and Circulo, miControl mcDS, Novanta Capitan and Denali, Beckhoff ELM72xx, Festo CMMT-ST,
Wittenstein cyber simco drive 2, Servotecnica SVTE, Applied Motion SV200, Moons' M5DC, KSJ
Kyros, Delta ASDA-D3, Faulhaber MC 5010, Nanotec C5-E.

## Decisions Made

No decision. Three choices are open for Niels:

- Set the acceleration for rapid moves. It decides between 60 V and about 80 to 150 V.
- Decide whether to change STG-09 (3 m/s), STG-12 (100 W) and DRV-04 (320 to 600 V) to the new
  targets. Until then the SysML model keeps the old values.
- Decide whether the HIWIN link to Mega-Fabs rules out HIWIN drives.

## Open Questions

Add these to the Chrome search of the
[wide search entry](2026-11-30_wide-drive-search-all-makers.md):

1. **Kollmorgen AKD2G low-voltage DC operation.**
   kollmorgen.com/en-us/developer-network/akd2g-low-voltage-dc-operation,
   …/low-voltage-akd-operation, and the AKD2G-S installation manual (electrical data).
   Questions: DC bus range for the 6V03S, undervoltage trip, current rating at 60 to 150 V, CE
   scope below 300 V.
2. **Copley Accelnet Plus BEL-090-06 and AEP-180-09.**
   pdf.directindustry.com/pdf/copley-controls/accelnet-plus-ethercat-panel/13737-162133.html and
   the AEV data sheet 16-01681. Questions: still sold? A rms ratings, loop rates, the BiSS-C frame,
   Bode in CME for this family, a European seller other than Eltrex.
3. **JAT ECOVARIO 214.** jat-gmbh.info/deliverypublic/#/link?id=1784. Questions: rms current,
   BiSS-C, CiA 402, loop rate, Bode plot, STO certificate, PTC.
4. **Allient Pyxmos.** allient.com/product/pyxmos-module-servo-drive/ (data sheet, manual, CE
   declaration). Questions: STO, CiA 402, linear motors, Bode in MotionSet Pro, PTC.
5. **Galil EDD-37012 manual** (galil.com). Questions: STO, BiSS-C, loop rate, Bode in GDK.
6. **Moons' M5DC-510AECX** hardware manual (moons.com.cn). Questions: BiSS-C, linear motors, STO.
7. **HIWIN and Mega-Fabs.** mega-fabs.com and hiwinmikro.tw. Question: is any HIWIN drive (D1,
   D2T, E1, ED1, E2) a Mega-Fabs design?

Questions for Triamec (by email, not a browser): which body certified the STO; does a 32-bit
linear BiSS-C position fit the encoder data format; can the "PTC-1K" input trip between 1,650
and 3,990 Ω; is CiA 402 tested with a master other than TwinCAT; price and delivery of one
TSD80-06 or TSD130-10.

## Next Steps

- Niels sets the rapid acceleration and decides on the speed requirements.
- Ask Triamec the questions above.
- Run the Chrome search, with the seven items above added.

<details>
<summary>Sources and method</summary>

- Two parallel searches on 30 November 2026: low-voltage EtherCAT drives from Europe and the
  Americas, and from Asia. Each stopped a maker at the first hard fail in the maker's own
  document.
- Checked by hand: Triamec TSD80/TSD130 hardware manual EP003 (bus range table, 100 kHz current
  and position loops), data sheet rev 6 EP001 (24–90 V and 24–137.5 V, BiSS B and C), setup
  guide EP031 (Figure 35, Bode plot of the frequency response).
- Novanta Everest: Everest Series FAQs ("Voice coils and linear actuators are currently not
  supported"), TÜV Rheinland STO certificate 01/205/5800.01/25.
- Copley BEL data sheet Rev 6.01 (2013, distributor copy). Technosoft iPOS8020 manual P091.029
  and EasyMotion Studio II guide P091.034. AMC DriveWare user guide rev 7.4. maxon EPOS4 feature
  chart. Leadshine ELD3 user manual V2.0. Panasonic catalogue AQCTE0103E-2. Sanyo Denki manual
  M0010386K. Servoland "EtherCAT_limitation.pdf" (2023-11-24).
- HIWIN and Mega-Fabs: EtherCAT member page of Mega-Fabs ("As of 2010 the company is part of the
  Hiwin Taiwan group"), HIWIN company profiles on startupim (acquired 2009), mega-fabs.com.
- Mistake rules applied: pass or fail only from the maker's document
  ([loop rate mistake](../mistakes/2026-09-29_loop-rate-from-a-trade-article.md)); currents in rms
  ([price request mistake](../mistakes/2026-11-25_price-request-listed-a-current-we-do-not-need.md)).

</details>
