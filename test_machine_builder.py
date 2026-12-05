import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from main import loadMachine, parseMachine
from multitrack_tm import MultiTrackTM, State


MACHINE = """# A two-track machine
tracks: 2
sigma: 0, 1
blank: _
final: qf, qdone

Purpose:
qextra – a state with no rules
q0 (start state) - writes a one # inline comment

d(q0, [0, _]) = (q1, [1, _], SR)
δ(q1, [_, _]) = (qf, [0, _], S)
"""


class MachineBuilderTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "machine.txt"

    def test_parses_the_project_addition_file(self):
        path = Path(__file__).with_name("machines") / "addition.txt"
        header, purposes, start, rules = parseMachine(path)

        self.assertEqual(header, {
            "tracks": 3, "sigma": ("0", "1", "+", "="), "blank": "B", "final": ("qf",),
        })
        self.assertEqual(start, "q0")
        self.assertEqual(list(purposes), ["q0", "q1", "q2"])
        self.assertEqual(len(rules), 16)
        self.assertIn(("q0", ("B", "+", "B"), "q0", ("B", "+", "B"), "SR"), rules)
        self.assertEqual(rules[-1], ("q2", ("B", "+", "B"), "qf", ("B", "+", "1"), "SR"))

    def test_parses_both_notations_and_ignores_comments(self):
        self.path.write_text(MACHINE, encoding="utf-8-sig")
        header, purposes, start, rules = parseMachine(self.path)

        self.assertEqual(header["final"], ("qf", "qdone"))
        self.assertEqual(header["blank"], "_")
        self.assertEqual(start, "q0")
        self.assertEqual(purposes, {"qextra": "a state with no rules", "q0": "writes a one"})
        self.assertEqual(rules, [
            ("q0", ("0", "_"), "q1", ("1", "_"), "SR"),
            ("q1", ("_", "_"), "qf", ("0", "_"), "S"),
        ])

    def test_accepts_a_repeated_purpose_above_its_rules(self):
        repeated = MACHINE.replace("\nd(q0", "\nq0 (start state) – writes a one\nd(q0")
        self.path.write_text(MACHINE, encoding="utf-8")
        expected = parseMachine(self.path)
        self.path.write_text(repeated, encoding="utf-8")

        self.assertEqual(parseMachine(self.path), expected)

    def test_builds_states_in_start_order_and_links_rules(self):
        self.path.write_text(MACHINE, encoding="utf-8")
        with patch.object(State, "setNext", autospec=True) as setNext:
            with patch.object(MultiTrackTM, "checkTransitions", return_value=True):
                tm = loadMachine(self.path)

        self.assertEqual(tm.q[0].name, "q0")
        self.assertEqual(tm.q[0].purpose, "writes a one")
        self.assertEqual({state.name for state in tm.q}, {"q0", "q1", "qextra", "qf", "qdone"})
        self.assertEqual(tm.f, ["qf", "qdone"])
        self.assertEqual((tm.tracks, tm.sigma, tm.blank), (2, ["0", "1"], "_"))

        first, second = [call.args for call in setNext.call_args_list]
        self.assertEqual(first[0].name, "q0")
        self.assertEqual(first[1], ("0", "_"))
        self.assertEqual(first[2], [(second[0], ("1", "_"), "SR")])
        self.assertEqual(second[0].name, "q1")
        self.assertEqual(second[1], ("_", "_"))
        [(target, write, move)] = second[2]
        self.assertEqual((target.name, write, move), ("qf", ("0", "_"), "S"))

    def test_rejects_invalid_machine_files(self):
        cases = [
            (MACHINE.replace("tracks: 2", "tracks: 0"), "Track count"),
            (MACHINE.replace("blank: _", ""), "Missing header fields: blank"),
            (MACHINE.replace("sigma: 0, 1", "sigma: 0, 1\nsigma: 0, 1"), "Duplicate 'sigma'"),
            (MACHINE.replace(" (start state)", ""), "Mark one state"),
            (MACHINE.replace("qextra –", "qextra (start state) –"), "More than one start state"),
            (MACHINE + "q0 (start state) - a different purpose\n", ":13: Conflicting purpose"),
            (MACHINE + "q0 - writes a one\n", ":13: Conflicting purpose"),
            (MACHINE.replace("[0, _]", "[0]", 1), ":11: Expected 2 symbols"),
            (MACHINE.replace("[1, _]", "[2, _]", 1), ":11: Unknown tape symbol '2'"),
            (MACHINE.replace(", SR)", ", R)"), ":11: Invalid move 'R'"),
            (MACHINE.replace(", SR)", ", SR"), ":11: Expected a Purpose line or a δ rule"),
            (MACHINE + "δ(q0, [0, _]) = (qf, [0, _], S)\n", ":13: Duplicate δ rule"),
        ]
        for source, message in cases:
            with self.subTest(message=message):
                self.path.write_text(source, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, message):
                    parseMachine(self.path)


if __name__ == "__main__":
    unittest.main()
