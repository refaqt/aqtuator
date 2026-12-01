# 2026-11-30 — Can we build our own servo drive for the MK21? A feasibility study

**Role(s):** engineering, hardware, firmware, purchasing

## Goal

The team asked: can we build our own servo drive for the MAXWELL MK21 linear motor stage, based
on open-source designs and ready-made parts (STM32, Raspberry Pi and similar), with the boards
made and assembled by an on-demand maker such as PCBWay or JLCPCB?

Niels Bosmans set the scope on 2026-11-30:

- **An R&D drive first**, for our own test bench and stages. It is not sold.
- Safety comes from a bought, certified safety relay and contactors, not from the drive.
- **Ready modules where possible.** Our own board only joins them.
- This entry is a study. Nothing is designed or bought yet.

## Short answer

- **Yes, an R&D drive is feasible** from ready modules. It can meet the technical requirements
  DRV-01 to DRV-10 and DRV-13 on paper. Most of them depend on firmware that we must write and
  test ourselves.
- **It cannot meet DRV-11 (CE) and DRV-12 (certified STO).** That is acceptable for R&D only. For
  a drive that we sell, we would have to do the CE work as its maker and have the safe stop
  certified by a testing body. That is a separate, much larger project. Cost and time are not known:
  ask a test house.
- **Recommended set:** a TI C2000 F28P65x controller board, an Infineon EVAL-M1-IM523 power board,
  and one carrier board of our own, made and assembled by JLCPCB or PCBWay. The stop circuit uses a
  Pilz PNOZ s5 safety relay and contactors.
- **Not STM32, and not STMBL as the base.** The F28P65x chip has the EtherCAT interface, the
  inputs for isolated current sensors and a ready TI BiSS-C library on one chip. STM32 needs an extra
  EtherCAT chip and its own BiSS-C code. STMBL (open source) is a good reference, but its
  firmware cannot read BiSS-C, and its GPLv3 licence would make our control code public if we
  ever sold the drive.
- **Raspberry Pi and Arduino** do not fit in the control loops. A Raspberry Pi or a PC is useful
  as the setup and measurement host (scripts over EtherCAT, Bode plot sweeps).
- **Cost:** the three ready boards cost about € 230 together (prices of 2026-11-30, without VAT).
  The carrier board, the sensors, the mains filter, the brake circuit and the safety parts are not
  priced yet. Compare: the Copley XEC-230-09 at about € 1,175. The saving is in money. The cost
  is in our own time: firmware, tests and safety work.
- **Two stock problems:** the LAUNCHXL-F28P65X board was out of stock at DigiKey, with stock
  expected on 1 June 2027. The EVAL-M1-IM523 was also out of stock at DigiKey.
- **Advice:** keep the Copley XEC as the drive for the compact stage. Start the self-built drive
  as a side project only if we want the open control loop (our own filters, our own Bode tool) more
  than the time it costs. Its first step is cheap: one bench setup without the motor.

## How it would look

```mermaid
flowchart LR
  Mains["230 VAC"] --> Filter["EMC filter<br/>Schaffner FN2090-6-06"]
  Filter --> Power["Power board<br/>Infineon EVAL-M1-IM523<br/>rectifier, soft start, 600 V IPM"]
  Power -->|"3 phases, via 2 contactors"| Motor["MAXWELL MK21"]
  Power --- Brake["Brake circuit<br/>(to add)"]
  subgraph Carrier["Our carrier board (JLCPCB or PCBWay)"]
    Sense["Phase current sensors<br/>3 x AMC1306M25 + shunts"]
    Iso["Isolators<br/>ISO7760 / ISO7762"]
    PTC["PTC trip<br/>comparator"]
  end
  Power --- Sense
  Sense --> MCU
  MCU["Controller<br/>TI LAUNCHXL-F28P65X<br/>FOC, position loop, EtherCAT"] --> Iso --> Power
  PTC --> Iso
  Motor -->|PTC| PTC
  Enc["RSF AK MC 15 B<br/>BiSS-C"] --> Pos["BOOSTXL-POSMGR<br/>RS-485"] --> MCU
  MCU <-->|"EtherCAT, CiA 402"| CNC["PC with LinuxCNC<br/>(or Raspberry Pi 5)"]
  Relay["Pilz PNOZ s5<br/>+ e-stop"] -->|"cuts gate supply,<br/>opens contactors"| Power
```

