# 2026-12-01 — Asian linear motors with their own drives

**Role(s):** engineering, purchasing

## Goal

Niels asked which Asian makers sell a linear motor close to our MAXWELL MK21, together with a drive
that runs it. A maker that sells both often solves the linear motor rule (DRV-05) by design. The
drive must still meet the other hard requirements in
[`motor-drive.sysml`](../../modules/compact-stage/architecture/motor-drive.sysml). Stock is a ranking
point, not a requirement: if nothing is in stock we ask for a quotation.

What "close" means: a 3-phase linear motor with about 150 to 250 N continuous, at least about 370 N
for 1 s, and a mover about 100 mm wide or less. The MK21 gives 181 N continuous and 512 N for 1 s,
with an 86 mm wide mover.

## Work Done

### Short answer

- **No Asian motor and drive pair passes every hard requirement with our BiSS-C encoder.** The
  motors are not the problem. The makers' own drives fail on the encoder input (DRV-08) or on a
  certified STO (DRV-12), or their documents leave most points open.
- **Our motor already has an Asian second source: the HIWIN LMSA21** (known since the
  [log of 2026-11-25](2026-11-25_second-source-for-the-mk21-linear-motor.md)). HIWIN's own drives
  do not solve the drive problem. The E1 reads BiSS-C and EnDat only through a separate encoder
  box (fails DRV-08). For the E2 almost every point is open. HIWIN also owns the Israeli company
  Mega-Fabs, and who designed the E1 and E2 is not known.
- **Japanese pairs mostly fail on the encoder.** Yaskawa, Mitsubishi and Omron drives read a
  third-party linear encoder only through a converter box, so they fail with BiSS-C and with
  EnDat 2.2.
- **Changing to EnDat 2.2 opens one Japanese pair:** the Sanyo Denki DS035CC1 motor (200 N /
  390 N) with the SANMOTION G drive. The drive reads EnDat 2.2 only. Most other points are open,
  and the catalogue says "contact us" for safety standards with linear motors.
- **Two Asian drives are worth asking about for our present motor:**
  - **Leadshine EL8-EC030L:** STO SIL 3 / PL e certified by TÜV SÜD for the EL8 series
    (certificate Z10 077217 0034 Rev. 00). The manual for the linear version is not public.
    The manual of the rotary EL8-EC…F (V2.01) has velocity and torque feedforward gains
    (P01.10, P01.12) and the CiA 402 objects 0x60B1 and 0x60B2. That makes DRV-14 likely,
    but it is not confirmed for the linear version.
  - **Inovance SV680N-INT:** read again in the evening of 2026-12-01 (see the update below).
    Most hard points now pass in Inovance's own guides. Still open: the position loop rate
    (DRV-09), the STO testing body (DRV-12) and the EU Declaration of Conformity (DRV-11).
    The Belgian shop actintime.be lists it.

### Update: Inovance and Leadshine documents read

**Inovance SV680N-INT**, from the SV680N-INT User Guide EN B00 (data code PS00021314), the
SV680N Safety Guide EN A00 (19011489) and the SV680-INT Communication Guide EN. The two guides
were downloaded from actintime.be on 2026-12-01; the Inovance EU download page does not list
SV680 documents.

| Requirement | Result | Source |
| --- | --- | --- |
| DRV-05 linear motor, no Hall sensors | Pass | User guide p. 204 (magnetic pole auto-tuning); the communication guide names linear motors |
| DRV-06 PTC | Pass. Trips between 1.8 and 3.85 kΩ, inside the MK21 band (≤ 1,650 Ω below, ≥ 3,990 Ω above the trip temperature) | User guide §6.10.3.1, p. 134 |
| DRV-07 EtherCAT CiA 402 | Pass. CSP, DC sync mode | Communication guide p. 64 and 70 |
| DRV-08 BiSS-C 32 + 2 bits, CRC | Pass. Data length up to 32 bits; the status bits are set apart (H00.44, "generally 2-bit"); CRC mode; error bit alarm | User guide p. 185, 189, 195 |
| DRV-10 frequency response | Pass (helper reading, open and closed loop) | User guide p. 293 to 295 |
| DRV-13 fault stops | Pass. Software position limit, position deviation too large, encoder alarms (740.x) | User guide §12.3 p. 464, p. 195, p. 269 |
| DRV-14 feedforward | Pass. Speed and torque feedforward from 0x60B1 / 0x60B2, with gains | User guide p. 270 to 272; communication guide p. 70 |
| DRV-09 position loop rate | NC. Not stated in any of the three guides | — |
| DRV-11 CE | NC. The safety guide lists the Low Voltage, EMC and Machinery directives with their standards; the declaration itself was not seen | Safety guide §1.3 |
| DRV-12 STO | NC. SIL 3, SILCL 3, PL e, Cat. 3 for the safety models (code ending in S). No testing body or certificate is named | Safety guide §1.3, p. 15 |

