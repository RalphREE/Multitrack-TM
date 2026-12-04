import unittest
from unittest.mock import patch

from multitrack_tm import MultiTrackTM, State


class InputParserTests(unittest.TestCase):
    def setUp(self):
        # Transition validation is independent of the input parser.
        transitionCheck = patch.object(MultiTrackTM, "checkTransitions", return_value=True)
        transitionCheck.start()
        self.addCleanup(transitionCheck.stop)
        self.tm = MultiTrackTM([State("q0")], [], sigma=["0", "1", "+", "="])

    def test_splits_tracks_in_order(self):
        self.assertEqual(
            self.tm._parseInput("B1011+|+0110=|BBBBBB"),
            ["B1011+", "+0110=", "BBBBBB"],
        )

    def test_rejects_wrong_count_with_equal_lengths(self):
        tm = MultiTrackTM([State("q0")], [], tracks=2)
        with self.assertRaisesRegex(ValueError, "Expected 2 tracks, got 3"):
            tm.deltaHat("0|1|B")

    def test_rejects_unequal_lengths_with_correct_count(self):
        with self.assertRaisesRegex(ValueError, "All tracks must have the same length"):
            self.tm.deltaHat("01|10|B")

    def test_rejects_invalid_symbol_with_valid_track_shape(self):
        with self.assertRaisesRegex(ValueError, "Invalid symbol '2' on track 1"):
            self.tm.deltaHat("B1021+|+0110=|BBBBBB")

    def test_trims_whitespace_around_tracks(self):
        self.assertEqual(
            self.tm._parseInput("B1011+ | +0110= | BBBBBB"),
            ["B1011+", "+0110=", "BBBBBB"],
        )

    def test_accepts_empty_single_track(self):
        tm = MultiTrackTM([State("q0")], [], tracks=1)
        self.assertEqual(tm._parseInput(""), [""])
