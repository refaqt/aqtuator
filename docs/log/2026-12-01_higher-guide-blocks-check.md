# 2026-12-01 — Can the compact stage take guides that are 4 mm higher?

**Role(s):** engineering, cad, purchasing

## Goal

Niels Bosmans asked whether the compact stage can use guide rails and blocks that are 4 mm higher:
28 mm from the rail foot to the block top, instead of 24 mm. Which THK parts would fit? The blocks
cannot get much longer. Under the seal strip, the screw heads could touch the strip. Are there other
problems?

The part to compare with is the block that the design uses now. That is the HIWIN QEH15SA with
2 holes. Its THK equivalent in the price request is the SSR15XV (see the
[log of 2026-11-24](2026-11-24_thk-quote-request-for-ssr15-guides.md)).

## Short answer

- **The extra 4 mm of height alone is possible.** The motor, the encoder, the seal strip and the
  base keep their heights. The screw heads at the present hole row stay 2.9 mm under the top of
  carriage-bottom.
- **THK makes no 2-hole block with this height in size 15.** Four THK blocks are 28 mm high and
  34 mm wide: SHS15R, HSR15R, HDR15R and HDR15LR. All have 4 holes, 26 × 26 mm. They are 16 to
  35 mm longer than the SSR15XV, and each needs its own rail.
- **Only the SHS15R has caged balls.** HSR and HDR are full-ball types.
- **A 4-hole block needs a new carriage-bottom.** The blocks must move inwards. The lower seal strip
  rollers or their axle screws must move. Low screw heads are needed where the strip rises over the
  carriage. Some rails also need a relief groove in the carriage, or lower tabs in the base.
- **HSR15R fits the space best. SHS15R is the strongest, and the only one with caged balls, but it
  is the hardest to fit.**

## THK blocks checked

All values are from THK's own catalogue pages (sources at the end). Lengths are with the standard
seals (UU or SS).

| | SSR15XV (now) | **SHS15R** | **HSR15R** | **HDR15R** | SR15V |
| --- | --- | --- | --- | --- | --- |
| Height H | 24 | 28 | 28 | 28 | 24 |
| Width W | 34 | 34 | 34 | 34 | 34 |
| Caged balls | yes | **yes** | no | no | no |
| Block length | 40.3 | 64.4 | 56.6 | 61.4 | 40.4 |
| Length with QZ lubricator | 59.3 | 84.4 | 76.6 | 81.4 | not offered |
| Top holes | 2 × M4 × 7 | 4 × M4 × 5, 26 × 26 | 4 × M4 × 5, 26 × 26 | 4 × M4 × 5, 26 × 26 | 2 × M4 × 7 |
| Gap under the block | 4.5 | 3.0 | 4.7 | 3.8 | 5.8 |
| Rail height | 12.5 | 13 | 15 | 15.6 | 12.5 |
| Static load rating C0 (kN) | 9.7 down, 4.85 up | 24.2 | 15.7 | 15.7 | 11.7 down, 5.85 up |
| Load in four directions | radial type | equal | equal | equal | radial type |
| Highest preload in size 15 | C1 | C1 | C1 | C1 | C1 |

- HDR15LR is the long HDR15R (74.9 mm). It does not fit the space.
- Three of the types Niels named do not fit:
  - **HDR-UV:** there is no size 15. HDR20UV is 42 mm wide with M5 holes.
  - **HSR-XSRM:** a short stainless miniature HSR. It exists in sizes 8 to 12 only and is at most
    20 mm high.
  - **SR-V:** 24 mm high, so it gives no extra height.
- All four 28 mm blocks are too long with the QZ lubricator. Only the standard seals are possible.
- THK gives no stiffness for any of these blocks.

## Problems found in the CAD

These were measured in the CAD of carriage-bottom and the assembly. The rail stays on the base floor
and carriage-bottom stays at the same height. The block seat in carriage-bottom moves up by 4 mm.

1. **Screw heads under the strip.** At the present hole row, a standard ISO 4762 head still ends
   2.9 mm under the top face. A 4-hole block puts its outer row of holes on the slope where the
   strip rises over the carriage. There the strip is only 0.1 to 0.6 mm above the carriage. Those
   holes need low heads (DIN 7984) and must be at least about 15 mm from the carriage end.
2. **Crash room at the end wall.** Today a block end stays 1.55 mm from the end wall when the
   dampers are fully pressed. The longer blocks must move towards the middle of the carriage: HSR15R
   about 6.5 mm, HDR15R about 9 mm, SHS15R about 10.5 mm. The distance between the blocks along the
   travel falls from 138 mm to about 114 to 124 mm.
3. **The lower seal strip rollers sit right above the blocks.** The floor of the roller pocket gets
   thinner: from 6.5 mm to 2.5 mm above the block. The tapped holes for the roller axle screws would
   break into the block seat. The inner row of block holes also lands at this pocket, unless the
   block centre moves at least about 12 mm inwards. So the rollers or their screws must move.
