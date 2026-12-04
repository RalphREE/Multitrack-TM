import unittest
from io import StringIO
from unittest.mock import Mock, patch

from multitrack_tm import MultiTrackTM, State


class RunEngineTests(unittest.TestCase):
    def setUp(self):
        with patch.object(MultiTrackTM, "checkTransitions", return_value=True):
            self.tm = MultiTrackTM([State("q0"), State("qf")], ["qf"], tracks=2, blank="_")
        self.start, self.final = self.tm.q
        # Start at the edge of a one-column tape so a single shift tests growth.
        self.tm.loadTape = Mock()
        self.tm.tape = [("0", "1")]
        self.tm.head = 0
        self.tm.tapeHead = self.start
        self.start.delta = Mock()
        self.tm.showTape = Mock()
        self.output = StringIO()
        capture = patch("sys.stdout", self.output)
        capture.start()
        self.addCleanup(capture.stop)

    def test_shift_left_grows_tape_and_traces_updated_configuration(self):
        self.start.delta.return_value = [(self.final, ("1", "0"), "SL")]
        self.tm.showTape.side_effect = lambda: print(self.tm.tape[self.tm.head], self.tm.tapeHead.name)

        self.assertTrue(self.tm.deltaHat("0 | 1", show=True, maxSteps=1))

        self.tm.loadTape.assert_called_once_with(["0", "1"])
        self.start.delta.assert_called_once_with(("0", "1"))
        self.assertEqual(self.tm.tape, [("_", "_"), ("1", "0")])
        self.assertEqual(self.tm.head, 0)
        self.assertEqual(self.output.getvalue().splitlines(), [
            "Step 1: δ(q0, [0, 1]) = (qf, [1, 0], SL)",
            "('_', '_') qf",
            "Reached final state qf - ACCEPTED",
        ])

    def test_shift_right_reads_new_blank_and_moves_back_inside_tape(self):
        self.start.delta.side_effect = [
            [(self.start, ("1", "0"), "SR")],
            [(self.final, ("1", "1"), "SL")],
        ]
        self.assertTrue(self.tm.deltaHat("0|1", maxSteps=2))
        self.start.delta.assert_called_with(("_", "_"))
        self.assertEqual(self.tm.tape, [("1", "0"), ("1", "1")])
        self.assertEqual(self.tm.head, 0)
        self.tm.showTape.assert_not_called()
        self.assertEqual(self.output.getvalue().strip(), "Reached final state qf - ACCEPTED")

    def test_missing_move_rejects_without_changing_configuration(self):
        self.start.delta.return_value = []
        self.assertFalse(self.tm.deltaHat("0|1"))
        self.assertEqual(self.tm.tape, [("0", "1")])
        self.assertEqual(self.tm.head, 0)
        self.assertIs(self.tm.tapeHead, self.start)
        self.assertEqual(self.output.getvalue().strip(), "No move for δ(q0, [0, 1]) - REJECTED")

    def test_stay_loop_stops_after_exactly_the_allowed_steps(self):
        self.start.delta.return_value = [(self.start, ("0", "1"), "S")]
        self.assertFalse(self.tm.deltaHat("0|1", maxSteps=3))
        self.assertEqual(self.start.delta.call_count, 3)
        self.assertEqual(self.tm.head, 0)
        self.assertEqual(self.tm.tape, [("0", "1")])
        self.assertEqual(self.output.getvalue().strip(), "Step limit reached (3) - REJECTED")

    def test_zero_steps_rejects_before_looking_up_a_move(self):
        self.assertFalse(self.tm.deltaHat("0|1", maxSteps=0))
        self.start.delta.assert_not_called()

    def test_final_start_state_accepts_with_zero_steps(self):
        self.tm.f = [self.start.name]
        self.assertTrue(self.tm.deltaHat("0|1", maxSteps=0))
        self.start.delta.assert_not_called()
