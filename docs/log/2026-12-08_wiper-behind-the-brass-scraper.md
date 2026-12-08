# 2026-12-08 — Soft wiper behind the brass scraper: own designs dropped, a bought wiper next

**Role(s):** engineering, cad, simulation, purchasing

Work from 3 to 8 December 2026 on the soft part of the seal strip scraper on the compact stage. The
soft part is the rubber lip behind the brass scraper at each end of the carriage.

## Outcome

- **We stop designing our own rubber wiper.** Four of our own concepts were checked: a square
  cord, a 2 mm NBR sheet, and two versions of a 1 mm HANENITE sheet. Each one either pressed too
  hard on the strip or needed more work to make it stable. The next session designs the scraper
  around a bought wiper. See the [decision](../decisions/2026-12-08_bought-wiper-behind-the-brass-scraper.md).
- **The brass scraper in front stays.** All makers of way wipers ask for a metal pre-wiper when hot
  chips can reach the rubber.
- **The open slot limits any wiper, bought or our own.** Over the 176 mm wide open slot, only its
  125 N pull holds the strip flat. That gives a stiffness of only about 0.065 N/mm per mm of width
  (a rough estimate). A lip that is stiffer than this pushes the strip down instead of wiping it.
  Then the 0.15 mm gap under the brass grows, and chips can pass. Any wiper must be checked for this.
- **No maker publishes a friction force.** Friction must be measured on a bench.

## What we learned about bought wipers

### THK end seals

THK makes its block end seals of "special synthetic rubber with high wear resistance". THK does not
name the rubber type. THK's "ZZ" option has a metal scraper in front of the rubber seal. This is the
same idea as our brass plus soft lip.

THK's own test is a warning for coolant. An SHS45 block with end seals only, sprayed with
water-soluble coolant, broke its seal lip after 1,700 km. With the extra LaCS scraper in front,
there was no damage after 5,000 km. Source: THK General Catalog, pages A1-10, A1-514 and A1-515.

### Wipers for glass and screens

Car wiper refills, window squeegee rubbers (Moerman) and screen-printing blades are cheap and easy
to get in Belgium. But no seller gives the cross-section, so they could not be checked in the CAD.

### Way wipers with a published cross-section

| Product | Section | Result in the CAD |
| --- | --- | --- |
| Hennig HEMW B1 (560 mm), B1 L (1000 mm) | 9.5 mm high, 2.5 mm body on a steel insert, NBR | Close. See below. |
| Gaden "F mini" | 11.5 mm high when mounted | 1.1 mm too tall |
| Eickmeyer PU strip 4 × 7 mm | Rectangle | Too stiff, and no play |
| Tsubaki BA 18, other Hennig and Gaden types | 14–25 mm high | Much too big |

**The HEMW B1 does not fit the brass and pocket design of 2026-11-10 as it is.** One straight strip
cannot fit both in the middle and in front of the top rollers. It fits everywhere if:

- the brass is 3 mm long over the whole width;
- the rear face of the HEMW is 6.2–6.4 mm from the carriage end face;
- the HEMW is cut down by 4.3 mm over about 17 mm of width, at the middle M5 hole (the "bridge").

With the 3 mm brass, the spring plungers and pull screws for the brass height need a new place.

![](images/2026-12-08-01.png)

*Figure 1. HEMW B1 in the scraper design of 2026-11-10: it fits in the middle or at the rollers,
not both.*

![](images/2026-12-08-02.png)

*Figure 2. HEMW B1 behind a 3 mm brass over the whole width: it fits, except at the bridge.*

### Facts from the makers (Tsubaki, Hennig/Gaden, EITEC, Hema)

- **Pre-wiper.** Tsubaki asks for a pre-wiper of stainless spring steel or brass against hot chips.
  Hennig builds a metal lip guard into type AL. Hennig AB and EITEC FBA-P are sold with a pre-wiper.
- **Fixing.**
  - Tsubaki: the rubber lip sits in an aluminium holder that is screwed on.
  - Hennig AL: screwed. Hennig AB and SK: screwed or clamped.
  - EITEC: screwed, welded or riveted.
  - Hema: spot-welded.
- **Holes.** Straight stock lengths have no holes. Holes are made only to order, or on request.
- **Press-in recommended by the makers.**

  | Maker and wiper | Press-in |
  | --- | --- |
  | Gaden, EITEC | 0.5–1 mm |
  | Hema | about 1 mm |
  | Tsubaki, polyurethane lip | about 2 mm |
  | Tsubaki, NBR rubber lip (VARIO) | at most 1 mm |

