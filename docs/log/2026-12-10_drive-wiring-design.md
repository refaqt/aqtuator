# 2026-12-10 — Drive wiring for the Inovance SV680N, the MK21 and both read heads

**Role(s):** engineering, hardware

## Goal

Niels Bosmans asked for the electrical design and the cabling for the ordered Inovance drive, the
MK21 linear motor and the RSF and LAMOTION read heads, with a switch between the two heads. He also
asked where to store it, which open-source software to use and which standards apply.

## Work Done

- **New sub-module `modules/compact-stage/modules/drive-wiring/`.** Its README shows an overview
  diagram, the drawing and pin table of each cable, the bench cabinet, the drive settings for each
  read head, the install steps for Windows, the standards and the open points. GitHub shows it all
  in the browser.
- **Four WireViz files:** the motor cable (-W1 power, -W2 PTC pair), the feedback cable (-W3,
  LAPP 0035802), the LAMOTION adapter (-W4) and the bench cabinet (fuse 12 A, Schaffner
  FN2090-8-06 filter, Schneider LC1D09 contactor with start and stop, emergency stop on STO).
- **Bill of materials:** 24 rows, from the drive to the wires. Lengths are not fixed yet.
- **Interfaces:** the stage now has two electrical interfaces, `MotorConnectorInterface_v1` and
  `EncoderConnectorInterface_v1`, in its SysML model and its `okh.toml`.
- **Checks:** `render.py --check` and 7 tests pass. The tests compare every pin with tables typed in
  again from the RSF catalogue, the LAMOTION data sheet, the Inovance User Guide and the Saho sheet.
  `doqs check` passes, with warnings for electrical words missing from the doqs word list.

## Findings

- **The LAMOTION head on order is AL26B100-05MUL** (Saho, PO-2026-0002): 26 bit, BiSS-C, 100 nm,
  0.5 m cable, 9-pin D-sub (data sheet V1.44, page 12). The parts library and the HTML page use
  AL32B050-30MUL. The pins and the supply are the same. Set the data length H00.43 = 26 for it.
  Its 26 bits meet the drive requirement of at least 26 bits.
- **Both heads have a 0.1 µm step,** so the resolution setting does not change when you switch.
- **The LAMOTION clock must be 250 kHz or more** (data sheet page 07). The drive allows 120 to
  2 500 kHz, so set at least 250 kHz.
- **Inovance asks for a contactor** on the main circuit (User Guide p. 94) and names the LC1D09
  for the S5R5 (p. 1525). The old page did not have one.

## Open Questions

- The 9W4 socket and contacts for about 325 V DC; the MK21 cable diameter; the cable lengths.
- The core colours of LAPP 0035802 (DIN 47100 assumed).
- Is the LAMOTION CRC sent inverted? How fast does the drive read the encoder? The head gives a
  new position every 40 µs at most.
- The fuse type and its I²t.

## Next Steps

1. Choose the 9W4 socket and the cables, and set the lengths from the bench layout.
2. Add the LAMOTION AL26B100-05MUL as a row in the parts library (refaqt/stoq).
3. Have a qualified electrician check the cabinet before the first power-up.
4. At the first power-up, measure the LAMOTION supply at its plug: at least 4.5 V.

<details>
<summary>Sources</summary>

- Inovance SV680N-INT User Guide EN B00 (PS00021314): p. 92, 94, 96, 126, 128, 130, 132 to 134,
  1395, 1523, 1525, 1531, 1555. Read with `pdftotext`.
- RSF MC 15 catalogue, page 03. LAMOTION ABS data sheet V1.44, pages 03, 06, 07, 12.
- Saho Robot MK21 wiring sheet, 2025-12-16.
- maqers orders PO-2026-0001, PO-2026-0002 and PO-2026-0004.
- Decision: [drive wiring as code](../decisions/2026-12-10_drive-wiring-as-code.md).
- Mistake rules applied: every pin from the maker's own document; the ordered LAMOTION part checked
  instead of the library row.

</details>
