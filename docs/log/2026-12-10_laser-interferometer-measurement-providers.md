# 2026-12-10 — Laser interferometer measurement of the compact stage: who can do it, and the price

**Role(s):** engineering, measurement, purchasing

## Goal

Find a company or a lab in Belgium that can measure the compact stage with a laser interferometer
(an instrument that measures distance with laser light), and find its price per day. The
measurement must check the accuracy targets of the stage:

| Requirement | What it means | Limit |
| --- | --- | --- |
| STG-04 | Positioning error along the motion | ± 5 µm over the full travel |
| STG-05 | Straightness (sideways) and flatness (up and down) | ± 2 µm |
| STG-06 | Roll, pitch and yaw of the carriage | ± 20 µrad each |
| STG-07 | Repeatability, always from the same direction | ± 0.1 µm |
| STG-08 | Repeatability, from both directions | ± 0.3 µm |

The limits come from `modules/compact-stage/architecture/compact-stage.sysml`. The usable travel
is 222 mm between the two damper contacts, inside the 230 mm measuring length of the encoder scale.

## Outcome

- **No provider in Belgium or the Netherlands publishes a day price.** All of them give a quote on
  request. A price must be asked. I did not invent a range.
- **The only public day price found is old and German:** 300 € per day for the laser
  interferometer of a German service firm (maschinendoc, price list of 03/2017). The page does not
  say what is included. A technician and travel are most likely extra, but this is not confirmed.
- **Other numbers found do not answer the question:** Belgian calibration labs (Calimet) list prices
  per small instrument, not per day. One provider writes that a 3-axis machine tool takes 4 to 6
  hours. A new µLine 10 interferometer costs 21 500 € net; a used Renishaw XL-80 is offered for
  about 13 000 to 26 000 USD. No rental price for an XL-80 was found.
- **KU Leuven is the best first contact.** Its Manufacturing Metrology group has interferometers
  that measure position, pitch, yaw, roll, straightness and flatness, and three labs with a
  controlled climate. A stage this small can go to the lab. A controlled climate matters for
  STG-07 (± 0.1 µm).

### Providers, best fit first

| Provider | Where | What their page says | Fit for the stage |
| --- | --- | --- | --- |
| KU Leuven, Manufacturing Metrology group (also the manufacturing metrology lab of Flanders Make) | Leuven | Renishaw ML10 with EC10 air compensation: linear, angle, straightness, squareness. HP 5518A: linear, pitch, yaw, roll, straightness, squareness, flatness, parallelism. "Three acclimatized metrology labs". Service: calibration of CMMs and machining centres. No prices. | Best: all the wanted errors and a climate-controlled lab. Both instruments are older types. Accreditation: not confirmed. |
| HEIDENHAIN Belgium | Belgium | On-site axis calibration with a laser interferometer: position, straightness, squareness, flatness, angle; to ISO 230-2; also for machines without a HEIDENHAIN control. | Good for position and straightness. Made for machine tools: ask if they take a bare stage. Not confirmed: the page refused a direct read, only a search summary was seen. |
| GIMA-Machines | Aartselaar | Owns a Renishaw XL-80 with optics for length, angle, straightness, flatness and squareness. | Possible. Not confirmed that they measure for other companies. |
| Sirris | Belgium | Writes about laser tracer, ballbar and R-test for machine accuracy. No service page found. Author named on the page: Samuel Milton. | Ask. A laser tracer suits a whole machine more than one short axis. |
| BRAND TS | Ermelo, NL | Lasertex HPI-3D. Their measurement service also calibrates machine tools on site. Has a rental section. | Backup, and a possible rental. |
| IBS Precision Engineering | Eindhoven, NL | Machine calibration and measurement services. | Backup; a precision specialist. |
| Renishaw Benelux | Breda, NL | Sells the XL-80 and XM-60. | Ask for a list of service partners in Belgium. |

### Points to settle in the request

- **The measurement must be clearly better than the limit.** ± 0.1 µm repeatability and ± 2 µm
  straightness are hard outside a lab with a controlled climate. The request asks each provider
  for its measurement uncertainty per error, from its own calibration certificate. I did not check
  the instrument data sheets, so their uncertainty is not confirmed.
- **Roll needs a different method.** A standard interferometer setup measures pitch and yaw. The
  request asks how they measure roll (STG-06).
- **The stage must move on command.** It needs its drive and controller to step to fixed
  positions. The drive is not chosen yet, so the measurement can only happen after that. A price
  now is for the budget.
- **Two standards cover the job:** ISO 230-2 for the positioning error and the repeatability, and
  ISO 230-1 for straightness and the angle errors. The request names both.

## Draft price request (English)

Not sent. Send it to KU Leuven, HEIDENHAIN Belgium, GIMA-Machines and Sirris first. The email
addresses are not confirmed: take them from each contact page.