The power board does **not** isolate its control connector from the 325 V bus. So every signal
between the power board and the controller goes through an isolator on our carrier board.

## Parts

| Function | Part | Maker | Why | Price and stock (2026-11-30) | Source |
| --- | --- | --- | --- | --- | --- |
| Controller | LAUNCHXL-F28P65X (chip TMS320F28P650DK9) | TI | EtherCAT slave controller, 16 sigma-delta filter inputs, a configurable logic block for BiSS-C, two 200 MHz cores, on one chip (data sheet p. 1, p. 4) | € 52.37, 0 in stock, expected 1 June 2027 (DigiKey BE) | [Data sheet](https://www.ti.com/lit/ds/symlink/tms320f28p650dk.pdf), [board](https://www.ti.com/tool/LAUNCHXL-F28P65X) |
| Encoder interface | BOOSTXL-POSMGR | TI | RS-485 transceiver and encoder supply. Used by TI's BiSS-C reference design TIDM-1010 | € 65.79, 3 in stock (DigiKey BE) | [TIDM-1010 guide](https://www.ti.com/lit/pdf/tidue73) |
| Power stage | EVAL-M1-IM523 (module IM523-X6A, 600 V, 17 A) | Infineon | Has the EMC filter, rectifier, soft start and its own supply. Three shunts | € 113.09, 0 in stock (DigiKey DE, search result only) | [User manual](https://www.infineon.com/assets/row/public/documents/24/44/infineon-2023-01-eval-m1-im523-user-guide-usermanual-en.pdf) |
| Current sensing | 3 x AMC1306M25, 20 mΩ shunts in the motor phase lines, 3 x UCC12050 isolated 5 V | TI | Reinforced isolation. Linear to 12.5 A with 20 mΩ. Offset at most 5 mA | Not priced | [AMC1306](https://www.ti.com/lit/ds/symlink/amc1306m05.pdf), [UCC12050](https://www.ti.com/lit/ds/symlink/ucc12050.pdf) |
| Signal isolation | ISO7760 / ISO7762 | TI | Six channels, reinforced, for PWM, fault, enable and PTC trip | Not priced | [Data sheet](https://www.ti.com/lit/ds/symlink/iso7760.pdf) |
| Motor PTC input | Comparator TLV7031, divider 4.7 kΩ to 3.3 V, trip at about 2.7 kΩ | TI | Trips between 1 650 Ω and 3 990 Ω (DRV-06). Sensor voltage stays below 2.5 V. An open wire trips | Not priced | [Data sheet](https://www.ti.com/lit/ds/symlink/tlv7031.pdf) |
| Mains filter | FN2090-6-06 | Schaffner | 6 A, 250 VAC | Not priced | [Data sheet copy](https://www.farnell.com/datasheets/3671223.pdf) |
| Safety relay | PNOZ s5, 24 VDC, 750105 | Pilz | PL e, Cat. 4, SIL CL 3. Instant and delayed contacts, delay from 0.04 s | Not priced | [Operating manual 21397-EN-18](https://www.pilz.com/download/open/OM_PNOZ_s5_21397-EN-18.pdf) |
| Contactors | Two in series in the motor leads, one for phase short braking | Not chosen | Rated for 325 V DC and the motor current: to choose | Not priced | — |
| Brake circuit | Brake switch and resistor on the bus | Not chosen | No ready board has one. Size not calculated | Not priced | — |

The carrier board is the only board we design. JLCPCB and PCBWay both assemble boards with parts
they buy for us, and both offer flying-probe tests and a functional test that we specify. JLCPCB
offers acrylic conformal coating. PCBWay shows coating equipment, but coating is not an order
option; ask them.

## Check against the drive requirements

The requirements are in
[`motor-drive.sysml`](../../modules/compact-stage/architecture/motor-drive.sysml). "To build"
means that the drive can meet the requirement, but only once we write and test that part. It is
not a pass.

| Requirement | Result for the self-built drive | Why |
| --- | --- | --- |
| DRV-01, 2.0 A rms continuous | Pass on paper | Module rated 17 A. In Infineon's own test the board ran 5.5 A rms at 220 VAC, 15 kHz, with a heat sink (user manual, p. 26). The manual calls this "input current" in one place and "phase current" in another |
| DRV-02, 5.9 A rms for 1 s | Pass on paper, small margin | 5.9 A rms is 8.3 A peak. The board's overcurrent trip is 10.1 A peak (user manual, p. 7). The trip can be changed with the shunts |
| DRV-03, peak limit and thermal model | To build | Firmware |
| DRV-04, bus 320 V to 600 V | Same as the bought drives | 230 VAC gives about 325 V. Infineon measured 289 V under 900 W load at 220 VAC (user manual). The board allows at most 360 V on its bus, so a brake circuit is needed |
| DRV-05, linear motor, 30 mm, angle search without Hall sensors | To build | Firmware. The absolute encoder helps: the angle search runs once, then the offset is stored |
| DRV-06, PTC input | To build | Comparator on the carrier board. Ask MAXWELL how well the PTC is insulated from the winding |
| DRV-07, EtherCAT with CiA 402 | To build, likely | The chip has an EtherCAT slave controller. TI's C2000Ware lists a CiA 402 example for the F28P65x (not opened). LinuxCNC's EtherCAT driver has a `cia402` component and a generic XML driver |
| DRV-08, reads the BiSS-C encoder, full frame | Pass on paper | RSF frame: 32-bit position, error and warning bits, 6-bit CRC with polynomial 0x43, up to 10 MHz. TI's library reads 32-bit positions, CRC x^6+x+1, up to 10 MHz on 10 m (TIDM-1010 Rev. B, pp. 3–4, 35–36) |
| DRV-09, position loop at 4 kHz or faster | To build and measure | One encoder read takes 8 to 10 µs at 10 MHz (RSF). This leaves room in a 125 µs (8 kHz) loop |
| DRV-10, Bode plot tuning | To build | Our own PC tool. The identification software in this repository already estimates transfer functions with Welch's method. The "maker's software" is then our own |
| DRV-11, CE marking | **Fail.** Accepted for R&D only | Evaluation boards carry no CE marking for use in a product. Refaqt would be the maker |
| DRV-12, certified STO | **Fail.** Replaced for R&D by the stop circuit below | No testing body certifies our drive |
| DRV-13, stops on faults | To build | Firmware. The BiSS-C error bit and CRC give the encoder fault |
| DRV-P1, free biquad filters | Yes, by design | Our own firmware |
| DRV-P2, published loop diagram | Yes, by design | We write it |
| DRV-P3, position loop 8 kHz or faster | To measure | See DRV-09 |
| DRV-P4, STO at SIL 3 / PL e | Fail | As DRV-12 |
| DRV-P5, SS1, brake output, dynamic braking | Partly | The stop circuit gives a braked stop, then power off, and phase short braking. None is certified |
| DRV-P6, password lock | To build | Firmware |
| DRV-P7, every parameter by script | Yes, by design | Parameters as CoE objects over the EtherCAT cable |

## Safety for the R&D drive

The drive has no certified Safe Torque Off. The stop comes from bought, certified parts:

1. An emergency stop button with two channels goes into a **Pilz PNOZ s5**.
2. Its **instant contacts** go to a stop input of the drive. The drive brakes at full force. This
   step is not safe on its own. It only makes the stop shorter.
3. Its **delayed contacts** cut the supply of the gate drivers, and open **two contactors in
   series** in the motor leads. The contactors' mirror contacts go back into the PNOZ. The gate
   supply goes off first, so the contactors open with no current.
4. A **third contactor** with normally closed contacts shorts the motor phases through resistors
   when it has no power. Our earlier model gives about 160 N to 200 N of braking force between
   3 m/s and 1 m/s ([damper log](2026-10-20_damper-impact-cases.md)). The end dampers stay the
   last protection.
5. Set the delay from a measured stop time. Test the stop regularly; the PNOZ s5 manual gives the
   test intervals.

A contactor in the mains alone does not stop the motor: the bus capacitors stay charged. The whole
stop function still needs its own Performance Level calculation to EN ISO 13849-1. The relay's
level is not the level of the whole function.

## Open-source bases and licences

| Base | Licence | State | Use for us |
| --- | --- | --- | --- |
| STMBL v4 ([rene-dev/stmbl](https://github.com/rene-dev/stmbl)) | GPLv3 | Last commit 2022-03-22. Power module IRAM256 no longer made | Reference only |
| STMBL v5 ([freakontrol/stmbl](https://github.com/freakontrol/stmbl)) | GPLv3 | Active, last commit 2026-10-27. Infineon IKCM30F60GD module. KiCad files, no gerbers | Reference for the power module choice and the two-processor split. Loops at 5 kHz and 20 kHz (`inc/hw/hw.h`). Reads no BiSS |
| TI TIDA-010025 | TI terms, not open source | 2019. F28379D, 200–480 VAC, reinforced isolation | Reference for isolated current sensing |
| TI TIDA-01599 | TI terms | Safe Torque Off building block. TÜV SÜD found it "generally suitable for SIL 3 and PL e/Cat. 3" | Starting point if we ever make a product drive |
| SOES ([OpenEtherCATsociety/SOES](https://github.com/OpenEtherCATsociety/SOES)) | GPLv2 with a linking exception, or commercial | Active, last commit 2026-11-19 | Open EtherCAT slave stack, if we do not use Beckhoff's stack |

**Licence consequence.** GPLv3 allows internal use without conditions (section 2). If we sell a
drive with firmware built from STMBL code, we must publish the whole firmware source (section 6).
So we do not copy STMBL code. We use TI's libraries and our own code. The C2000Ware licence is
not checked yet. Whether GPLv3 limits a board derived from the STMBL KiCad files is not clear:
ask the authors or a lawyer before a product.

**EtherCAT.** TI's EtherCAT example uses the Beckhoff Slave Stack Code. TI cannot ship it; we get
it through membership of the EtherCAT Technology Group (ETG). Membership and a vendor ID are free
for a company. The ETG pages could not be opened directly, so this is not confirmed. Whether
internal R&D use needs a vendor ID is not confirmed.

## Path to a drive we can sell

Only if the R&D drive works well, and the team wants to sell it:

1. A risk assessment of the drive. STO target at least SIL 2 / PL d (DRV-12).
2. Design to EN 61800-5-1 (electrical safety) and EN 61800-3 (EMC, category C2 or C3), and the
   RoHS directive. EMC pre-tests at a lab.
3. Our own power board instead of the evaluation board, with reinforced isolation. Board spacing
   from TI SLUAAR5 (IEC 60664-1 and IEC 61800-5-1), recalculated for our voltages.
4. STO to IEC 61800-5-2, developed under IEC 61508 and EN ISO 13849-1, starting from TI TIDA-01599.
   Certification by a testing body such as TÜV SÜD.
5. Technical file, EU Declaration of Conformity, CE mark. Check whether a drive with STO is a
   safety component under the Machinery Regulation (EU) 2023/1230, and whether it needs a notified
   body.

Cost and time: **to check, ask a test house.** No public source gives them.

## Work packages for the R&D drive

The order matters: each step is tested before the next one starts. No step is estimated yet.

1. **Bench without the motor.** Controller board, encoder board and the RSF encoder. Read BiSS-C
   positions with TI's library. Bring up EtherCAT with LinuxCNC (CiA 402 state machine, CSP mode).
   No high voltage.
2. **Carrier board.** Design it in KiCad: current sensors, isolators, PTC trip, connectors. Order
   five assembled boards from JLCPCB or PCBWay.
3. **Current loop at low voltage.** Power board from an isolated, current-limited DC supply at a
   low bus voltage, a dummy three-phase inductive load first, then the MK21 held in place.
4. **Full voltage, safety circuit in place.** PNOZ s5 and contactors wired and tested before the
   first move at 325 V.
5. **Position loop and tuning.** Angle search, position loop at 8 kHz or more, biquad filters,
   Bode plot sweeps with our own tool, fault stops (DRV-13).
6. **Compare** with the Copley XEC on the same stage: following error, noise at 2 A, Bode plots.

## Decisions Made

- The rule "no drive that we build ourselves" now holds only for the drive we sell with the
  stage. An R&D drive is allowed. See the
  [decision record](../decisions/2026-11-30_self-built-drive-for-r-and-d.md).
- The Copley XEC stays the drive for the compact stage.

## Open Questions

- Do we start the R&D drive now, or after the Copley XEC runs on the stage?
- Can Refaqt join the ETG to get the Beckhoff stack, or do we port SOES?
- Does TI's F28P65x CiA 402 example support CSP mode and distributed clocks?
- Where else can we buy the LAUNCHXL-F28P65X and the EVAL-M1-IM523 before mid-2027? Is the
  TI controlCARD of the F28P65x an alternative? **Answered on 2026-12-01:** yes. The same chip is on
  the TMDSCNCD28P65X controlCARD, which was in stock. Citronics is not a solution. See the
  [log of 2026-12-01](2026-12-01_self-built-drive-controller-supply.md). The EVAL-M1-IM523 is
  still open.
- How large is the braking energy on the bus, and what brake resistor do we need? The board allows
  at most 360 V.
- How well is the MK21 PTC insulated from the winding? Ask MAXWELL.
- Which contactors are rated for 325 V DC and the motor current?

## Not confirmed

- Prices and stock, except where a shop page was opened (see the table). Most come from search
  results.
- The content of TI's F28P65x CiA 402 example, and the C2000Ware licence.
- The ETG membership and vendor ID terms.
- Whether the BOOSTXL-POSMGR 5 V output gives the up to 0.26 A that the RSF head may draw at
  3.6 V (950 mW at most, RSF catalogue). This is our own calculation.
- The loop rates of our firmware. Nothing is measured.

## Next Steps

1. Niels decides whether to start work package 1.
2. If yes: order one TMDSCNCD28P65X controlCARD with the TMDSHSECDOCK docking station (the
   LaunchPad is out of stock, see the [log of 2026-12-01](2026-12-01_self-built-drive-controller-supply.md)),
   one BOOSTXL-POSMGR, and apply for ETG membership.

<details>
<summary>Sources and remarks</summary>

Three research helpers read the makers' documents on 2026-11-30. Their downloads were kept outside
the repository. Main sources:

- Infineon EVAL-M1-IM523 user manual: Table 2 (p. 7) for the 360 V bus limit and the 10.1 A peak
  overcurrent trip; section 3.1 (p. 15) for the filter, rectifier and soft start; Table 6 (p. 26)
  for the 5.5 A rms test.
- TI TMS320F28P650DK data sheet, p. 1 and the Device Information table (p. 4): only DK9, DK7 and
  SK7 parts have EtherCAT.
- TI TIDM-1010 Rev. B (TIDUE73B): supported boards in Table 2-1 (p. 5), BiSS-C up to 10 MHz on
  10 m, CRC, 32-bit test (pp. 3–4, 35–36).
- RSF MC 15 B interface description (doc. no. 10794027) and RSF MC 15 catalogue (pp. 3, 6) in
  `modules/stoq/modules/rsf/docs/datasheets/`.
- TI AMC1306 data sheet (pp. 3, 4, 6, 10), UCC12050, ISO7760, TLV7031 data sheets.
- Pilz PNOZ s5 operating manual 21397-EN-18.
- C2000Ware release notes 26.02.00.00 (CiA 402 example on F28P65x).
- linuxcnc-ethercat CiA 402 page: <https://linuxcnc-ethercat.github.io/linuxcnc-ethercat/cia402.html>.
- STMBL `COPYING` and `inc/hw/hw.h` (`RT_FREQ 5000`, `FRT_FREQ 20000`) in both repositories.
- TI SLUAAR5 (board spacing), TI TIDA-01599 (STO), TÜV SÜD drive testing page.
- JLCPCB help pages on coating, testing and global sourcing (updated 2026-09-09). PCBWay assembly
  and testing pages.

Options that were checked and not chosen:

- STEVAL-IPM05F (ST): too small for DRV-02 (5 A per switch at 80 °C).
- STEVAL-IPM10F (ST): fallback power board. Needs its own rectifier, soft start and 15 V supply.
- EVAL-M3-IM564 (Infineon): too large; one 31 A shunt gives poor resolution at 2 A.
- NUCLEO-G474RE: no sigma-delta filter input, needs an external EtherCAT chip.
- NUCLEO-H723ZG: works, but needs an external EtherCAT chip (LAN9252) and our own BiSS-C code.
- TI AM243x: most powerful, but much more complex firmware.
- Allegro ACS37002 Hall sensor: simpler, but 160 mA rms noise at full bandwidth, 8 % of 2 A.

</details>
