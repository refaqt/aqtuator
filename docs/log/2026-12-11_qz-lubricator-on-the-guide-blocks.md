# 2026-12-11 — A QZ lubricator on the centre end of each guide block

**Role(s):** mechanical engineering, purchasing

## What changed

- **Each guide block gets a THK QZ lubricator** on the end that faces the middle of the carriage.
  A QZ is a case of oil-soaked fibre that feeds oil to the rail. It makes each block **9.5 mm
  longer**: THK catalogue 515-3E gives 40.3 mm with UU seals (A1-114) and 59.3 mm with a QZ on
  both ends (A1-592).
- **The QZ is a separate part in the CAD.** Its model is new in STOQ (`thk/qz-lubricator`,
  `SSR15X-QZ`). The THK block model stays as THK made it: it is CC BY-ND 4.0 ("no derivatives"),
  so we may not share a stretched copy. The block with its QZ has the same outside length as a
  stretched block.
- **The grease port goes through the QZ.** THK said this by phone on 2026-12-11. The lube elbow
  now sits on the outer face of the QZ. Its pin is 14 mm long instead of 4.5 mm: 9.5 mm through
  the QZ and 4.5 mm into the nipple hole. The elbow and the fitting moved 9.5 mm toward the
  middle of the carriage.
- New BOM row MEC-022 "QZ Lubricator" (four). The system model has a new part `QzLubricator` and a
  new port `LubePortInterface_v2` for the port through the QZ.

![One guide block with its rail, the QZ (green), the lube elbow (brass colour) and the fitting.](images/2026-12-11-4.png)

![Both blocks of one rail, seen from the side. The QZ faces point to each other.](images/2026-12-11-5.png)

![The same side view with carriage-bottom see-through.](images/2026-12-11-6.png)

![One block from above, with carriage-bottom see-through.](images/2026-12-11-7.png)

## Why it matters

The QZ takes 9.5 mm of the room between the blocks. Carriage-bottom must make room for the QZ,
the elbow and the fitting before the stage can be built.

## What you need to do

- Change carriage-bottom. Between each QZ and the middle part of carriage-bottom, which comes down
  to z = 24 mm, only **7.3 mm** is free. The elbow is 11 mm long, and the fitting points up into
  the plate.
- Order the blocks with one QZ. Ask THK for the order code, and ask them to confirm in writing
  that the grease port may go through the QZ, with the hole size.

## How it was checked

- In the solved assembly, each QZ sits on the end face of its block, on the centre side, on all
  four blocks. Each elbow and fitting moved 9.5 mm toward the centre. Each fitting axis still
  points straight up (+Z).
- The gap between the two QZ faces on one rail is 78.7 mm.
- Overlaps: the QZ does not touch carriage-bottom (its top is 0.4 mm under the block top). Each QZ
  overlaps its block by 86.5 mm³, and each elbow by 90 mm³: both are the THK grease nipple, which
  is still drawn in the THK block model. With a QZ, THK fits no nipple. Each elbow overlaps
  carriage-bottom by 241 to 263 mm³, and each fitting by 407 to 504 mm³.
- The QZ outline (32.8 × 18.6 mm) and the 4 mm hole in it are our estimates. The catalogue has no
  drawing of the QZ.
- `bash doqs.sh check`: all gates pass.