4. **The rail under carriage-bottom, between the blocks.** Today the carriage is 1.5 mm above the
   rail. With the SHS15 rail the gap is 1.0 mm, which is fine. The HSR15 rail overlaps by 1 mm and
   the HDR15 rail by 1.6 mm. Those rails need a groove about 3 mm deep in carriage-bottom over each
   rail.
5. **The encoder read head over the second rail.** The gap is 4 mm today. It becomes 3.5 mm with
   SHS15, 1.5 mm with HSR15 and 0.9 mm with HDR15.
6. **The tabs for the reference rail in the base.** The block passes over the tabs. The gap is
   1.7 mm with HSR15R, 0.8 mm with HDR15R and 0 mm with SHS15R. For SHS15R the tabs must be lower.
7. **The grease nipple.** It cannot point outwards, because there is no crash room. Pointing
   inwards, it comes within about 3 mm of the read head cable on the encoder side. On that side,
   use a plug instead of a nipple.
8. **The block pockets in carriage-bottom.** They must get longer towards the middle of the
   carriage. On the encoder side, only about 6 mm of wall is left before the read head pocket.
9. **Strength.** Over the blocks, carriage-bottom gets thinner: from 12.9 mm to 8.9 mm. The blocks
   also get closer together. The bending study and the crash study must run again.
10. **Screw thread in the block.** The THK blocks have only 5 mm of M4 thread. With 2 mm of carriage
    under the screw head, an M4 × 6 screw has about 4 mm of thread in the block.

## Decisions Made

None yet. This entry only records the check.

## Open Questions

- Is caged-ball guidance a must? If yes, only the SHS15R remains, and it is the hardest to fit.
- Can the lower seal strip rollers move? That changes the strip profile, so the strip fit study
  must run again.
- What is the stiffness of the blocks with preload C1? Ask THK.
- Which screw goes into the rail holes of the SHS15, HSR15 and HDR15 rails? The 4.5 × 7.5 × 5.3 mm
  hole points to M4, but THK's table does not say so. Not confirmed.

## Next Steps

1. Niels Bosmans chooses: stay at 24 mm, or redesign carriage-bottom for a 4-hole block.
2. If he chooses the redesign, update the parts in the same change. That means a new
   `BlockMountInterface_v2` with 4 holes in the system model, new guide parts, the rail tabs, the
   roller positions and the THK price request.

<details>
<summary>Sources and how it was measured</summary>

THK pages:

- SSR-XV: <https://tech.thk.com/en/products/pdfs/en_a01_112.pdf>
- SHS-R, pages A1-102/103: <https://tech.thk.com/en/products/pdfs/en_a01_102.pdf>.
  Caged balls on A1-94: <https://tech.thk.com/en/products/pdf/en_a01_094.pdf>
- HSR-R, pages A1-196/197: <https://tech.thk.com/en/products/pdfs/en_a01_196.pdf>.
  Retainer plate on A1-182: <https://tech.thk.com/en/products/pdf/en_a01_182.pdf>
- HSR-X, pages A1-194/195: <https://tech.thk.com/en/products/pdfs/en_a01_194.pdf>
- SR-V, pages A1-214 and A1-216/217: <https://tech.thk.com/en/products/pdf/en_a01_216.pdf>
- HDR catalogue 424-8E, pages 6, 8, 11, 12, 19 to 24:
  <https://tech.thk.com/upload/catalog_claim/pdf/424e_hdr.pdf>
- Caged-ball and full-ball types, A1-8: <https://tech.thk.com/en/products/pdf/en_a01_008.pdf>
- Load in each direction, A1-61: <https://tech.thk.com/en/products/pdf/en_a01_060.pdf>
- Preload, A1-73/74: <https://tech.thk.com/en/products/pdf/en_a01_071.pdf>
- Seal lengths, A1-521/523: <https://tech.thk.com/en/products/pdf/en_a01_521.pdf>
- QZ lengths, A1-543/544: <https://tech.thk.com/en/products/pdf/en_a01_540.pdf>
- Grease nipples, A24-35/36: <https://tech.thk.com/en/products/pdf/en_a24_035.pdf>

How it was measured:

- `freecadcmd` was run on `carriage-bottom.FCStd`, read only. Vertical lines were cut through the
  solid, and the new rail and block outlines were intersected with it as boxes.
- The positions came from the bounding boxes of the assembly (`compact-stage.fingerprint.json`).
- The strip height came from `modules/compact-stage/simulation/results/strip-seal-fit/profile.csv`,
  with the carriage in the middle of its travel.
- Carriage-bottom frame: part z = base z − 24 mm. Today the block seat is at part z 10 mm, and the
  top over the present hole row is at part z 22.91 mm. The counterbore floor is at part z 12 mm.
- The block overlap was measured with the block centred on its holes. The SHS, HSR and HDR blocks
  are symmetric about their 4 holes.

</details>
