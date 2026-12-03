# 2026-12-03 — Drive search in the EtherCAT product guide, and the price requests sent

**Role(s):** engineering, purchasing

## Goal

Niels asked to go through the members of the EtherCAT Technology Group (ETG) and find every servo
drive that meets our requirements, and to say whether there are new candidates. A second step
checked all Infranor drives in depth. This entry also records the price requests that were sent on
2026-12-02 and 2026-12-03.

## Work Done

### Short answer

- **Three new candidates. None is confirmed to pass every hard requirement.**
  1. **Infranor XtrapulsPacHP-230/05-ed** (France). It passes 11 of the 14 hard requirements in
     Infranor's own documents. DRV-08, DRV-10 and DRV-13 are not confirmed.
  2. **SERAD SMD230/02** (France). BiSS C unidirectional, a 100 µs position loop, CiA 402 in CSP
     mode and STO at SIL 3 / PL e are in SERAD's own documents. Linear motor setup, DRV-10, the
     acceleration feedforward and the STO testing body are not confirmed.
  3. **Promicon CompactMotion CPM-1404** (Germany). A weak candidate: the only sources are old
     brochures (2013, and a CPM-1000 brochure of 2017). They list linear motors, a PTC
     input, "BiSS" and STO PL e / SIL 3 from TÜV. BiSS-C, CiA 402, the loop rate and DRV-10 are
     not confirmed.
- **Price requests sent** to all three makers on 2026-12-03, and to the distributor ATB Automation
  (several brands). No answers yet.
- **No other new drive survives.** About 35 makers or product lines that were not in our logs
  were screened. Most fail DRV-08: they do not read BiSS-C.
- **The ETG list now works in Chrome.** Earlier searches could not open the ETG product guide
  (error 403). In the user's Chrome it opened. This closes the gap named in the
  [log of 2026-12-02](2026-12-02_drive-status-before-the-final-price-requests.md): we have now
  seen every maker that lists an EtherCAT servo drive with the ETG.

### How the search worked

The ETG members page lists 7,927 companies with no product type, so it cannot show which ones
make drives. The ETG Product Guide can: it lists 267 entries under "Drive Technology – Servo
Drives", from 107 makers. Each maker was compared with our logs. The makers and the newer product
lines that were not in the logs were checked by four parallel helpers against DRV-01 to DRV-14.
A maker is stopped at the first hard requirement that its own document shows it fails. Anything
else is NC (not confirmed), and NC is never a pass. The SERAD and Promicon results, and the Infranor
user guide, were checked by hand afterwards.

### Infranor, all current drives

| Family | Result |
| --- | --- |
| XtrapulsPac | Discontinued ("Legacy products"). Replaced by the PacHP |
| XtrapulsCD1 | Fail DRV-07: RS-232, CANopen or PROFIBUS only |
| XtrapulsEasy 230 | Fail DRV-07 and DRV-08 |
| XtrapulsEasy 60Vdc | Fail DRV-07: CANopen only |
| IRD | Fail DRV-04: 48 V DC supply, trips at 62 V |
| **XtrapulsPacHP-230/05-ed** | No fail found. Details below |

XtrapulsPacHP-230/05-ed against the hard requirements:

| Req. | Result | Evidence in Infranor's documents |
| --- | --- | --- |
| DRV-01, 02 | Pass | 2.5 A rms rated, 5 A rms for 3 s; 1 s at standstill (installation manual p. 15) |
| DRV-03 | Pass | Peak limit 0x6073, rated current 0x6075, I²t trip (user manual p. 70, 95) |
| DRV-04 | Pass | 110 to 230 VAC single phase, about 325 V DC (installation manual p. 15) |
| DRV-05 | Pass | Linear motor on encoder 2, pole pitch set in µm, auto-phasing (user manual p. 18, 126) |
| DRV-06 | Pass | PTC probe type, trip set in ohm, default 2,400 Ω (user manual p. 104). The voltage on the sensor is NC |
| DRV-07 | Pass | Version "-ed" is EtherCAT; CSP mode (user manual p. 171) |
| DRV-08 | NC | BiSS-C is supported. The frame (data length, CRC, error and warning bits) is not described |
| DRV-09 | Pass | Position and speed loop at 2, 4 or 8 kHz (user manual p. 131). Default 2 kHz: set it to 8 kHz |
| DRV-10 | NC | The Optio FFT shows gain only, no phase. Oscilloscope rate, export and our own setpoint are not documented |
| DRV-11 | Pass | EU Declaration of Conformity of 18/11/2026. EMC category **C3**: an extra mains filter may be needed |
| DRV-12 | Pass | STO SIL 3 / PL e Cat. 3, TÜV SÜD certificate M6A 003467 0004 Rev. 01, valid to 2030-07-30 |
| DRV-13 | NC | Following error and encoder faults stop the drive. What it does at the software limit 0x607D is not stated |
| DRV-14 | Pass | Speed and acceleration feedforward gains (KFp, KBv, KAv), and 0x60B1 / 0x60B2 (user manual p. 129 to 130) |

