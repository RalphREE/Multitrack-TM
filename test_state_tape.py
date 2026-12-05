import io
import unittest
from contextlib import redirect_stdout

from multitrack_tm import MultiTrackTM, State, formatDelta


def captured(function, *args):
    """Run function and return (its result, what it printed)."""
    out = io.StringIO()
    with redirect_stdout(out):
        result = function(*args)
    return result, out.getvalue()


def additionStart():
    """The q0 part of the Lesson 4.1.1 multitrack addition machine."""
    q0 = State("q0", "got to the rightmost symbol")
    q1 = State("q1", "adds the two symbols (without carry)")
    q0.setNext(["0", "0", "B"], [(q0, ["0", "0", "B"], "SR")])
    q0.setNext(["+", "=", "B"], [(q1, ["+", "=", "B"], "SL")])
    return q0, q1


class StateTests(unittest.TestCase):
    def test_delta_returns_the_move_list(self):
        q0, q1 = additionStart()
        self.assertEqual(q0.delta(["+", "=", "B"]), [(q1, ("+", "=", "B"), "SL")])

    def test_delta_accepts_a_tuple_column(self):
        q0, _ = additionStart()
        self.assertEqual(q0.delta(("0", "0", "B"))[0][2], "SR")

    def test_delta_with_no_move_is_empty(self):
        q0, _ = additionStart()
        self.assertEqual(q0.delta(["1", "1", "1"]), [])


class CheckTransitionsTests(unittest.TestCase):
    def build(self, q, f=(), sigma=("0", "1", "+", "=")):
        return captured(MultiTrackTM, q, list(f), list(sigma))

    def test_valid_machine_prints_nothing(self):
        tm, printed = self.build(list(additionStart()))
        self.assertEqual(printed, "")
        self.assertTrue(captured(tm.checkTransitions)[0])

    def test_symbol_not_in_sigma(self):
        q0 = State("q0")
        q0.setNext(["0", "2", "B"], [(q0, ["0", "2", "B"], "SR")])
        _, printed = self.build([q0])
        self.assertEqual(
            printed,
            "Error: δ(q0, [0, 2, B]) = (q0, [0, 2, B], SR) - '2' is not in sigma\n",
        )

    def test_bad_move_and_track_count(self):
        q0 = State("q0")
        q0.setNext(["0", "0"], [(q0, ["0", "0"], "R")])
        _, printed = self.build([q0])
        self.assertIn("needs 3 track symbols", printed)
        self.assertIn("'R' is not a move", printed)

    def test_next_state_and_final_state_must_be_in_q(self):
        q0, _ = additionStart()            # q1 is left out of q
        tm, printed = self.build([q0], f=["qf"])
        self.assertIn("q1 is not in q", printed)
        self.assertIn("final state qf is not in q", printed)
        self.assertFalse(captured(tm.checkTransitions)[0])


class TapeTests(unittest.TestCase):
    def setUp(self):
        self.tm, _ = captured(MultiTrackTM, list(additionStart()), [], ["0", "1", "+", "="])

    def test_load_tape_pads_two_blanks_each_end(self):
        self.tm.loadTape(["10", "01", "BB"])
        blank = ("B", "B", "B")
        self.assertEqual(
            self.tm.tape,
            [blank, blank, ("1", "0", "B"), ("0", "1", "B"), blank, blank],
        )
        self.assertEqual(self.tm.head, 2)
        self.assertIs(self.tm.tapeHead, self.tm.q[0])

    def test_show_tape_stacks_tracks_with_head_marker(self):
        self.tm.loadTape(["10", "01", "BB"])
        _, printed = captured(self.tm.showTape)
        self.assertEqual(
            printed,
            "Track 1:  B  B  1  0  B  B\n"
            "Track 2:  B  B  0  1  B  B\n"
            "Track 3:  B  B  B  B  B  B\n"
            "                ^ q0\n",
        )

    def test_show_tape_lines_up_with_ten_or_more_tracks(self):
        tm, _ = captured(MultiTrackTM, [State("q0")], [], ["1"], 10)
        tm.loadTape(["1"] * 10)
        _, printed = captured(tm.showTape)
        lines = printed.splitlines()
        firstInput = {line.index("1", len("Track 10:")) for line in lines[:10]}
        self.assertEqual(len(firstInput), 1)                 # same column on every track
        self.assertEqual(lines[10].index("^"), firstInput.pop())

    def test_show_transitions_matches_module_layout(self):
        _, printed = captured(self.tm.showTransitions)
        self.assertEqual(
            printed,
            "Purpose:\n"
            "q0 (start state) – got to the rightmost symbol\n"
            "q1 – adds the two symbols (without carry)\n"
            "\n"
            "q0 (start state) – got to the rightmost symbol\n"
            + formatDelta("q0", ["0", "0", "B"], "q0", ["0", "0", "B"], "SR") + "\n"
            + formatDelta("q0", ["+", "=", "B"], "q1", ["+", "=", "B"], "SL") + "\n",
        )


if __name__ == "__main__":
    unittest.main()
