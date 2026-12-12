# Revise the type of THK guide on the compact stage

- **Date:** 2026-12-12
- **Raised by:** Niels Bosmans
- **Status:** Open

## What

Check whether the THK SSR15XV1UU block with a QZ lubricator is still the right guide for the
compact stage. Three questions decide it: lubrication, stiffness, and the ball cage.

## Questions

1. **Lubrication.** How does the QZ lubricator get its oil? Can it be refilled, or does it work for
   one fill only? A QZ is only useful to us if it makes the time between greasings, and so between
   maintenance, longer. And how do we grease the blocks when they are mounted in the stage?
2. **Stiffness.** Is the stiffness of the SSR15XV enough for the stage? How does it compare with
   other THK guide types?
3. **Ball cage.** Maybe move to a higher block without a recirculating ball cage (at THK, the only
   option for a short block). What do we gain in stiffness, and what do we lose in lubrication and
   wear?

## What we know already

- THK catalogue 515-3E (in STOQ, `modules/thk/docs/datasheets/`):
  - The QZ feeds oil from a fibre net to the rail raceway by capillary action (page A1-589). It
    supplies oil to the raceway only, so the block still needs normal greasing (page A1-637).
  - THK test without relubrication, #35 full-ball block (not our size): at heavy load 465 km with
    grease only, 962 km with grease and QZ. At medium load 3500 km and at light load 30000 km
    with grease and QZ (page A1-590).
  - The catalogue says nothing about refilling a QZ. Not confirmed.
  - THK fits no grease nipple on a block with a QZ (page A1-589).
- Call with THK on 2026-11-27 (notes in Notion, "Meeting LM Systems (THK)"):
  - SSR15XV with C1 preload: about 175 N/µm radial and 60 N/µm lateral. The rigidity diagram is in
    stoq-private, `modules/thk/docs/datasheets/2026-11-27_ssr15v-rigidity-diagram.png`.
  - At 150 N pull per block, the balls lift off and the stiffness drops.
  - THK's ball chain has side wings, so the balls have no metal contact on the return path. THK
    says this means less wear and less grease.
  - THK advised to keep a way to grease each block, with one tube per block.
- Why the lube fittings were left out:
  [decision 2026-12-12](../decisions/2026-12-12_no-lube-fittings-on-the-guide-blocks.md).

## Next steps

- Ask THK: can a QZ be refilled, and what running distance does it give at our load and stroke?
- Ask THK for the stiffness of the candidate blocks, from their own data.
- Choose the guide type. Then design the lubrication again.
