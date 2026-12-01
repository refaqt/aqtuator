# 2026-11-30 — New drive search: drives from stock in Europe, without the peak current rule

**Role(s):** engineering, purchasing

## Goal

Copley quoted a delivery time of 18 weeks for the XEC-230-09. That is not workable. Niels asked
for a new drive search with two changes:

- Ignore the peak current requirement DRV-02 (5.9 A rms for 1 s). The continuous current DRV-01
  (2.0 A rms) still applies.
- Look for drives that European suppliers or distributors have in stock.

Kollmorgen is still an option, but it is not sure that it can deliver in time.

## Work Done

### Short answer

- **No drive passes every hard requirement and is in stock in Europe today.**
- **Fastest drive that is already known to pass: the Kollmorgen AKD2G-SPE-6V03S-A1F3-0000-A.**
  The Swiss shop Oxni gives "approx. 4-9 weeks" at CHF 1,040.74. DynamicDrives quoted about
  6 weeks on 30 October. No European shop has a single-axis AKD2G with EtherCAT and BiSS-C on
  the shelf.
- **The only drive in stock in Europe that may pass: the Festo CMMT-AS-C4-3A-MP-S1 (part
  number 8143164).** Klefinghaus (Germany) shows "available immediately, 4 article in stock" at
  € 980.93 excluding VAT (checked by hand on 30 November). It reads BiSS-C, has STO at SIL 3 /
  PL e certified by TÜV Rheinland, and runs on 230 VAC. But three hard requirements are not
  confirmed: linear motor commutation (DRV-05), the position loop rate (DRV-09) and a Bode plot
  tool (DRV-10). Festo also states BiSS-C positions up to 24 bits. Our encoder sends 32 bits.
  Festo must answer these points before we buy.
- **Dropping DRV-02 does not add a new passing drive.** The drives that failed only on the peak
  current fail on other points too. The KEBA ServoOne junior and the Parker PSD1-S have no BiSS-C
  input at all. The earlier overview was wrong on this.
- **The Copley XEC-230-09 is not in stock anywhere in Europe that we found.** Mercateo (Germany)
  lists it as "nicht lagernd" (not in stock). Copley's other European distributors show no stock
  online.

### Drives that are in the running

NC means not confirmed in the maker's own document. NC is never a pass.

| Drive | Hard requirements | Price (excl. VAT) | Delivery seen 2026-11-30 |
| --- | --- | --- | --- |
| Kollmorgen AKD2G-SPE-6V03S-A1F3-0000-A | Passes (see the [log of 25 November](2026-11-25_kollmorgen-manuals-accessories-and-open-questions.md)). BiSS-C on X23 | CHF 1,040.74 (Oxni). € 1,219.86 (DynamicDrives, expired) | 4 to 9 weeks (Oxni). About 6 weeks (DynamicDrives, 30 October) |
| Kollmorgen AKD2G-SPE-6V06S-A1F3-0000-A | Passes. 6 A, larger than needed | CHF 1,238.89 (Oxni) | 4 to 9 weeks |
| Festo CMMT-AS-C4-3A-MP-S1 (8143164) | DRV-01 4 A rms, DRV-04, DRV-06 PTC, DRV-07, DRV-12 pass. DRV-05, DRV-09, DRV-10 NC. 32-bit BiSS position NC | € 980.93 (Klefinghaus) | 4 in stock, immediately |
| Copley XEC-230-09 | Passes (earlier logs) | About € 1,175 (Eltrex) | 18 weeks (Eltrex). Not in stock at Mercateo |

### Drives with a strong data sheet, but no stock and open points

| Drive | Good | Problem |
| --- | --- | --- |
| Sieb & Meyer SD4S (0SD4SB1D1C…) | 230 VAC, BiSS-C, linear motors, STO SIL 3 / PL e | No public manual. Loop rate, Bode plots, testing body and delivery not known |
| Jenaer Antriebstechnik ECOVARIO 414 | 325 V bus, "BiSS", linear motors, EtherCAT | Data sheet portal could not be opened. Software shows an oscilloscope only. STO certificate NC |
| Advanced Motion Controls DPEANIU-015S400 | BiSS-C, 10 kHz position loop, STO SIL 3 / PL e (TÜV) | Fails DRV-10: oscilloscope only. No European stock |
| Metronix BL 4104-C | BiSS-C up to 32 bits with CRC, 5 kHz position loop, STO SIL 3 / PL e | Fails DRV-10 in the 2020 manual. New units on request only. 20 used units at industrymall.de (€ 223.11), good for a test only |
| Inovance SV680 (linear version) | Bode plots, STO SIL 3 / PL e. Belgian shop price € 597.96 for the standard SV680NS2R8S-GINT | Linear order code, direct BiSS-C and loop rate NC. No stock shown |
| Delta ASD-A3-0421-E | Bode plots, linear motors | BiSS-C on the A3-E marked "temporarily affected" in the 2025 manual. Loop rate NC |
| Bosch Rexroth ctrlX DRIVE XCS2-W0010 | 125 µs position loop, STO | No BiSS-C. Reads EnDat 2.2, so it is only an option with another encoder |

