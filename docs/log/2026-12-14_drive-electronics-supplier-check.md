# 2026-12-14 — Drive electronics: where to buy the cabinet parts

**Role(s):** engineering, hardware

## What changed

Each part of the drive-electronics cabinet was checked at the usual shops, in this order:
Conrad, then Farnell, then RS Components. Most parts are at Conrad. Five parts must come from
Farnell or RS. Six points need a decision by Niels before parts are ordered. Nothing in the bill of
materials changed: shops and order numbers stay out of it (ADR-006 of doqs, "Money leaves the bill
of materials"). Prices are left out of this note too, because they change every week.

## Why it matters

The cabinet can now be ordered from three shops instead of many. The search also showed two
problems in the concept: the IEC inlet with switch and fuse does not exist at these shops, and the
USB hub has a USB-B input while the wall port is USB-C.

## What you need to do

The six decisions below were answered the same day (see "Answers"). Two points still need you:
open the Conrad pages of the reset button and the USB feed-through (Conrad blocks automated
reading), and ask Inovance for the STO input current. Then send the data sheet and the STEP file
of each part you buy, so it can be added to refaqt/stoq.

### Where to buy each part

Conrad pages could not be read directly (the site blocks automated reading). Conrad numbers come
from search results: check stock when you order.

| Tag | Part | Shop | Order no. | Exact or alternative |
| --- | --- | --- | --- | --- |
| — | Enclosure Rittal AX 1360.000, 600 × 600 × 350, IP66 | Conrad | 2251374 | Alternative: 500 × 600 × 300 is not at Conrad. Smaller fallback: AX 1350.000, 500 × 500 × 300 (Conrad 2251384), plate is small |
| — | DIN rail Striebel & John ZX22 | Conrad | 2328421 | Exact |
| — | Wiring duct OBO LK4 60040, 2 m | Conrad | 1962750 | Exact |
| X0 | Schurter EC11.0001.001: C20 inlet with 2-pole switch, no fuse | RS | 1737814 | Alternative (decision 2) |
| — | Mains cord Bachmann 352.174, C19, 2 m | Conrad | 1839104 | Exact |
| F11–F13 | Fuse holder Schneider A9N15651 | Conrad | 1863614 | Exact |
| | 12 A gG fuse Schneider DF2CN12 | RS | 2199055 | Not at Conrad |
| Z11–Z13 | EMC filter Schaffner FN2090-10-06 | Conrad | 554094 | Alternative for FN2090-8-06 (decision 1) |
| K11–K13 | Contactor Schneider LC1D09BD | Conrad | 1667514 | Exact |
| K2 | Safety relay Pilz PNOZ s4 24 V DC 3n/o 1n/c (750104) | Conrad | 2182829 | Exact |
| G1 | 24 V supply Mean Well HDR-60-24 | Conrad | 1894079 | Exact |
| S1 | E-stop Schneider XB5AS8444 (2 NC, Ø40, turn to release) | Conrad | search XB5AS8444 | Exact. The yellow background label is sold apart: not found yet |
| S2 | Reset button Schneider XB5AA61 (blue, 1 NO) | RS | 815-4124 | Exact. Not at Conrad; Farnell has the data sheet, no order number found. Not chosen: see answer 5 |
| S2 | Reset button Schneider XB4BW36B5 (blue, lit) | Conrad | 446689 | Alternative (answer 5). Contacts and lamp voltage not confirmed: open the page |
| X1 | Terminal Phoenix PT 4 (3211757) | Conrad | 734297 | Exact |
| X2 | Terminal Phoenix PT 4 BU (3211760) | Conrad | search 3211760 | Exact |
| PE | Terminal Phoenix PT 4-PE (3211766) | Conrad | 734378 | Exact |
| | Bridges FBS 50-6, cut to length | Conrad | 565955 (pack of 10) | Answer 6. Phoenix allows cutting: not confirmed (its site blocks automated reading) |
| | End clamp E/NS 35 N | Farnell | 2450568 | Not at Conrad |
| | End cover D-ST 4 | RS | 4580897 | Not at Conrad |
| — | Shield clamps SK 14 and SK 8 | Conrad | 740532, 740513 | Exact |
| — | Shield rail NLS-CU 3/10 and insulating holders AB/SS | Conrad | 743440, 586058 | Exact |
| — | Cable entry frame icotek KEL 24\|10 with grommets KT 7 and KT 8 | Conrad | 418613, 418680, 418681 | Alternative: 10 openings, not 12. No blank grommet found |
| — | Fan Rittal SK 3237.100 and outlet filter SK 3237.200 (option) | Conrad | 521041, 2201166 | Exact |
| — | Wire HELU H07V-K and H05V-K; LAPP 0.75 mm² dark blue and dark blue/white | Conrad | by the metre | 4 mm² green-yellow only on 100 m reels |
| — | Ferrule boxes Phoenix 3202960 and 3202973 | Conrad | search the Phoenix number | Exact |
| X3 | USB feed-through TRU COMPONENTS TC-9534340, USB-C outside, USB-A inside, panel 1 to 10 mm | Conrad | 2383585 | Answer 3. From a search result only: open the page, check the cap and a metal body |
| — | USB-A to USB-B cable, short, shielded (X3 to hub) | Conrad | not searched yet | Answer 3 |
| A2 | USB hub Exsys EX-1596HMVS | Conrad | 3796907 | Input is USB-B (decision 3) |
| — | Hub-to-drive cable StarTech USB2AC50CM and a clip-on ferrite | RS | 1863179 | Alternative: no shielded cable with a built-in ferrite found |

### Decisions for Niels

1. **EMC filter.** Take FN2090-10-06 from Conrad (recommended). The Schaffner FN2090 data sheet
   (2016) gives the 8 A and 10 A types the same filter values and the same case. Pass: 10 A at
   40 °C against 7.9 A per drive. The air in the cabinet must stay at or below 40 °C.
2. **Inlet.** No C20 inlet with switch and fuse is at Conrad, Farnell or RS. Recommended: Schurter
   EC11 from RS, and a separate fuse for the 24 V supply branch (value from the HDR-60 data sheet).
   The EC11 current rating is not confirmed yet. Still open: a 16 A inlet may be too small for
   three drives at full load (3 × 7.9 = 23.7 A).
3. **USB.** Keep the USB-C wall port with a USB-C to USB-B cable inside, or change to a Neutrik
   NAUSB-W feed-through (USB-A/B, Conrad 746647) with a USB-B port outside.
4. **Safety relay and STO.** Each PNOZ s4 contact needs at least 3 mA. Each contact feeds three
   drive STO inputs. The STO input current is not in the Inovance manuals: not confirmed. Ask
   Inovance, or measure it on the drive we have.
5. **Reset button.** Buy XB5AA61 at RS.
6. **Terminal bridges.** Cut a Conrad FBS 50-6 to length (not confirmed that Phoenix allows this),
   or buy FBS 10-6 from Farnell.

### Answers (Niels, 2026-12-14)

1. **EMC filter:** FN2090-10-06 from Conrad.
2. **Inlet:** Schurter EC11 from RS, without a fuse. The 24 V supply G1 gets its own 2-pole fuse
   holder F2, the same type as the drive fuses. Its fuse value comes from the HDR-60 data sheet.
3. **USB:** look for a USB-A to USB-C way. Found at Conrad: a feed-through with USB-C outside and
   USB-A inside (TC-9534340). Inside, a short USB-A to USB-B cable goes to the hub. So the Cliff
   feed-through from Farnell is no longer needed.
4. **Safety relay and STO:** ask Inovance for the STO input current. Do not order the relay before
   the answer.
5. **Reset button:** look at Conrad first. No exact blue 22 mm 1 NO button was found there. The
   nearest is XB4BW36B5 (lit, blue). If its page shows 1 NO, take it; else buy XB5AA61 at RS.
6. **Terminal bridges:** cut a Conrad FBS 50-6 to length.

The wiring file, the tests, the bill of materials, the system model and the module README follow
these answers.

## How it was checked

- Shop numbers come from searches restricted to each shop's site. Conrad pages could not be
  opened, so stock and article details there are not confirmed.
- The filter comparison was read from the Schaffner FN2090 data sheet itself (selection table,
  page 2, and dimensions, page 4).
- Ratings of the other parts are not yet checked against their data sheets. That happens when
  each part is added to refaqt/stoq.
- The USB feed-through and the reset button at Conrad come from searches restricted to conrad.be.
  Their pages were not opened.

<details>
<summary>Technical notes</summary>

- FN2090 selection table (data sheet 2016, p. 2), standard types, rated at 40 °C (25 °C):
  - FN2090-8: 8 A (8.9 A), 0.67 mA leakage at 230 V 50 Hz, 8 mH, Cx 0.47 µF, Cy 3.3 nF,
    Cy1 1.0 nF, 330 kΩ, 330 g.
  - FN2090-10: 10 A (11.2 A), the same values, 369 g.
  - Both share the case of 113.5 × 57.5 × 45.4 mm, holes 103 mm apart (p. 4), and the attenuation
    chart "6 to 10 A types" (p. 2).
  - Leakage of three filters: 2.0 mA, up to twice that if the neutral breaks. The drive manual
    asks for an RCD of at least 300 mA for several drives (User Guide B00 p. 1527).
- Pilz PNOZ s4 operating manual: minimum contact load 3 mA, 0.04 W at 24 V DC.
- Sources:
  - Schaffner FN2090 data sheet, RS copy: https://docs.rs-online.com/2b70/0900766b81523f00.pdf
  - Pilz PNOZ s4 manual: https://www.pilz.com/download/open/OM_PNOZ_s4_21396-EN-23.pdf
  - Mean Well HDR-60 data sheet: https://www.meanwell.com/Upload/PDF/HDR-60/HDR-60-SPEC.PDF
  - Schneider XB5AA61 data sheet, Farnell copy: https://www.farnell.com/datasheets/4166287.pdf

</details>

## Related

- [Drive electronics: a cabinet for up to three drives](2026-12-14_drive-electronics-cabinet.md)
- [Decision: drive electronics cabinet](../decisions/2026-12-14_drive-electronics-cabinet.md)
- Module README: `modules/compact-stage/modules/drive-electronics/README.md`, table "Parts to find"
