"""Two checks based on the modules' multitrack example: 1011 + 0110 = 10001.

Run from the project folder:
    python -m unittest
"""

import io
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from main import loadMachine

PROJECT = Path(__file__).resolve().parent.parent
ADDITION = PROJECT / "machines" / "addition.txt"
MODULE_INPUT = "B1011+|+0110=|BBBBBB"   # 11 + 6, as written in the module


class AdditionTests(unittest.TestCase):
    def test_main_program_adds_the_module_example(self):
        # Run main.py the way a person would: type the input, answer "n" to showing steps.
        result = subprocess.run(
            [sys.executable, "main.py", str(ADDITION)],
            cwd=PROJECT,
            input=MODULE_INPUT + "\nn\n",
            capture_output=True,
            encoding="utf-8",
            timeout=10,
        )

        self.assertIn("Reached final state qf - ACCEPTED", result.stdout)
        self.assertIn("Track 3:  B  B  1  0  0  0  1  B  B  B", result.stdout)

    def test_machine_writes_the_sum_on_track_3(self):
        # Build the machine from the file, then run it directly.
        tm = loadMachine(ADDITION)
        with redirect_stdout(io.StringIO()):     # keep the test output quiet
            accepted = tm.deltaHat(MODULE_INPUT)

        track3 = "".join(column[2] for column in tm.tape).strip("B")
        self.assertTrue(accepted)
        self.assertEqual(tm.tapeHead.name, "qf")
        self.assertEqual(track3, "10001")         # 11 + 6 = 17 = 10001 in binary


if __name__ == "__main__":
    unittest.main()