- **Friction.** None of them publishes a value.

## Our own concepts (sketches by Niels Bosmans)

All fits were measured in sections of the current CAD at three places across the width:
- the middle (y = 70);
- the centre of a top roller (y = 34.5);
- the bridge over the middle M5 hole (y = 105).

The forces are estimates from a large-deflection beam model. The rubber stiffness comes from the
Shore A hardness with the Gent formula; it is not from a data sheet. The friction coefficient of
0.5–1.5 is assumed.

### 1. Square rubber cord in a printed holder

![](images/2026-12-08-03.png)

*Figure 3. Sketch: brass, screw, printed holder, 5 mm rubber cord with a cavity above.*

- **Fit.** A 5 mm cord hits the roller and is too high at the bridge. A 4 mm cord fits if the brass
  is 1.5 mm and forms the front face of the pocket.
- **Force.** A solid cord pressed 0.4 mm is far too stiff. The rough estimate is 200–400 N of
  pressing force over the full width.
- **Result.** Dropped.

![](images/2026-12-08-04.png)

*Figure 4. 4 mm cord behind a 1.5 mm brass in the three sections.*

### 2. 2 mm NBR sheet clamped between two printed holders

![](images/2026-12-08-05.jpg)

*Figure 5. Sketch: NBR sheet of 2 mm between holder parts A and B, bent forward; brass outside the
carriage-top, held by button-head screws.*

- **Fit.** It fits in the middle. At the rollers, the free lip can be at most 3.5 mm at 45°.
- **Force.** With 0.5 mm press-in, a short 2 mm lip at 45° presses with 0.81 N/mm where the strip
  lies on solid base. Over the slot it pushes the strip down 0.49 mm.
- **Result.** Too stiff.

![](images/2026-12-08-06.png)

*Figure 6. 2 mm sheet as sketched (top) and with the longest lip that fits (bottom).*

### 3. 1 mm HANENITE sheet, 33 Shore A

HANENITE GP-35LE is a "low elasticity" rubber made by Naigai Rubber and sold by MISUMI. Its data
sheet values are for reference only:

| Property | Value |
| --- | --- |
| Hardness | 33 Shore A |
| Tensile strength | 11.9 MPa |
| Elongation | 790 % |
| Maximum operating temperature | 60 °C |

The data sheet gives no stiffness. Hot chips are much hotter than 60 °C, so the brass must stop all
of them.

![](images/2026-12-08-07.jpg)

*Figure 7. Sketch: front and rear sheet holder, rear holder 0.5 mm above the strip, lip at
α = 20°.*

![](images/2026-12-08-08.jpg)

*Figure 8. The same sketch, coloured: brass (orange), front sheet holder (green), rear sheet holder
(blue), rubber (black).*

My first two readings of these sketches did not match what was meant, so their figures are not
kept here. The findings that still hold for a 1 mm sheet with a short clamped lip at 20° to the
strip, pressed 0.5 mm:

- **Force.** The total pressing force is about 1.2–1.7 N per scraper. Friction is about 1–2.6 N
  per scraper, and twice that for the two scrapers of the carriage. Over the slot the strip goes
  down only about 0.1 mm.
- **Friction direction.** A flat 20° lip hardly digs in. When friction pushes the lip back, the
  pressing force rises by only 13–30 %.
- **A 2 mm sheet** in the same layout presses about 3.5 times harder. It pushes the strip down
  about 0.35 mm.

![](images/2026-12-08-09.png)

*Figure 9. Last sketch (8 December): straight 1 mm sheet between the front holder (green) and the
rear holder (blue). The blue holder sits entirely in front of the outer-row M5 hole and hooks into
the green holder. A cavity in the green holder lets the brass touch at the top and the bottom.*

Model of the last sketch, not finished:
- **How it works.** The sheet hangs straight down from the holders and is bent forward by the
  strip, like a buckled column.
- **Force.** Its force stays almost the same whatever the press-in. It is close to the buckling
  load: about 0.012 N/mm for a 6 mm free length, and about 0.027 N/mm for 4 mm. Over the slot that
  pushes the strip down about 0.18 mm (6 mm free length) or 0.38 mm (4 mm free length).
- **Friction direction.** When friction pushes the tip back (this carriage end leading), no stable
  sliding shape was found above a friction coefficient of about 0.8–1.5. The lip would stick and
  then jump or fold back, unless the rear holder supports the bent part of the sheet.
