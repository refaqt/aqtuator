# 2026-12-14 — Drive electronics: a cabinet for up to three drives

**Role(s):** engineering, hardware

## What changed

The module `drive-wiring` of the compact stage is now `drive-electronics`. It has a concept for
one steel DIN-rail cabinet with room for three Inovance SV680N drives. The cables come in through a
split cable entry frame, mains through an IEC inlet with switch and fuse, and an emergency stop
works through a safety relay on STO of every drive. One USB-C port in the wall and a powered USB
hub inside reach all drives for setup, with the door shut. The wiring list, the tests, the bill of
materials and the system model follow this concept.

## Why it matters

The test bench will get up to three stages. Without a cabinet design, the drive had no safe home,
and the old stop put the button straight on STO without any check. The parts can now be chosen one
by one against a clear "must have" list.

## What you need to do

Find the parts in the table "Parts to find" of the module README (first at conrad.be). Send the
data sheet and the STEP file of each part you choose. Start with the enclosure, the safety relay
and the IEC inlet: they set the size and the safety structure.

## How it was checked

- The 11 tests of the module pass: the pin tables of the cables, and for each of the three drive
  places: main circuit through the contactor, control power before it, own fuse and filter, STO
  fed only from the safety relay, both stop channels into the relay, coils on a safety contact,
  reset loop through every mirror contact, drives and filters earthed.
- `render.py --check` passes; the cabinet drawing was opened and looked at.
- `doqs check` passes, with the known warnings for electrical words.
- Not checked: no part is chosen, nothing is built or measured. The input current with three
  drives, the earth leakage, the heat and the performance level of the stop are open.

<details>
<summary>Technical notes</summary>

- Sizes from the Inovance manuals in refaqt/stoq: Hardware Guide B00 p. 43 to 46 (outline
  55 × 170 × 173 mm plus 75 mm for plugs, clearances), User Guide B00 p. 1395 (7.9 A rms input,
  38.2 W + 16 W heat, 9.325 A surge), p. 1527 (RCD), p. 1533 (one shared filter only on three
  phases), p. 126 to 127 (CN6, STO wires).
- New wiring file `manufacturing/cabinet/cabinet.yml` replaces `bench-cabinet.yml`. It has the
  same seven wires for each of the three drive places (W11 to W17 for drive 1, W21 to W27 and
  W31 to W37 for the others). The terminal names of the safety relay are the usual ones and must be replaced by
  those of the chosen relay.
- SysML: `Cabinet`, `DriveSupplyBranch`, `SafetyStop`; new `MainsInterface_v2` (IEC C20 inlet) and
  `StoInterface_v1`. `okh.toml` lists `MainsInterface` 2.0.
- Decision: [one DIN-rail cabinet for up to three drives](../decisions/2026-12-14_drive-electronics-cabinet.md).
- Mistake rules applied: every number from the maker's manual with its page; values not in a
  data sheet are called estimates.

</details>
