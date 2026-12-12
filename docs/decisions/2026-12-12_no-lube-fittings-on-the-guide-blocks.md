# No lube fittings on the guide blocks of the compact stage, for now

- **Date:** 2026-12-12
- **Status:** Accepted

## Context

Each THK SSR15XV guide block of the compact stage has a THK QZ lubricator on one end. THK fits no
grease nipple on a block with a QZ (catalogue 515-3E, page A1-589). So the design had our own lube
elbow: its pin went through the QZ into the nipple hole of the block, and an Indunorm push-in
fitting for a 4 mm tube sat on top. A version with the angled fitting Schmieranschluss-M5-W was
tried in [refaqt/aqtuator#252](https://github.com/refaqt/aqtuator/pull/252).

Niels Bosmans found it strange to grease the block through the QZ. This raised the question of
how the QZ itself gets its oil. If the QZ only gives one long first lubrication, it is of no use,
because we want to grease the blocks anyway. It is only useful if it makes the time between
greasings, and so between maintenance, longer.

What THK's catalogue 515-3E says:

- The QZ holds oil in a fibre net and feeds it to the rail raceway by capillary action (page
  A1-589). It supplies oil to the raceway only. Use it together with normal greasing (page A1-637).
- In a THK test without relubrication, the QZ made the running distance longer: at heavy load
  465 km with grease only, 962 km with grease and QZ. The test used a #35 block, not our size
  (page A1-590).
- The catalogue says nothing about refilling a QZ. This is not confirmed.

There is also a worry about the stiffness of the guides, and a wish to look at a higher block
without a ball cage.

## Decision

- Leave the four lube elbows and the four lube fittings out of the compact stage assembly.
- Keep the QZ lubricators on the blocks.
- Keep the models: the Indunorm fittings stay in STOQ (`indunorm/push-in-lube-fitting` and
  `indunorm/angled-push-in-lube-fitting`). The lube elbow is our own part, so its model stays in
  `modules/compact-stage/cad/parts/lube-elbow/`, unused.
- Decide the lubrication again when the type of THK guide is revised:
  [backlog item](../backlog/2026-12-12_revise-the-thk-guide-type.md).

## Consequences

- The blocks cannot be greased while they are mounted in the stage. They run on the grease from
  THK and the oil of the QZ until the lubrication is designed again.
- THK advised, in the call on 2026-11-27, to keep a way to grease each block, with one tube per
  block. This decision goes against that advice for now.
- The grease port through the QZ stays open. Whether it needs a plug against dirt is not checked.
- The BOM row MEC-021 (lubrication fitting) is removed.
