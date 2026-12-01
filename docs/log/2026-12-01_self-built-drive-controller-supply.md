# 2026-12-01 — Self-built drive: another source for the controller chip, and Citronics

**Role(s):** engineering, hardware, purchasing

## Goal

The [feasibility study of 2026-11-30](2026-11-30_self-built-drive-feasibility.md) chose the TI
LAUNCHXL-F28P65X controller board. DigiKey had it out of stock until mid-2027. Niels Bosmans asked
two questions:

1. Can we replace the chip that is only available in June 2027 with another one?
2. Is citronics.eu a solution for the chip?

## Short answer

1. **We do not need another chip. Only the LaunchPad board is missing, not the chip.** TI sells
   the same chip (TMS320F28P650DK9) on a second board, the **TMDSCNCD28P65X controlCARD**. DigiKey
   Belgium had it in stock. It has the same two-port EtherCAT slave controller. It needs a docking
   station, the TMDSHSECDOCK, and a few wires to the BiSS-C encoder board. Our firmware and the TI
   libraries stay the same. The cost is higher: about € 270 for the two boards instead of € 52.
   The chip alone is also in stock, for a board of our own later.
2. **No.** Citronics (Brussels) makes Linux computers from old smartphone mainboards. Such a
   computer is not a motor control chip. It has no motor PWM outputs, no inputs for the isolated
   current sensors and no EtherCAT slave controller, and Linux does not run a 20 kHz current loop.
   At most it could do the job of a Raspberry Pi in our system: setup scripts and logging. A PC
   does that job better today.

## Work Done

### Question 1: the controller chip

The chip itself is not the problem. The TI data sheet lists the TMS320F28P650DK9 as the part with
two CPUs and EtherCAT (Device Information table, p. 4). Distributors list it in stock. Only the
LaunchPad board is short. The options, best first:

