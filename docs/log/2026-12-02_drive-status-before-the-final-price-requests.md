# 2026-12-02 — Drive status before the final price requests

**Role(s):** engineering, purchasing

## Goal

Niels wants to send the final price requests (RFQ, request for quotation) on 2026-12-03 and order
a drive in the week of 2026-12-07 at the latest. He asked to go through the recent drive logs,
list the drives whose specifications still need checking, and make sure no drive maker was
missed. Triamec is dropped: too expensive (Niels, 2026-12-02).

## Work Done

### Short answer

- **Still no drive is confirmed to pass every hard requirement and ship from stock.** The two drives
  that pass on paper are the Kollmorgen AKD2G-SPE-6V03S-A1F3-0000-A (4 to 9 weeks) and the Copley
  XEC-230-09. The XEC passes except the length of the BiSS-C position it reads.
- **The Copley XEC is now faster than we wrote.** On 2026-12-01 Eltrex wrote that Copley can ship
  1 piece in 8 to 9 weeks. The log of 2026-12-01 said 18 weeks.
- **The Festo CMMT-AS-C4-3A-MP-S1 is still the only candidate on the shelf.** Klefinghaus showed
  it in stock on 2026-12-01. Linear motors, the loop rate, DRV-10 and DRV-14 are still not
  confirmed. **The Festo questions of 2026-11-30 have not been sent.** No mail to Festo, Oxni or
  Klefinghaus was found.
- **The DynamicDrives draft is outdated.** The draft of 2026-12-01 (not sent) asks for 5.9 A rms
  as a requirement and a moving mass of 40 kg at 2 m/s. Since 2026-12-01 the hard peak is
  4.0 A rms (DRV-02). 5.9 A rms is a preference (DRV-P9), and the top speed is 10 m/min. It also
  does not ask about DRV-14 or DRV-10 way (b). This is the mistake of
  [2026-11-25](../mistakes/2026-11-25_price-request-listed-a-current-we-do-not-need.md) again.
- **The Inovance mail of today cites the wrong flyer.** The 62.5 µs position loop is in the
  Inovance **SV670P** flyer and the SV660N flyer, not in an SV680 document. Checked by hand in
  both flyers. The SV680N-INT position loop rate (DRV-09) stays not confirmed. Inovance must
  answer it.
- **The gap search found three new drives with no hard fail.** About 60 makers had been found
  earlier but never checked. Three parallel searches checked them today. New candidates, all
  with open points: the Panasonic MINAS A6BM with the BiSS-C option "0C0", the Delta ASDA-A3-E /
  A3-EP, and the Megmeet M6-L. The Kollmorgen S700 is a fourth lead. None is confirmed for the
  position loop rate.
- **Coverage.** About 200 makers or product lines are now in the logs (an estimate). About 30 small makers were
  not reached: their documents are not public, or the page was blocked. The EtherCAT Technology
  Group product guide, the best full list, still blocks this machine. So "every maker in the
  world" is not proven. It is very likely that no major maker of a 230 V EtherCAT drive with
  BiSS-C is missing.

### Drives that are still open, and what each one needs

NC means not confirmed in the maker's own document. NC is never a pass.