> **Subject:** Price request: laser interferometer measurement of a 220 mm linear stage
>
> Dear Sir or Madam,
>
> Refaqt develops a compact linear stage driven by a linear motor. We want an independent
> measurement of its accuracy with a laser interferometer, and we would like a price.
>
> What we want to measure, over a travel of about 220 mm:
>
> - Positioning error along the motion: limit ± 5 µm (ISO 230-2)
> - Repeatability from one direction: limit ± 0.1 µm, and from both directions: limit ± 0.3 µm
>   (ISO 230-2)
> - Straightness sideways and flatness up and down: limit ± 2 µm (ISO 230-1)
> - Roll, pitch and yaw of the carriage: limit ± 20 µrad each (ISO 230-1)
>
> Our proposal: about 23 target positions, 10 mm apart, 5 runs in each direction. Please tell us if
> you advise a different plan.
>
> The stage is small (the base is 440 mm long) and can be brought to your lab. It comes with its own
> drive and controller and steps to the target positions on command.
>
> Our questions:
>
> 1. Your price per day, or per job, and the travel cost if you measure at our site.
> 2. How long the job takes.
> 3. Your measurement uncertainty for each of the errors above, from your calibration certificate.
>    Can you reach the level that the ± 0.1 µm repeatability needs?
> 4. How you measure roll.
> 5. Is the measurement done in a room with a controlled temperature, and which temperature
>    stability does it have?
> 6. Is the result traceable, and is your lab accredited for it (ISO/IEC 17025)?
> 7. What the report contains: raw data, plots, and the values to ISO 230-2.
>
> The stage is not built yet. We expect to need the measurement in 2027 and ask for a price now
> for our budget.
>
> Kind regards,
> Niels Bosmans
> Refaqt

## Draft price request (Dutch)

> **Onderwerp:** Prijsaanvraag: meting met laserinterferometer van een lineaire tafel van 220 mm
>
> Geachte heer, mevrouw,
>
> Refaqt ontwikkelt een compacte lineaire tafel met een lineaire motor. We willen de
> nauwkeurigheid onafhankelijk laten meten met een laserinterferometer, en vragen daarvoor een
> prijs.
>
> Wat we willen meten, over een slag van ongeveer 220 mm:
>
> - Positioneerfout in de bewegingsrichting: grens ± 5 µm (ISO 230-2)
> - Herhaalbaarheid uit één richting: grens ± 0,1 µm, en uit beide richtingen: grens ± 0,3 µm
>   (ISO 230-2)
> - Rechtheid zijwaarts en vlakheid op en neer: grens ± 2 µm (ISO 230-1)
> - Rol, stamp en gier (roll, pitch, yaw) van de slede: grens ± 20 µrad elk (ISO 230-1)
>
> Ons voorstel: ongeveer 23 doelposities, 10 mm uit elkaar, 5 runs in elke richting. Laat ons
> weten als u een ander plan aanraadt.
>
> De tafel is klein (de basis is 440 mm lang) en kan naar uw lab komen. Hij heeft een eigen sturing en
> gaat op commando naar de doelposities.
>
> Onze vragen:
>
> 1. Uw prijs per dag, of per opdracht, en de reiskosten als u bij ons meet.
> 2. Hoe lang de meting duurt.
> 3. Uw meetonzekerheid voor elke fout hierboven, volgens uw kalibratiecertificaat. Haalt u het
>    niveau dat de herhaalbaarheid van ± 0,1 µm vraagt?
> 4. Hoe u de rol meet.
> 5. Gebeurt de meting in een ruimte met geregelde temperatuur, en hoe stabiel is die?
> 6. Is de meting herleidbaar, en is uw lab daarvoor geaccrediteerd (ISO/IEC 17025)?
> 7. Wat het rapport bevat: ruwe data, grafieken en de waarden volgens ISO 230-2.
>
> De tafel is nog niet gebouwd. We verwachten de meting in 2027 en vragen nu een prijs voor ons
> budget.
>
> Met vriendelijke groeten,
> Niels Bosmans
> Refaqt

## Open Questions

- The day price of every provider. Only a quote will tell.
- Whether HEIDENHAIN Belgium, GIMA-Machines and Sirris measure a bare stage, not a machine tool.
- The measurement uncertainty that each provider reaches, compared with ± 0.1 µm (STG-07).
- The year 2027 in the request is a guess for the budget. Niels Bosmans should check it.

## Next Steps

1. Niels Bosmans checks the drafts, adds the email addresses and sends them.
2. Ask Renishaw Benelux for their service partners in Belgium.
3. When the quotes come in, compare price, uncertainty and lab climate in a new log entry.

<details>
<summary>Sources</summary>

- KU Leuven services: https://www.mech.kuleuven.be/en/research/mm/services (read on 2026-12-10)
- Flanders Make manufacturing metrology lab:
  https://www.flandersmake.be/en/test-infrastructure/manufacturing-metrology-lab
- HEIDENHAIN Belgium machine calibration:
  https://www.heidenhain.be/nl_BE/technische-service/services/machinekalibratie/ (search summary
  only)
- GIMA-Machines XL-80: https://gima-machines.com/renishaw-xl-80-lasersysteem/
- Sirris: https://www.sirris.be/en/inspiration/machine-tool-error-evaluation-methods
- BRAND TS: https://brand-ts.com/en/measure-systems/hpi-3d-laser-interferometer.html
- IBS Precision Engineering: https://www.ibspe.com/page/about-ibs.htm
- maschinendoc price list (Stand 03/2017):
  https://www.maschinendoc.com/nutzungsgebuehren-fuer-messgeraete/ (read on 2026-12-10)
- US lab, 300 USD per machine plus travel: https://icmcal.com/wp/calibration/dimensional/
- Calimet price list 2026: https://www.calimet.be/files/prijslijst_nl.pdf
- µLine 10 price: https://www.hoffmann-group.com/DE/de/hom/p/467579-10
- Used XL-80: https://www.ebay.com/itm/375714865201
- Stage limits: `modules/compact-stage/architecture/compact-stage.sysml`, STG-04 to STG-08; travel
  between the damper contacts: the encoder interface in the same file.

</details>