**Leadshine EL8:** only the rotary manual (EL8-EC…F, V2.01, leadshine.com) and the EL8-L data
sheet D250211 could be read. The data sheet gives the EL8-EC030L at 3.0 A rms and names BiSS-C
for the linear motor scale. The BiSS-C bit limit, phasing without Hall sensors, the PTC input,
the loop rate and a Bode tool remain NC for the linear version.

### Motor and drive pairs

NC means not confirmed in the maker's own document. NC is never a pass.

| Maker | Motor (continuous / peak force, mover width) | Own drive | Drive result | Europe |
| --- | --- | --- | --- | --- |
| HIWIN (TW) | LMSA21: 181 / 512 N, 86 mm. Same data as the MK21 | E1 (ED1) / E2 (ED2F) | E1: DRV-08 fail (encoder box). E2: BiSS-C and STO in a brochure snippet only. Design origin open (Mega-Fabs) | HIWIN GmbH (DE). Quotation |
| Sanyo Denki (JP) | DS035CC1: 200 / 390 N. Width and pole pitch NC | SANMOTION G | Fails with BiSS-C. Reads EnDat 2.2, so it may pass with an EnDat head. STO TÜV SÜD SIL 3 / PL e, but "contact us" for linear motors. CiA 402, loop rate, feedforward NC | Sanyo Denki Europe. Quotation |
| LS Electric (KR) | C058 / C072 / C100 series. Values NC (catalogue text did not extract) | L7NHA | BiSS-C and EnDat 2.2 listed. Frame length, loop rate, Bode tool NC. STO has no testing body in the manual | LS Electric Europe (NL), IP Systèmes (FR), Servotecnica |
| Nikki Denso (JP) | NVA-BM D (coreless): 200 / 600 N, needs a large heat sink | VPH / VPH-HD | EnDat 2.2 and RESOLUTE listed as options. BiSS-C not named. Almost everything NC | No European seller found |
| Panasonic (JP) | No own motor. Partner motors (Sodick, Nippon Pulse, IKO and others) | MINAS A6L / A6BL | BiSS-C only with option "0C0" (NC on EtherCAT). The RSF MC 15P encoder (Panasonic protocol) is on Panasonic's list. Akribis is a partner: excluded | Panasonic Industry Europe. Quotation |
| Delta (TW) | ECM-PF802: 248 / 760 N, 80 mm (catalogue text jumbled, check by eye) | ASDA-A3-E | BiSS-C on the A3-E not confirmed. STO testing body not found | Delta EMEA. Quotation |
| Chieftek (TW) | LM-CB2-60: 198 N with heat sink / 563 N | Will1-B3 / Will1-D | Will1-B3: no STO (DRV-12). Will1-D: 48 V (DRV-04). No newer drive | actintime.be sells Chieftek motors |
| Yaskawa (JP) | SGLFW2-30A230A: 180 / 540 N, 55 mm | Sigma-7 | DRV-08 fail: needs a converter, also for EnDat | Yaskawa Europe |
| Mitsubishi (JP) | LM-H4MP3C-21T: 180 / 500 N, 55 mm | MR-J5 | DRV-08 fail: Mitsubishi protocol or A/B/Z, other scales through a box | Mitsubishi Electric Europe |
| Omron (JP) | R88L-EC-FW-0606: 160 / 400 N, 24 mm pole pitch | G5 linear | DRV-08 fail: A/B/Z, Mitutoyo and Magnescale only | Omron Europe |
| Estun (CN) | No data found | ED3L | DRV-12 fail: STO on a shared input | Quotation |
| RS Automation (KR) | None | CSD7 | DRV-08 fail: 21-bit BiSS | - |

Also checked, no pair: Leadshine, Kinco, Weihong and Tsino-Dynatron (no linear motor data found),
PBA Systems (data behind a registration), THK and IAI (only complete actuators with their own
controllers), NSK, Han's Motor, TBI Motion. Excluded: Akribis and Googol.