| Drive | Delivery known | Still NC | Who must answer |
| --- | --- | --- | --- |
| Kollmorgen AKD2G-SPE-6V03S-A1F3-0000-A | 4 to 9 weeks (Oxni). About 6 weeks (DynamicDrives, 30 Oct) | None of the hard requirements. Open: 32-bit BiSS-C on X23, PTC pins on X23, plugs, new price | DynamicDrives (draft to fix) |
| Copley XEC-230-09 | 8 to 9 weeks (Eltrex, 2026-12-01) | DRV-08: longest BiSS-C position (asked through Eltrex on 2026-11-23, no answer yet) | Eltrex / Copley |
| Festo CMMT-AS-C4-3A-MP-S1 | In stock (Klefinghaus, 4 pieces, € 980.93) | DRV-05, 09, 10, 13, 14. 32-bit BiSS-C (an older Festo document says 24 bits). DoC | Festo |
| Inovance SV680N-INT | Asked today (Act in Time) | DRV-09, DRV-11 (DoC), DRV-12 (testing body). STO only on the S models | Act in Time / Inovance |
| Panasonic MINAS A6BM, BiSS-C option "0C0" (order code MCDLT35BM0C0, built from Panasonic's rules, not seen in a price list) | Not known. No European stock found | DRV-08 frame length, 09, 10 (phase), 11, 12 (testing body). Is "0C0" sold in Europe? | Panasonic Industry Europe (new) |
| Delta ASDA-A3-EP (or A3-E) | Not known. DigiKey shows B3 at 32 weeks | DRV-01/02 per size, 08 frame length, 09, 10, 12 (testing body), 14 gains | Delta Electronics Europe (new) |
| Megmeet M6-L (220 V, 2.8 A) | Not known. No European seller found | DRV-09, 10 (phase), 11, 12 (STO without SIL or body: may fail), BiSS-C status bits and CRC, 0x60B1 / 0x60B2 | Megmeet (new) |
| Kollmorgen S703 (S700, EtherCAT) | Not known | DRV-05, 06, 13, 14, CSP mode, BiSS-C frame length, STO body | DynamicDrives (add to the same mail) |
| Leadshine EL8-EC030L | Not known | Linear manual not public: DRV-05, 06, 08 frame, 09, 10, 14 | Leadshine Europe |
| KEB COMBIVERT S6 size 07 | Possibly discontinued | DRV-05, 10, 13 | KEB |
| Nidec CT Digitax HD M753 | Backorder (UK) | DRV-14 (no torque offset in CSP), 08, 10, 13 | Not worth an RFQ now |
| INVT DA200A (linear version) | Not known | DRV-08 frame, 09, 10 (scope only), 12 | Not worth an RFQ now |

### Gap search of today: new results

| Region | Makers checked | New results |
| --- | --- | --- |
| Europe and Americas | Hanning, Berghof, Schmidhauser, Gefran, Systec, Schneider Lexium 52, Kuhnke, Bachmann, ARADEX, Jetter, TDE Macno, Ever, Motor Power Co., Applied Motion, Western Servo Design, ORMEC, IntelLiDrives, Elmark, JVL, SERAD, Phase Motion Control, ENIKA, Infranor, Varedan, ElectroCraft, Trust Automation, Dunkermotoren, maxon, NUM, Sieb & Meyer, JAT, ABB, Kollmorgen S700 | Fail: Lexium 52 (DRV-07, Sercos), ElectroCraft PRO (DRV-12, a Technosoft relabel), Trust Automation TA4000C (DRV-04), Dunkermotoren BGE 6060 (DRV-08), maxon MAXPOS (DRV-04). Open: Kollmorgen S703, NUM MDLUF (BiSS only for Renishaw RESOLUTE), Sieb & Meyer SD2S, JAT ECOviva, Infranor XtrapulsPacHP |
| Japan, Korea, Taiwan, India | TECO, Higen, Lite-On, Tamagawa, Toshiba, Hitachi, Bharat Bijlee, Mecapion, Oriental Motor, Keyence, Chieftek, HIWIN D1-N, Panasonic, Delta | Fail: Oriental Motor AZ and Keyence SV3 (DRV-05), Chieftek TC1-B (DRV-12). Bharat Bijlee builds KEB drives under licence. Open: Panasonic A6BM "0C0", Delta A3-E / A3-EP |
| China | Sinee, Xinje, Raynen, Maxsine, Moons', Rtelligent, Han's, Lichuan, Hollysys, Wecon, Step, Zhongda, KPOWER, Hikrobot, Megmeet, Topband, Dorna, GSK, HNC, Laimeng, Yankong, Hechuan, INVT, Inovance, Leadshine, Weihong | Fail: Sinee EA350 (DRV-07). Open: Megmeet M6-L, INVT DA200A, Maxsine EP5. Most others show no drive with linear motors and BiSS-C |

**New Israeli link (not confirmed):** the Akribis parent company sells Trust Automation drives
(AGD155 manual p. 2). Treat Trust Automation as linked to Akribis. Its drive fails DRV-04 anyway.
A snippet of the HIWIN D1 brochure again names Mega-Fabs.

## Decisions Made

No purchase decision. Triamec is dropped (price, Niels).

## Open Questions

1. Order next week means: the Festo drive from stock, or the Kollmorgen AKD2G or Copley XEC with
   6 to 9 weeks. Which delivery is acceptable if Festo fails?
2. The Copley BiSS-C frame length has been open since 2026-11-23. Without it the XEC cannot pass
   DRV-08.

## Next Steps

Price requests for 2026-12-03, in this order:

1. **Festo** (CMMT-AS-C4-3A-MP-S1): send the questions of
   [2026-11-30](2026-11-30_drives-from-stock-in-europe.md), with DRV-14 and DRV-10 way (b) added.
   Ask Klefinghaus to hold stock.
2. **DynamicDrives** (Kollmorgen AKD2G, and the S703 as a reference): fix the draft first. Write
   the hard requirements with their short names, in rms: DRV-01 2.0 A rms, DRV-02 4.0 A rms for
   1 s. Put 5.9 A rms as a preference, and remove the 2 m/s and 40 kg values. Ask for the lead
   time for 1 and 2 pieces.
3. **Eltrex** (Copley XEC-230-09): ask again for the BiSS-C frame length, and for a firm 8 to
   9 weeks on the quotation.
4. **Act in Time** (Inovance): correct the flyer in today's mail. Ask for the SV680N position loop
   period in CSP from Inovance's own document.
5. **Panasonic Industry Europe** and **Delta Electronics Europe**: new requests with the open
   points above. Their answers will likely come after the order date. They are a second source for
   later batches.
6. Optional: Megmeet M6-L (STO certificate first, because it may fail DRV-12).

<details>
<summary>Sources and method</summary>

Read: the drive logs of 2026-11-25 to 2026-12-01 and `docs/servo-drive-selection.md`. Mail read
with the Gmail connector on 2026-12-02: the Eltrex thread (Copley delivery 8 to 9 weeks,
2026-12-01; XEC firmware 4.36 on delivery, 4.60 and 4.92 available; BiSS clock 500 kHz, 2.5 MHz
or 4 MHz), the Act in Time thread (quote request sent 2026-12-02), and the DynamicDrives draft of
2026-12-01. No mail to or from Festo, Oxni, Klefinghaus or Triamec was found after 2026-11-28.

Gap search: three parallel helpers (Europe and Americas; Japan, Korea, Taiwan, India and
South-East Asia; China), each about 40 minutes. Each stopped a maker at the first hard fail in the
maker's own document. Checked by hand: the Inovance SV670P flyer and the SV660N flyer (position and
speed loop cycle time 62.5 µs, current loop 1.6 µs), and the Megmeet M6-L Servo System User
Manual V1.0 (BiSS-C input, "General STO function" with no SIL). Read only by helpers: Panasonic
SX-DSV03306 R13.2 and SX-DSV03335 R9.0 and the A6L product page ("0C0" converts frame C to F to
BiSS-C); Delta FAQ 2151 (BiSS-C on A3-F/M/E) and Delta news of 2026-01-20 (A3-EP STO SIL 3 / PL e);
Kollmorgen S700 catalogue p. 37 to 40 (copy on micromech.co.uk); NUM MDLUF brochure 2024; INVT
DA200A-UL user manual V1.2; Maxsine EP5 selection manual; ElectroCraft A11357 Rev1; Trust
Automation TA4000C data sheet.

Blocked: kollmorgen.com (S700 manuals), all ABB MicroFlex e190 pages, ethercat.org product guide,
DirectIndustry PDFs (Phase Motion Control), Sieb & Meyer downloads (login), JAT one-pager (404),
HIWIN D1 PDFs (404), TECO JSDG3-E catalogue, Delta A3 manuals, varedan.com (empty),
westernservodesign.com (does not resolve).

Mistake rules applied: pass or fail only from the maker's document
([loop rate mistake](../mistakes/2026-09-29_loop-rate-from-a-trade-article.md)); hard
requirements in rms with their short names
([price request mistake](../mistakes/2026-11-25_price-request-listed-a-current-we-do-not-need.md));
the encoder is the RSF AK MC 15 B of the current design
([old encoder mistake](../mistakes/2026-11-04_drive-check-used-the-old-encoder.md)).

</details>