| Option | What changes | Price and stock seen | Source | Verdict |
| --- | --- | --- | --- | --- |
| **Same chip on the TMDSCNCD28P65X controlCARD**, with the TMDSHSECDOCK docking station | Nothing in the firmware. The BOOSTXL-POSMGR encoder board connects by wires instead of plugging in | controlCARD: about € 197 to € 204 without VAT, 6 in stock (DigiKey Belgium, 2026-12-01). Docking station: USD 66 (DigiKey, search result only) | [TI controlCARD page](https://www.ti.com/tool/TMDSCNCD28P65X): "2-Port EtherCAT Slave Controller", needs "a 180-pin docking station TMDSHSECDOCK". [DigiKey BE](https://www.digikey.be/en/products/detail/texas-instruments/TMDSCNCD28P65X/21298349) | **Recommended for work package 1** |
| Same chip on our own carrier board (F28P650DK9ZEJR, 256-ball BGA) | We design the processor part of the board too: EtherCAT ports, clock, supply. JLCPCB or PCBWay must place a BGA | About USD 22 each, 799 to 907 in stock at DigiKey. TME: 0 in stock (search results, 2026-12-01) | [DigiKey](https://www.digikey.com/en/products/detail/texas-instruments/F28P650DK9ZEJR/22676971). The controlCARD design files are in C2000Ware (`boards\controlCARDs\TMDSCNCD28P65X`) | Later, once the firmware works on the controlCARD |
| Sister chips F28P650DK7 or F28P650SK7 | Also have EtherCAT (Device Information table). DK7 has no lockstep; SK7 has one CPU | Not checked | F28P65x data sheet, p. 4 | Only useful on our own board. No ready board found |
| Other chip: TI F28388D on the TMDSCNCD28388D controlCARD | Also has EtherCAT, with its own Arm core for it. Firmware must be ported. TI's BiSS-C guide (TIDM-1010 Rev. B) does not list it | Not checked | [TI forum thread comparing F28P650 and F28388D](https://e2echina.ti.com/support/microcontrollers/c2000/f/c2000-microcontrollers-forum/1043870/tms320f28p650dk-performance-comparison-of-f28p650-and-f28388d-in-ethercat-applications) | Only if the F28P65x boards disappear. BiSS-C support not confirmed |
| Other family: STM32H7 with a LAN9252 EtherCAT chip | Separate EtherCAT chip, our own BiSS-C code | See the study | See the study | More work, as in the study |

The LaunchPad itself: TI.com shows "Out of stock", and Mouser lists it as "not currently
available" (search results, 2026-12-01). DigiKey now gives an estimated restock date in 2028. This
looks like a data error, but it confirms that we should not wait for it.

**How the encoder board connects to the controlCARD.** TI's BiSS-C reference design describes
this route: "a controlCARD with wires to the BOOSTXL_POSMGR" through the TMDSHSECDOCK (TIDUE73B,
note to Table 2-1, and section 3.3.1). Table 3-5 lists the dock pins only for the F28P551x. For the
F28P65x we must find the same signals (MA clock, SLO data, TxEN, power enable) on the dock
ourselves, from the controlCARD pin map. About five wires.

### Question 2: Citronics

What citronics.eu is, from its own site (read on 2026-12-01):

- A Brussels company (shop operated by Swarn SRL) that turns retired smartphone mainboards into
  small industrial computers, the "Circular System-on-Module" (CiSoM).
- It sells one product online: the **Limeboard**, a CiSoM on a prototyping carrier board with
  Ubuntu Linux, € 175 without VAT ([shop](https://shop.citronics.eu)).
- The specifications are on a wiki that needs a login. An earlier development kit used the
  Fairphone 2 mainboard with a Qualcomm Snapdragon 801 processor
  ([CNX Software, 2025](https://www.cnx-software.com/2025/03/02/citronics-built-a-router-based-on-the-fairphone-2-mainboard/)).
  The processor of the current Limeboard is not confirmed.

Why it does not replace the F28P65x:

| Need in the drive | F28P65x | Citronics CiSoM |
| --- | --- | --- |
| Motor PWM for the power board | Yes, high-resolution PWM | No motor PWM documented |
| Inputs for the isolated current sensors (sigma-delta) | 16 inputs | No |
| EtherCAT slave controller (DRV-07) | Built in | No |
| Hard real-time loops at 20 kHz and 8 kHz | Yes, no operating system | No: a smartphone processor running Linux |
| BiSS-C encoder reading (DRV-08) | TI library | No |

Where it could fit: as a small Linux computer for setup scripts and measurement logging, the role
the study gave to a Raspberry Pi. Its use as the LinuxCNC EtherCAT master is not documented. For
now a PC does that job.

## Decisions Made

- No decision. The recommendation is: use the TMDSCNCD28P65X controlCARD with the TMDSHSECDOCK for
  work package 1, if Niels starts it.

## Open Questions

- Which dock pins carry the F28P65x signals that the BOOSTXL-POSMGR needs? Check the controlCARD
  pin map in C2000Ware.
- Does TI sell the controlCARD and the dock as one kit, and at what price?
- The EtherCAT RJ45 ports: on the controlCARD itself or on the dock? The TI page names a two-port
  EtherCAT slave controller on the controlCARD. Check the controlCARD user guide before ordering.

## Not confirmed

- Prices and stock come from DigiKey pages through a summary and from search results. Check them
  in the shop before ordering.
- The TI forum threads about the LaunchPad shortage could not be opened (HTTP 403). So we have no
  statement from TI about when it returns.
- The processor of the current Citronics Limeboard.

<details>
<summary>Sources</summary>

- TI TMS320F28P650DK data sheet, Device Information table (p. 4).
- TI TMDSCNCD28P65X tool page: <https://www.ti.com/tool/TMDSCNCD28P65X>, read 2026-12-01.
- TI TIDUE73B (TIDM-1010 Rev. B, February 2026): Table 2-1 and its notes, section 3.3.1, Tables 3-4
  and 3-5.
- DigiKey Belgium TMDSCNCD28P65X page, 2026-12-01. DigiKey search results for TMDSHSECDOCK and
  F28P650DK9ZEJR. TME search results for F28P650DK9ZEJ.
- Mouser and TI.com LaunchPad pages (search results only).
- citronics.eu home and technology pages, shop.citronics.eu, read 2026-12-01.
- CNX Software article on the Citronics Fairphone 2 kit, 2025-03-02.

</details>