- **Stopped here.** The work stopped before this was settled.

## Side findings

- **Broken simulation case.** The case `modules/compact-stage/simulation/cases/brass-tpu-scraper` no
  longer runs. It still looks for the strip corner screws, which the
  [end clamp decision](../decisions/2026-11-20_strip-held-by-an-end-clamp.md) removed. The corner
  wings and the 45° rib of the brass were only there to avoid those screws.
- **Outer-row M5 holes on top of carriage-top (xr 5).** At y 105 the hole goes down to z 45.8; at
  y 25 and 185 it ends at about z 51.7. The inner-row holes (xr 25) end at about z 47.8. A pocket
  for a wiper at the end face meets the hole at y 105 first. Niels accepted shortening it to the
  inner-row length.
- **Stroke.** Brass and holders outside the carriage end face cost stroke. In these concepts they
  stuck out about 5–9 mm at each end.

## Open questions

- Which bought wiper, and with which holder? HEMW B1 is the only one checked so far. A price and data
  request to Hennig (preload, friction, price, delivery to Belgium) is not sent yet.
- Does any wiper keep the strip within about 0.1 mm over the open slot?
- How much friction and stick-slip is acceptable for the linear motor?

## Next steps

- In a new session: design the scraper around a bought wiper, starting from HEMW B1 behind a 3 mm
  brass.
- Fix or retire the case `brass-tpu-scraper`.
- Measure friction and wiping of the chosen wiper on a piece of strip, dry and with coolant.

<details>
<summary>Sources and method</summary>

- THK General Catalog 515-3E, pages A1-10, A1-512, A1-514, A1-515:
  [catalogue](https://tech.thk.com/en/products/pdf_download.php?file=E_01_LMGuide.pdf),
  [A1-512](https://tech.thk.com/en/products/pdf/en_a01_512.pdf),
  [A1-514](https://tech.thk.com/en/products/pdf/en_a01_514.pdf)
- Hennig, Wiper Systems (USA), page 7 (HEMW B):
  [PDF](https://7658566.fs1.hubspotusercontent-na1.net/hubfs/7658566/_Literature/Hennig-ENG/Protective%20Covers/Wiper%20Systems%20USA.pdf)
- Hennig/Gaden, Wiper Systems, pages 5 and 8: [PDF](https://grupogaden.com/assets/wiper_systems.pdf)
- EITEC FBA brochure, pages 12–13: [PDF](https://www.eitec.de/fileadmin/user_upload/pdf/Eitec_FBA_Prospekt.pdf)
- Tsubaki Kabelschlepp way wipers:
  [page](https://tsubaki-kabelschlepp.com/products/guideway-protection/way-wiper-systems),
  [PDF](https://cdn.shopify.com/s/files/1/0101/5041/2366/files/Kabelschlepp-Machine_and_Chip_Protection.pdf?5334)
- Hema (through Biga Industries): [PDF](https://www.bigaindustries.com/wp-content/uploads/2016/06/racleurs-industriels-hema.pdf)
- Eickmeyer rectangular squeegee rubber: [shop](https://www.eickmeyer24.com/de/Siebdruckzubehoer/Rakelgummi/Rechteck)
- MISUMI, HANENITE low elasticity rubber sheets: [page](https://my.misumi-ec.com/vona2/detail/110300277050/)
- Glass wipers looked at: Moerman Liquidator rubbers
  ([NXT-R](https://www.gebaeudereinigung-shop.de/MOERMAN-Liquidator-NXT-R-squeegee-rubber-45-cm),
  [hard](https://www.gebaeudereinigung-shop.de/MOERMAN-Liquidator-wiper-rubber-hard-35-cm)),
  [Brildor 5 × 25 mm squeegee](https://www.brildor.com/en/screen-printing-squeegee-rubber-5x25mm),
  [Hennlich FBA-V-flex G1](https://shop.hennlich.at/fba-v-flex-g1/1090467).
- Method:
  - The CAD shapes were read with cadquery-ocp and cut into 2D sections across the scraper.
  - The lips were modelled as large-deflection beams in plane strain.
  - The strip over the slot was modelled as a membrane under its pull: stiffness T(1/a + 1/b),
    with a ≈ 11 mm and b ≈ 150 mm.
  - The scripts were scratch work and are not kept in the repository.
- Earlier scraper logs: [2026-10-22](2026-10-22_scraper-at-the-carriage-ends.md),
  [2026-10-30](2026-10-30_scraper-brass-and-tpu.md).

</details>
