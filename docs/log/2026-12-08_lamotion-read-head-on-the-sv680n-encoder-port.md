# 2026-12-08 — LAMOTION read head on the Inovance SV680N encoder port: LAMOTION says it works

**Role(s):** engineering, purchasing

## Goal

The Inovance SV680N drive gives 5 V at less than 200 mA on its encoder port CN7. The LAMOTION ABS
read head can draw up to 350 mA. Niels Bosmans asked Act in Time and LAMOTION whether the head can
still run from CN7, with our extension cable.

## Short answer

- **LAMOTION says it works.** On 2026-12-08 LAMOTION's engineers checked our drive, cable and
  wiring. They wrote that "all products purchased by your company are in proper working order".
  Asked "So you mean that it should work using these?", LAMOTION answered "yeah".
- **We feed the LAMOTION head from CN7.** A separate 5 V supply is only the fallback.
- **The numbers do not show why it works.** CN7 is rated below 200 mA (User Guide p. 128). Act in
  Time says this is a hard limit, set by the drive's internal supply. LAMOTION gives a peak below
  350 mA at power-up, and wrote earlier that 200 mA may not be enough. A likely reason is that the
  peak is short and the drive supply gets through it. **This is not confirmed.**
- **So we measure at the first power-up:** the voltage at the head (at least 4.5 V) and the
  current. If the drive gives an encoder or supply fault, we add a separate 5 V supply.
- **The drive is ordered:** 1 × SV680NS5R5I-GINT, our order PO-2026-0004, sent to Act in Time on
  2026-12-08.
- The RSF head (about 100 mA) is not affected.

## Work Done

### What LAMOTION said first

LAMOTION asked its engineering team. The answer, in short:

- Supply: **5 V ± 10 %**. So the head needs at least 4.5 V.
- A drive with a 200 mA encoder output "may not necessarily" be enough. It depends on the drive.
- At power-up the head draws more. The **peak is below 350 mA**.
- The extension cable causes a voltage drop. Check it from the length, the conductor material and
  the cross-section.
- LAMOTION advises a drive with an encoder output of **about 500 mA**, for margin.
- The head works with most drives on the market, but each drive must be checked.

### What Act in Time said

Act in Time, the Inovance distributor, answered on 2026-12-07: "De 200mA is een harde limiet.
Deze limitatie komt door de interne voeding in de drive." In English: the 200 mA is a hard limit,
because of the internal supply in the drive.

### What we sent to LAMOTION

- Drive: Inovance SV680NS5R5I-GINT, EtherCAT. The head connects to CN7 in BiSS-C mode. CN7: 5 V,
  less than 200 mA (User Guide EN B00, p. 128).
- Read head: ordered with a 0.5 m cable and a 9-pin D-sub connector, so we can unplug the stage at
  the stage.
- Extension cable, from that D-sub to the drive, 3 to 5 m: LAPP UNITRONIC LiYCY (TP)
  4 × 2 × 0.25 mm² (LAPP article 0035802). Stranded copper, twisted pairs, braided screen.

  | Pair | Use | D-sub pins |
  | --- | --- | --- |
  | 1 | Clock (MA) | — |
  | 2 | Data (SLO) | — |
  | 3 | 5 V, both wires | 4 and 5 |
  | 4 | 0 V, both wires | 8 and 9 |

- Four questions:
  1. Can CN7 power the head reliably with this cable, also at start-up? **Answered: yes.**
  2. Size and resistance of the 5 V and 0 V wires in the 0.5 m head cable? **Open.**
  3. Running current after start-up, and how long the start-up peak lasts? **Open.**
  4. If CN7 is not enough, may we use a separate 5 V supply (at least 500 mA) with a common 0 V
     to the drive? **Not needed now**, because of the answer to question 1.

### Voltage drop in the extension cable (estimate)

This is an estimate. The resistance of a 0.25 mm² copper wire, about 80 Ω/km, is from memory and
**not confirmed** in the LAPP data sheet.

| Case | Each side (2 wires in parallel, 5 m) | Loop (5 V and 0 V) | Drop |
| --- | --- | --- | --- |
| 200 mA (CN7 limit) | about 0.2 Ω | about 0.4 Ω | about 0.08 V |
| 350 mA (start-up peak) | about 0.2 Ω | about 0.4 Ω | about 0.14 V |

The 0.5 m head cable adds a drop that we do not know yet (question 2). CN7 gives 5 V; the drive's
tolerance on that 5 V is not in our notes. With a 5.0 V output, the head gets about 4.86 V at the
peak, before the head cable. The limit is 4.5 V.

## Decisions Made

- The LAMOTION head is fed from CN7, based on LAMOTION's confirmation.
- A separate 5 V supply (at least 500 mA, common 0 V) is the fallback, not the plan.
- No interface was added to the SysML model: the encoder supply is not changed, and the
  LAMOTION head is the second option next to the RSF head.

## Open Questions

- LAMOTION question 2: size and resistance of the 5 V and 0 V wires in the 0.5 m head cable.
- LAMOTION question 3: running current, and how long the start-up peak lasts.
- The resistance of LAPP 0035802 per km: check in the LAPP data sheet.

## Next Steps

1. At the first power-up on the bench, measure the voltage at the head D-sub (pins 4–5 to 8–9)
   and the current in the 5 V wire. Pass: at least 4.5 V, also during start-up, and no encoder
   fault on the drive.
2. If it fails: add a separate 5 V supply of at least 500 mA, with its 0 V joined to the drive's
   0 V, and leave the CN7 5 V pin open.
3. The cabling page [MK21 to Inovance SV680N Cabling](../sv680n-mk21-cabling.html) is updated.

<details>
<summary>Sources</summary>

- LAMOTION: two written answers from its engineering team, then a chat on 2026-12-08 (09:14 sent
  to the engineers, 09:26 the confirmation, 09:28 "yeah"). Quoted above.
- Act in Time: Gmail thread "Act In Time Offerte (Ref S11404)", answer of 2026-12-07, and our
  order PO-2026-0004 of 2026-12-08.
- Inovance SV680N-INT Series Servo Drive User Guide EN B00, p. 128 (CN7: 5 V, < 200 mA).
- stoq: `modules/lamotion/modules/abs-readhead/bom/parts.csv`, row `AL32B050-30MUL` (supply
  5 V ± 10 %, below 350 mA, data sheet V1.44).
- Earlier: [Inovance SV680N quote check](2026-12-03_inovance-sv680n-quote-check.md), which
  found this gap.
- Mistake rules applied: pass or fail only from the maker's own words
  ([loop rate mistake](../mistakes/2026-09-29_loop-rate-from-a-trade-article.md)); the cable
  resistance is marked not confirmed. Searched the repository for "200 mA" and "350 mA" after the
  change ([old encoder mistake](../mistakes/2026-11-04_drive-check-used-the-old-encoder.md)).

</details>