Preferred items: no free biquad (P1 fails: three notches and a low-pass), a published loop diagram
(P2), 8 kHz possible (P3, not confirmed with BiSS-C and EtherCAT together), STO SIL 3 (P4). The
PacHP-230/11-ed (5.5 A rms rated, 11 A rms for 3 s) gives the full MK21 peak (P9).

One extra risk: the user manual (p. 128) says the position factor must be 4096 increments per
motor revolution. For a linear motor that could mean 4096 steps per 30 mm, about 7.3 µm. Infranor
must say whether the position loop uses the full 0.1 µm of the encoder.

No Israeli link found. The drives are made by Infranor S.A.S in Lourdes, France. The owners of the
group are not published.

### SERAD SMD230/02

Checked by hand in SERAD's installation guide SMD230-A-GI-2329-EN and communication manual
SMD230-MC-2110-EN: supply 230 VAC single phase (bus 310 to 400 V), 2.5 A rms rated and 7.5 A rms for
2 s, BiSS C unidirectional up to 64 bits in total, current loop 50 µs, speed and position loop
100 µs, EtherCAT CoE with CSP mode, STO Category 4 / SIL 3 / PL e, PTC sensor type, stop on
following error, software limits, velocity feedforward.

Not confirmed: how to set up a linear motor (the manual counts pole pairs and points per turn), the
32-bit BiSS-C frame with CRC, acceleration feedforward, DRV-10, the STO testing body and the
Declaration of Conformity. The SERAD IMD fails DRV-08.

### Other makers screened today

| Fails | Drives |
| --- | --- |
| DRV-08 (no BiSS-C) | IRT 2000/4000, Eckelmann E°Darc C and K, Bucher JetMove 3000, SERAD IMD, ANCA AMD2000, Phase Motion Control AxN, Stöber SD6, Parker SLVDN (also obsolete), STEP AS260 |
| DRV-05 (no linear motor) | Panasonic MINAS A7B ("Class 9 Linear" is marked "Cannot be used") |
| DRV-07 (no CiA 402) | ANCA AMD5x G2 (SoE only) |
| DRV-04 (bus voltage) | Ingenia Triton Core, Synapticon Node 400, Servotecnica, Robot Motion Control MSD (48 V, from the ETG entry) |
| Not a drive | Hivertec HES-C400, dresden elektronik deSAC / deSDAC |
| Israeli link | Unitronics and Mega-Fabs are on the ETG list and stay out |

Still open, with too little public data: LS iX7NH (BiSS-C listed by a distributor only), Triamec
TSP700 (three phase, too large, and Triamec is dropped on price), Justek JSMD-02E, Robox RID20-E,
HollySys DX50D (its user guide link gives a 404 error), Brunner Elektronik, JMC, Tsino-Dynatron
CoolDrive A8, Ingenia Jupiter, Mitsubishi MR-JET, ABB E530 / E550, Schneider Lexium 18E.

One helper thinks the Motor Power Company Flexi Pro may be a Servotronix design. This is a guess,
with no proof. Settle it before anyone looks at that drive.

### Price requests and their status (Gmail, read on 2026-12-03)