### Rejected in the maker's own documents

- Jenaer ECOVARIO 214: supply up to 150 VDC (DRV-04).
- ESR Pollmeier: position loop 1 ms (DRV-09).
- Lenze i950: no BiSS, no linear motor (DRV-05, DRV-08).
- Stöber SC6 and SI6: no BiSS-C (DRV-08).
- Infranor XtrapulsEasy: no EtherCAT, no BiSS-C (DRV-07, DRV-08).
- AMK KE/KW: DC bus 540 to 650 V (DRV-04).
- KEBA ServoOne junior: input X7 reads SinCos, EnDat and SSI only (DRV-08).
- Parker PSD1-S: no BiSS-C feedback in the order code (DRV-08).
- Kollmorgen AKD-x00306: STO now rests on a Kollmorgen self-assessment (DRV-12), confirmed in
  the Kollmorgen product notice of 1 October 2026.
- Kollmorgen AKD2G with option `-A100-`: reads BiSS-C only through the SFA box (DRV-08). Use
  `-A1F3-` or `-A1DX-`.

## Decisions Made

No purchase decision.

## Open Questions

1. **DynamicDrives (Kollmorgen):** does "about 6 weeks" still hold for the
   AKD2G-SPE-6V03S-A1F3-0000-A, for 1 and for 2 pieces? Is a `-A1F3-` or `-A1DX-` unit on the
   shelf at Kollmorgen Europe or the factory in Brno? Would a 6V06S ship sooner? Please send a
   new quote with the X1 plug and the X23 plug, and with the questions of the
   [log of 25 November](2026-11-25_kollmorgen-manuals-accessories-and-open-questions.md).
2. **Oxni:** can a `-A1F3-` come in under 4 weeks? What are the shipping cost and the customs
   steps to Belgium?
3. **Festo:** for the CMMT-AS-C4-3A-MP-S1:
   - Can it run a linear motor with a 30 mm pole pitch, and find the commutation without Hall
     sensors?
   - What is the position loop cycle time in EtherCAT CSP mode?
   - Does the Festo Automation Suite measure the axis and show a Bode plot (gain and phase)?
   - Does it read a 32-bit BiSS-C position with 2 status bits and a 6-bit CRC? Is 24 bits the
     limit? (24 bits at 0.1 µm cover about 1.68 m.)
   - Please send the EU Declaration of Conformity.
4. **Maccon (Germany) or Servo Components & Systems (UK):** do they have the Copley XEC-230-09 in
   stock, as a check on the 18 weeks from Eltrex?
5. **Sieb & Meyer and Jenaer Antriebstechnik:** price, delivery time, position loop rate and
   Bode plots, if the first three answers are bad.

## Next Steps

- Send question 1 and 3 first. They decide between waiting about 6 weeks for Kollmorgen and
  buying the Festo drive from stock.
- Update the [servo drive selection page](../servo-drive-selection.md) after the answers. It
  still says the KEBA and Parker drives read BiSS-C.

<details>
<summary>Sources and method</summary>

- Three parallel searches on 30 November 2026: European makers, drives that failed before only
  on the peak current, and European stock for Kollmorgen and Copley.
- Checked by hand: the Klefinghaus page (stock and price of the Festo drive) and the Oxni AKD2G
  list (all single-axis AKD2G-SPE units at "approx. 4-9 weeks").
- Kollmorgen: AKD2G-S Installation Manual FS1 Rev G (March 2024), local copy in `modules/stoq`:
  part number scheme p. 28, feedback connectors p. 29, 105, 109 and 115. kollmorgen.com and the
  Kollmorgen webhelp blocked this machine.
- Festo: CMMT-AS manual 8075777 (2018-02) Tab. 58; operating instructions 8225853 (2025-06)
  Tab. 6 and 14; MP manual 8250689 (2026-02) p. 90 and 101; catalogue CMMT-AS 2026/03 p. 2, 5
  and 9. The Festo shop and the RS pages blocked this machine.
- Metronix BL 4000-C manual V1.1: BiSS-C §7.5.3.7 p. 146, loop rate p. 188 and 232, STO p. 193
  and 235.
- KEBA ServoOne junior manual §4.13.2 p. 36. Parker PSD catalogue 192_010001 (August 2024) p. 16.
  Delta ASDA-A3 manual (2025 copy) §11.2.3.2. Bosch Rexroth ctrlX DRIVE product information
  12.2023 p. 2. ESR Pollmeier data sheet 6770.250.12 p. 2. AMK KE/KW catalogue p. 9. Lenze i950
  product comparison 2025 p. 2. Sieb & Meyer SD4S/SD4B brochure (2026-10) p. 2 and 4.
- Mercateo and RS prices for Copley and Festo were seen only in search summaries. They are not
  confirmed.
- Mistake rules applied: pass or fail only from the maker's document
  ([loop rate mistake](../mistakes/2026-09-29_loop-rate-from-a-trade-article.md)); currents in rms
  ([price request mistake](../mistakes/2026-11-25_price-request-listed-a-current-we-do-not-need.md));
  the encoder is the RSF AK MC 15 B of the current design.

</details>
