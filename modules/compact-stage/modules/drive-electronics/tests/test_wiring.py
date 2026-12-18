# SPDX-License-Identifier: GPL-3.0-or-later
"""Checks the cable files against pin tables typed in again from the makers' documents.

The expected tables below are written from the documents, not copied from the YAML files, so a
typing error in one of them shows up as a failure. Run from the repository root:

    python -m unittest discover -s modules/compact-stage/modules/drive-electronics/tests -v
"""

import unittest
from pathlib import Path

import yaml

MODULE = Path(__file__).resolve().parents[1]
CABLES = MODULE / "manufacturing" / "cables"
CABINET = MODULE / "manufacturing" / "cabinet"


def links(path: Path) -> set[tuple[str, str, str, str]]:
    """Every wire as (left connector, left pin, right connector, right pin)."""
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    cables = data.get("cables", {})
    result = set()
    for conn_set in data["connections"]:
        names = [next(iter(item)) if isinstance(item, dict) else item for item in conn_set]
        index = next(i for i, name in enumerate(names) if name in cables)
        left, right = conn_set[index - 1], conn_set[index + 1]
        if not (isinstance(left, dict) and isinstance(right, dict)):
            continue  # a simple connector such as a shield clamp
        (lname, lpins), = left.items()
        (rname, rpins), = right.items()
        for lp, rp in zip(lpins, rpins):
            result.add((lname, str(lp), rname, str(rp)))
    return result


class FeedbackCable(unittest.TestCase):
    def test_rsf_plug_to_cn7(self):
        # RSF MC 15 catalogue, page 03, BiSS/Cu, 15-pin D-sub:
        #   UP 4, sensor UP 12, 0 V 2, sensor 0 V 10, SLO+ 5, SLO- 13, MA+ 8, MA- 15.
        # Inovance SV680N-INT User Guide EN B00, CN7, p. 128:
        #   DATA+ 5, DATA- 10, CLK+ 14, CLK- 15, +5 V 8, GND 9.
        rsf = {"MA+": 8, "MA-": 15, "SLO+": 5, "SLO-": 13, "UP": 4, "SUP": 12, "0V": 2, "S0V": 10}
        cn7 = {"MA+": 14, "MA-": 15, "SLO+": 5, "SLO-": 10, "UP": 8, "SUP": 8, "0V": 9, "S0V": 9}
        expected = {("X4", str(rsf[s]), "X5", str(cn7[s])) for s in rsf}
        expected.add(("X4", "Hood", "X5", "Housing"))
        self.assertEqual(links(CABLES / "feedback-cable.yml"), expected)


class LamotionAdapter(unittest.TestCase):
    def test_lamotion_plug_to_rsf_layout(self):
        # LAMOTION ABS data sheet V1.44, page 06, "-M" layout of the D-sub male plug:
        #   5 V 4 and 5, 0 V 8 and 9, MA+ 2, MA- 3, SLO+ 6, SLO- 7.
        # The other end copies the RSF layout (see the test above).
        expected = {
            ("X6", "2", "X7", "8"), ("X6", "3", "X7", "15"),
            ("X6", "6", "X7", "5"), ("X6", "7", "X7", "13"),
            ("X6", "4", "X7", "4"), ("X6", "5", "X7", "12"),
            ("X6", "8", "X7", "2"), ("X6", "9", "X7", "10"),
            ("X6", "Hood", "X7", "Hood"),
        }
        self.assertEqual(links(CABLES / "lamotion-adapter.yml"), expected)


class MotorCable(unittest.TestCase):
    def test_mk21_plug_to_drive(self):
        # Saho Robot MK21 wiring sheet, 2025-12-16: A1 U, A2 V, A3 W, A4 PE, 1 and 2 thermal switch.
        # Inovance User Guide p. 92 (U V W PE) and p. 132 (CN8: 1 PTC, 2 COM-).
        expected = {
            ("X1", "A1", "X2", "U"), ("X1", "A2", "X2", "V"),
            ("X1", "A3", "X2", "W"), ("X1", "A4", "X2", "PE"),
            ("X1", "1", "X3", "1"), ("X1", "2", "X3", "2"),
        }
        self.assertEqual(links(CABLES / "motor-cable.yml"), expected)