### What this means for the motor question

- A new Asian motor brings no drive that passes. The motors of Yaskawa (SGLFW2-30A230A) and
  Mitsubishi (LM-H4MP3C-21T) match our forces well, but they would still need a third-party
  drive, just like the MK21.
- Keeping the MK21 (with the HIWIN LMSA21 as second source) and choosing the drive separately is
  still the simplest route.
- An encoder change to EnDat 2.2 adds only Sanyo Denki in Asia, and it is not confirmed.

## Decisions Made

None.

## Open Questions

1. **Leadshine:** the EL8-EC030L manual. Does it read a 32-bit BiSS-C position with 2 status bits
   and CRC, find the phase without Hall sensors, read a PTC, run the position loop at 4 kHz or
   faster, have velocity and acceleration feedforward, and a Bode plot or a loop-rate recorder?
   Does the TÜV SÜD certificate cover the linear version?
2. **Inovance:** the STO testing body and certificate number, the position loop period in CSP
   mode, the EU Declaration of Conformity, and the currents of the SV680NS2R8I in rms.
3. **HIWIN:** is the E2 drive a HIWIN or a Mega-Fabs design? The E2 manual (BiSS-C frame, loop
   rate, STO certificate).
4. **Sanyo Denki:** STO for linear motors, CiA 402 CSP, feedforward, the loop rate, and a PTC
   input on the SANMOTION G.

## Next Steps

- Read the blocked documents with the Claude in Chrome extension, or by hand. The list is below.
- Ask Leadshine Europe and Inovance Europe the questions above, if Niels wants to follow these
  drives.

<details>
<summary>Sources, method and pages that need a browser</summary>

Method: two parallel searches on 2026-12-01 (Japan and Korea; China, Taiwan and the rest of Asia).
Each maker was stopped at the first hard fail in the maker's own document. Checked by hand: the
Leadshine TÜV SÜD certificate Z10 077217 0034 Rev. 00 (L8 and EL8 series, SIL 3, PL e, Cat. 3;
leadshine.com download, and the Leadshine news item of 28 May 2024), and the Sanyo Denki
SANMOTION G catalogue S1062B00425.10 (DS035CC1 listed; "for the compliance with safety standards
of linear servo motors, contact us").

Read by the helpers in makers' documents: Yaskawa Europe brochure "Linear Motors, Linear
Sigma-Series"; Heidenhain product information ID 816339; Mitsubishi leaflet SV2511-1E and manual
SH(NA)030111ENG; Omron data sheet SysCat_I160E-EN-03 and manual I577-E1-06; Nikki Denso manuals
TI-14240 Ver. 2.0 and TI-014311 Ver. 3.1; LS Electric linear motor catalogue 2021.10 (IP Systèmes
copy); Panasonic A6L web page and feedback scale partner page; HIWIN GmbH drives catalogue and E1
specification MD04DE02-1911; Chieftek LM_en.pdf (2025-02) and Will-01-Z41-EN (2026/04); Delta ECML
catalogue DELTA_IA-ASM_LU-ECML_C_EN_20220106; Inovance SV680N-INT User Guide EN B00; Leadshine
EL8-L brochure; Estun ED3L bus linear drive manual V1.01; RS Automation CSD7 catalogue CA015A. The
HIWIN LMSA21 values were read on a distributor page; the 2026-11-25 log has the HIWIN sources.

Needs a browser: HIWIN E2 manual, EtherCAT manual and Thunder manual
(motioncontrolsystems.hiwin.com does not resolve here); Leadshine EL8-L manual (linear version);
Inovance SV680-INT hardware guide PS00015494; Delta ASDA-A3-E manual; Sanyo
Denki manuals M0020418, M0020420, M0020415 and M0020416; Nikki Denso tau-LINEAR catalogue; LS
Electric linear catalogue pages 6 to 12 and 26; Panasonic partner catalogues; Yaskawa SGLF2 page
(pole pitch, thermal protector); Mitsubishi MR-J5 linear encoder list; Chieftek LM_en.pdf p. 35
(read the table by eye); PBA MaxTune catalogue (needs a registration; ask Niels first).

Mistake rules applied: pass or fail only from the maker's document
([loop rate mistake](../mistakes/2026-09-29_loop-rate-from-a-trade-article.md)); compare the part
that the design uses ([guide block mistake](../mistakes/2026-11-24_compared-an-old-guide-block-instead-of-the-design-part.md)).

</details>
