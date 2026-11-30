# 2026-11-30 — Cabling for the MK21 and both encoders on the Copley XEC

**Role(s):** engineering, purchasing

## Goal

List all electronics, cables and plugs needed to connect the MAXWELL MK21 motor (with its standard
D-sub plug), the RSF AK MC 15 B encoder and the LAMOTION ABS encoder to the Copley XEC-230-09
drive. Niels Bosmans asked for this.

## Work Done

- **New page: [MK21 to Copley XEC Cabling](../xec-mk21-cabling.html).** It has a wiring figure,
  the pin tables for the motor cable, the feedback cable and the LAMOTION adapter, a shopping list
  and the open points. It follows the earlier [AKD2G page](../akd2g-mk21-cabling.html).
- **Copley sells two kits we need:** the connector kit `XEC-CK` (all mating plugs, J1 to J6) and the
  serial cable kit `SER-CK` (for the setup software CME). The drive comes without plugs.
- **We make two cables and one adapter.** A motor cable from a D-sub 9W4 socket to the J2 plug,
  with the PTC pair split off to J5. A feedback cable from a 15-pin D-sub socket (RSF plug) to the
  26-pin high-density J5 plug. A short adapter from the 9-pin LAMOTION plug to that 15-pin socket,
  so both encoders use the same cable.
- **The drive reads the MK21 PTC directly** on J5 pin 7 (IN11). No relay is needed.
- **Around the drive:** a 24 V DC supply (18 W at most), a Class CC mains fuse, an EMI filter and a
  surge protection device. Copley calls the filter and the surge device mandatory.

## Decisions Made

- The MK21 keeps its standard D-sub 9W4 plug, as Niels said. This closes the choice between the
  D-sub and a round plug from [14 October](2026-10-14_saho-robot-call-encoder-and-mk21-connector.md).

## Open Questions

- Which 9W4 socket and contacts are rated for the bus voltage (about 325 V DC, up to 390 V DC
  while braking)?
- Which cable diameter is right for the MK21: 9.3 mm (Saho Robot sheet), 6.8 ± 1 mm (MAXWELL data
  sheet) or 8.3 mm (our log of 20 October)?
- The current rating of the mains fuse. Copley gives only the type.
- The BiSS-C clock and number of bits on the XEC. Already in the questions to Copley.
- Can J6 read a second BiSS-C encoder, so both encoders can run at once?
- Cable lengths from the stage to the cabinet.

## Next Steps

1. Add `XEC-CK` and `SER-CK` to the Eltrex order.
2. Choose the 9W4 socket, the motor cable, the feedback cable, the filter, the surge device and the
   24 V supply.
3. With the LAMOTION head running, measure the supply at its plug: at least 4.5 V.

<details>
<summary>Technical notes</summary>

- Sources: Copley XEC datasheet 16-01435 Rev 04 (PDF pages 2, 17, 18, 22, 23, 24, 30), Xenus Plus
  Compact User Guide 16-01552 Rev 02 (page 72), RSF MC 15 catalogue (page 03), LAMOTION ABS read
  head data sheet V1.44 (page 06), Saho Robot MK21 wiring sheet
  (`docs/documentation/maxwell-mk21-motor-wiring-2025-12-16.xls`).
- J2 counts the phases W, V, U on pins 2, 3, 4. MK21 U, V, W are A1, A2, A3.
- Mistake rules checked: every pin and part number comes from the maker's own document
  ([fatigue estimate without a datasheet](../mistakes/2026-09-22_fatigue-estimate-without-a-datasheet.md),
  [loop rate from a trade article](../mistakes/2026-09-29_loop-rate-from-a-trade-article.md)).
  The RSF head is the encoder in the current design
  ([old part compared](../mistakes/2026-11-24_compared-an-old-guide-block-instead-of-the-design-part.md)).
- No CAD, SysML model or bill of materials was changed. No part was added to the stage.

</details>
