# 2026-12-10 — Roller bearings for the thicker seal strip: a needle sleeve on a 3 mm pin

**Role(s):** engineering, purchasing

## Goal

The study of 2026-12-09 ([thicker seal strip](2026-12-09_thicker-seal-strip-study.md)) found one
blocker for a 0.25 mm strip: the roller bearings. Each roller has two NSK F692ZZ bearings
(static rating C0r 98 N). With 0.25 mm, each bearing of rollers 1 and 4 carries 123 to 161 N.
Niels Bosmans asked for bearings from Conrad or MISUMI that carry this load.

## Outcome

- **No ball bearing that fits the 10 mm roller is strong enough.** The sleeve leaves room for a
  bearing of at most about 8 mm outside. The NSK F693ZZ (3 × 8 × 4 mm, flanged) has C0r 179 N. That
  is only 1.1 times the highest load.
- **A needle sleeve is the answer.** A needle sleeve (drawn cup needle roller bearing) is a thin
  steel cup with small rollers inside. It has no inner ring: the rollers run directly on the pin.
  So it is much stronger in the same space.
- **Proposal: INA HK0306-TV-A**, 3 × 6.5 × 6 mm, C0r 840 N, Cr 1230 N. That is 5.2 times the highest
  load. Two in each roller, pressed into the sleeve. The pin grows from 2 to 3 mm.
- **Where to buy:**

  | Part | Shop | Order number | Price | Stock |
  | --- | --- | --- | --- | --- |
  | INA HK0306-TV-A | Conrad (seller W+A Wälzlager- und Antriebstechnik) | 1849019 | 1.67 € | 2149 in stock, delivery 15 Dec |
  | INA HK0306-TV-A | MISUMI | HK0306-TV-A | 3.92 € | ships in 4 working days |

  Prices are per piece without VAT, read on 2026-12-10. The stage needs 16.
- **The 2 mm pin can stay only with the HK0205-TV** (2 × 4.6 × 5 mm, C0r 265 N, 1.65 times the
  highest load). Neither shop sells it: MISUMI starts at a 3 mm bore, and Conrad has no hit.

All candidates, with the ratio C0r / highest load (161 N):

| Bearing | Bore × outside × width | C0r | Ratio | Fits the roller? | Conrad | MISUMI |
| --- | --- | --- | --- | --- | --- | --- |
| NSK F692ZZ (today) | 2 × 6 × 3 mm | 98 N | 0.61 | yes | – | – |
| NSK F693ZZ, ball | 3 × 8 × 4 mm | 179 N | 1.11 | sleeve wall 1 mm | not searched | 2.20 €, same day |
| INA HK0205-TV, needle | 2 × 4.6 × 5 mm | 265 N | 1.65 | yes, keeps the 2 mm pin | no | no |
| **INA HK0306-TV-A, needle** | **3 × 6.5 × 6 mm** | **840 N** | **5.2** | **yes, wall 1.75 mm** | **1.67 €** | **3.92 €** |
| INA HK0408-B, needle | 4 × 8 × 8 mm | 1310 N | 8.1 | sleeve wall 1 mm, too thin | 1.72 € (1849020) | 3.10 €, same day |

## What the change means for the roller

- **Pin:** ISO 8734 dowel pin 3 mm instead of 2 mm. The axle slots get 1 mm wider. The interface
  `RollerMountInterface_v1` (axle 2 mm) needs a new version.
- **Sleeve:** the hole becomes 6.5 mm instead of 6 mm. The needle sleeve is pressed in. It has no
  flange, so the press depth sets where it sits, not a flange. The sleeve can then be 20 mm long,
  or a little shorter for the washers.
- **The pin is the raceway.** The rollers run on the pin, so the pin must be hard and smooth enough.
  The hardness of an ISO 8734 pin and the hardness Schaeffler asks for the raceway must be compared.
  A softer pin lowers the rating. With a ratio of 5.2, there is a lot of room for this.
- **Axial guidance:** a needle sleeve takes no axial load. The washers now rub on the turning cup
  end. The strip pushes the roller only sideways, so this load is small. Check it.
- **Friction:** a needle bearing has more friction than a ball bearing. The drag stays very small
  next to the 8.5 to 9.1 N in the channel, but this is not calculated.
- **Strip model:** the roller stays 10 mm across and 20 mm long, so the strip results do not change.

## Not checked

- The ratings come from the INA table on the MISUMI page (catalogue extract for HK, DIN 618 / ISO
  3245) and match the RS and ABF shop pages. The Schaeffler medias page itself did not open (its
  search found nothing). Open the Schaeffler data sheet before the order.
- Which static safety factor Schaeffler asks for this use. The ratios above are C0r / load only.
- Shaft and housing tolerances and the raceway hardness from the Schaeffler catalogue.
- A 1.75 mm sleeve wall is enough to make the cup round: check with Schaeffler.
- The roller forces themselves: they come from a model with an estimated magnet bed.
- The bend of a 3 mm pin is smaller than that of the 2 mm pin; not calculated.

## Next steps

1. Niels Bosmans approves the needle sleeve and the 3 mm pin.
2. Open the Schaeffler data sheet for HK0306-TV-A: rating, safety factor, pin hardness and fits.
3. Then change the parameters, the sleeve, the axle slots, the BOM, the stoq part and a new version
   of the roller interfaces in one change.

<details>
<summary>Technical notes</summary>

- Loads: 95 N per bearing today, 123 to 161 N with 0.25 mm (case `strip-seal-fit`, README section
  "What else blocks this").
- INA table on MISUMI, product 221000768231 ("Nadelhülsen und Nadellager HK"): HK0205-TV Fw 2, D 4.6,
  C 5, Cr 465 N, C0r 265 N; HK0306-TV Fw 3, D 6.5, C 6, Cr 1230 N, C0r 840 N; HK0408 Fw 4, D 8,
  C 8, Cr 1780 N, C0r 1310 N. MISUMI part numbers HK0306-TV-A and HK0408-B.
- NSK F693ZZ on MISUMI (brand NSK Micro Precision): Cr 560 N, C0r 179 N.
- NSK needle sleeves on MISUMI start at a 4 mm bore.
- Conrad items are marketplace offers, not sold by Conrad itself.

</details>
