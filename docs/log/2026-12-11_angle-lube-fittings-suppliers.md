# 2026-12-11 — Suppliers of 90° lubrication fittings for the guide blocks

**Role(s):** engineering, purchasing

## What happened

We searched for angle fittings (90°) that join a 4 mm plastic tube to the M5 hole on top of our
lube elbow on each THK guide block. Three fit: Indunorm, SKF and HIWIN. **Only the SKF fitting can
be bought online today with a confirmed pressure rating.**

| Supplier | Part | Webshop | Size (from the maker) | Pressure | Price |
| --- | --- | --- | --- | --- | --- |
| **SKF**, sold by Sinntec (Germany) | Banjo fitting 504-401-S1-VS (SWVZ-4-M5): a hollow bolt with a ring, the tube leaves at the side | [sinntec-shop.com](https://sinntec-shop.com/SKF-Banjo-fitting), "available immediately" | 18 mm high, of which 5 mm thread; 21.8 mm reach to the side; ring Ø8.8 mm; spanner 8 mm | 300 bar | €12.94 without VAT |
| **HIWIN** | Push-in fitting M5-D4, 90°, article 20-000465 | [hiwin.de](https://www.hiwin.de/en/Products/Linear-guideways/Linear-guideway-accessories/Lubrication-fittings/Push-in-fittings/Push-in-fitting-angled-4-M5x0,8/p/20-000465), needs an account | thread 4 mm; other sizes not read | not confirmed | not shown |
| **Indunorm** | Schmieranschluss-M5-W (90°) | shop.indunorm.eu closed for maintenance (also on 2026-12-02) | 13.5 mm high, of which 3.5 mm thread; body Ø8.5 mm; spanner 8 mm | not in the catalogue | ask Indunorm |

Sources for the sizes: SKF catalogue "Fittings and accessories for lubrication systems" 2026,
page 94; Indunorm accessories catalogue 2014, page 12. The HIWIN data sheet could not be read: the
product page hides it behind a tab that our tool could not open.

**Other finds:**

- **HIWIN** sells 90° fittings for M3 (3 mm tube), M4, M5, M6×0.75 and G1/8, and 90° lubrication
  adapters such as LF-64 (M6 to M4) ([push-in fittings](https://www.hiwin.de/en/Products/Linear-guideways/Linear-guideway-accessories/Lubrication-fittings/Push-in-fittings/c/5042),
  [adapters](https://www.hiwin.de/en/Products/Linear-guideways/Linear-guideway-accessories/Lubrication-fittings/Lubrication-adapter/c/5040)).
- **SKF at Sinntec** also has 90° push-in fittings for 4 mm tube with M6, M8×1, M10×1 or R1/8
  threads, about €8.78 each, 300 bar. None has an M5 thread
  ([shop page](https://sinntec-shop.com/SKF-Elbow-fitting-with-tapered-thread)).
- **Hausammann** (Switzerland) lists angle push-in fittings for oil and grease from M6 upwards, no
  M5. Their catalogue did not open: the site checks the browser first.
- **Compressed-air fittings are not suitable.** Festo, SMC, Legris and RS PRO sell M5 elbows for
  4 mm tube, but they are rated for about 10 to 20 bar of air. A grease gun builds far more.

## Open Questions

- **Grease.** SKF says these connectors suit oil and fluid grease. Our THK grease AFB-LF is stiff.
  Ask SKF or Sinntec whether it works.
- **Pressure.** The 300 bar is SKF's figure for its connectors. Check the highest pressure of the
  grease gun we will use. HIWIN and Indunorm give no figure: ask them.
- **Shipping.** Sinntec's page does not say whether it ships to Belgium.
- **Tube depth.** In the SKF fitting the 4 mm tube goes 19 mm deep (catalogue page 92). Allow for
  it in the tube route.
- **Space.** Each fitting stands 10 to 13 mm above its seat. Only 7.3 mm is free between the QZ
  and the middle part of carriage-bottom
  ([QZ log](2026-12-11_qz-lubricator-on-the-guide-blocks.md)). Carriage-bottom still needs a
  pocket. An angle fitting lets the tube leave sideways inside that pocket.

## Next Steps

- Choose one fitting, model it in STOQ and check it against carriage-bottom in the CAD.
- Ask Indunorm (bt@indunorm.eu, +49 203 7691-0) for the price and pressure of the M5-W while their
  shop is closed.