class Cabinet(unittest.TestCase):
    """The safety structure of the cabinet, for each of the three drive places."""

    DRIVES = ("1", "2", "3")

    def setUp(self):
        self.links = links(CABINET / "cabinet.yml")

    def test_main_circuit_goes_through_the_contactor(self):
        for n in self.DRIVES:
            self.assertIn((f"K1{n}", "2/T1", f"A1{n}", "L1"), self.links)
            self.assertIn((f"K1{n}", "4/T2", f"A1{n}", "L2"), self.links)

    def test_control_power_does_not_go_through_the_contactor(self):
        for n in self.DRIVES:
            self.assertIn((f"Z1{n}", "L'", f"A1{n}", "L1C"), self.links)
            self.assertIn((f"Z1{n}", "N'", f"A1{n}", "L2C"), self.links)

    def test_each_drive_has_its_own_fuse_and_filter(self):
        # One filter per drive: a shared filter is for three-phase supplies only (p. 1533).
        for n in self.DRIVES:
            self.assertIn((f"F1{n}", "2", f"Z1{n}", "L"), self.links)
            self.assertIn((f"F1{n}", "4", f"Z1{n}", "N"), self.links)

    def test_the_24_v_supply_has_its_own_fuse(self):
        # The inlet has a switch but no fuse (decision of 2026-12-14), so G1 needs its own.
        for link in [("X1", "L", "F2", "1"), ("X1", "N", "F2", "3"),
                     ("F2", "2", "G1", "L"), ("F2", "4", "G1", "N")]:
            self.assertIn(link, self.links)

    def test_every_branch_from_the_distribution_terminals_is_fused(self):
        # Both poles: a Schuko plug can go in either way round, so N can be live.
        targets = {(b, bp) for a, ap, b, bp in self.links if a == "X1"}
        expected = {("F2", "1"), ("F2", "3")} | {
            (f"F1{n}", p) for n in self.DRIVES for p in ("1", "3")}
        self.assertEqual(targets, expected)

    def test_sto_inputs_get_24_v_only_from_the_safety_relay(self):
        # CN6, User Guide p. 126: 1 COM-, 2 internal 24 V, 3 STO1, 4 STO2.
        for n in self.DRIVES:
            cn6 = f"A1{n}-CN6"
            self.assertIn(("K2", "14", cn6, "3"), self.links)
            self.assertIn(("K2", "24", cn6, "4"), self.links)
            feeds = {(a, ap) for a, ap, b, bp in self.links if b == cn6 and bp in ("3", "4")}
            self.assertEqual(feeds, {("K2", "14"), ("K2", "24")}, f"{cn6}: STO fed from elsewhere")
            used = {bp for a, ap, b, bp in self.links if b == cn6} | {
                ap for a, ap, b, bp in self.links if a == cn6
            }
            self.assertNotIn("2", used, f"{cn6}: the drive's own 24 V must not be used")

    def test_emergency_stop_breaks_both_relay_channels(self):
        self.assertIn(("K2", "S11", "S1", "11"), self.links)
        self.assertIn(("S1", "12", "K2", "S12"), self.links)
        self.assertIn(("K2", "S21", "S1", "21"), self.links)
        self.assertIn(("S1", "22", "K2", "S22"), self.links)

    def test_contactor_coils_hang_on_a_safety_contact(self):
        for n in self.DRIVES:
            self.assertIn(("K2", "34", f"K1{n}", "A1"), self.links)

    def test_reset_loop_runs_through_every_mirror_contact(self):
        loop = [("K2", "S33", "S2", "13"), ("S2", "14", "K11", "21"), ("K11", "22", "K12", "21"),
                ("K12", "22", "K13", "21"), ("K13", "22", "K2", "S34")]
        for link in loop:
            self.assertIn(link, self.links)

    def test_every_drive_is_reached_through_the_one_usb_port(self):
        # CN5: a USB hub with its own power supply when the PC has too few ports (p. 125).
        self.assertIn(("X3", "inside", "A2", "UP"), self.links)
        self.assertIn(("X2", "+24V", "A2", "+24V"), self.links)
        for n in self.DRIVES:
            self.assertIn(("A2", f"DN{n}", f"A1{n}-CN5", "USB"), self.links)

    def test_drives_and_filters_are_earthed(self):
        for n in self.DRIVES:
            self.assertIn((f"A1{n}", "PE", "PE", f"A1{n}"), self.links)
            self.assertIn((f"Z1{n}", "PE", "PE", f"Z1{n}"), self.links)
        self.assertIn(("X0", "PE", "PE", "mains"), self.links)


if __name__ == "__main__":
    unittest.main()