| Sent | To | Drive | Status |
| --- | --- | --- | --- |
| 2026-12-03 | SERAD | SMD230/02 | 5 questions (linear motor setup, BiSS-C frame, recording and Bode, PTC voltage, newer manual). Quote for 1 and 20. No answer |
| 2026-12-03 | Promicon | CPM-1404 | 10 questions, first whether the CPM-1000 is still made and has CiA 402. Quote for 1 and 20. No answer |
| 2026-12-03 | Infranor France | XtrapulsPacHP-230/05-ed and 230/11-ed | 9 questions (the NC points above). Quote for 1 and 20, and a Belgian seller. No answer |
| 2026-12-03 | ATB Automation (BE) | Any brand | Requirements only, in Dutch. No answer |
| 2026-12-02 | Act in Time | Inovance SV680NS2R8I-GINT and SV680NS5R5I-GINT | 5 questions. No answer. This mail still cites the 62.5 µs loop, which is in the SV660N and SV670P flyers, not in an SV680 document ([log of 2026-12-02](2026-12-02_drive-status-before-the-final-price-requests.md)) |
| 2026-12-01 | Eltrex | Copley XEC-230-09 | Copley can ship 1 piece in 8 to 9 weeks. The BiSS-C frame length is still not answered |
| 2026-12-03 | Akribis Germany | AGD155-EC-2A06, AGD156-EC-2A03 | Reminder sent for the quote and the last questions. Ballpark prices of 2026-11-17: € 506 and € 374. **Agito Akribis is on the list of excluded Israeli suppliers**; this request was meant for price comparison only ([log of 2026-11-04](2026-11-04_agito-akribis-agd155-ec-price-request.md)) |

No sent mail to Festo, Klefinghaus, DynamicDrives (Kollmorgen), Panasonic or Delta was found after
2026-12-01, and no draft is waiting. The
[log of 2026-12-02](2026-12-02_drive-status-before-the-final-price-requests.md) planned these for
2026-12-03.

## Decisions Made

No purchase decision.

## Open Questions

1. The order is planned for the week of 2026-12-07. The new candidates depend on answers that
   may come later. Which drive is ordered if they do not answer in time?
2. Festo, DynamicDrives (Kollmorgen AKD2G), Panasonic and Delta: are these requests still to be
   sent?

## Next Steps

1. Wait for SERAD, Promicon, Infranor and ATB Automation. Judge each answer against the NC points
   above.
2. Send the Festo and DynamicDrives requests if they are still wanted. Their drives are the ones
   with stock or a known delivery time.
3. Update `docs/servo-drive-selection.md` with SERAD, Infranor PacHP and Promicon when the answers
   come in.

<details>
<summary>Sources</summary>

- ETG members page <https://www.ethercat.org/en/members.html> and ETG Product Guide
  <https://www.ethercat.org/en/products.html>, read in the user's Chrome on 2026-12-03.
- Infranor: installation manual PacHP 2.10, user manual PacHP 1.2.8.100.c, EU Declaration of
  Conformity of 18/11/2026, TÜV SÜD certificate, application note on servo loop tuning, all from
  <https://infranor.com/en/downloads/>. Read in Chrome by a separate session.
- SERAD: SMD230-A-GI-2329-EN, SMD230-PR-2103-EN, SMD230-MC-2110-EN, from
  <https://www.serad.com/wp-content/uploads/Documentation/05%20-%20Variateurs%20pour%20moteur%20brushless/SMD/>.
- Promicon: <https://www.promicon.de/pdfs/compactmotion_fn.pdf> (2013) and
  <https://www.promicon.de/compactmotion-uebersicht-geraete.html>.
- Fails of other makers: IRT brochure 2016, Eckelmann drive controller page, Bucher JetMove 3000
  manual (BA 116) p. 25, SERAD IMD-PR-R2133-EN, ANCA AMD2000 and AMD5x G2 brochures, phase.eu AxN
  page, Stöber drive controller page, Parker SLVDN manual §9.4.1, Panasonic SX-DSV03714 R4.0
  p. 12 and p. 124, ETG product entries for STEP AS260, HollySys DX50D, Ingenia Triton Core.

Mistake rules applied: pass or fail only from the maker's own document
([loop rate mistake](../mistakes/2026-09-29_loop-rate-from-a-trade-article.md)); the encoder is the
RSF AK MC 15 B of the current design
([old encoder mistake](../mistakes/2026-11-04_drive-check-used-the-old-encoder.md)); requirements
in rms with their short names
([price request mistake](../mistakes/2026-11-25_price-request-listed-a-current-we-do-not-need.md)).

</details>
