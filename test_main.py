import subprocess
import sys
import unittest
from pathlib import Path


class MainTests(unittest.TestCase):
    def test_cli_runs_addition_with_and_without_a_trace(self):
        result = subprocess.run(
            [sys.executable, "-B", "main.py", "machines/addition.txt"],
            cwd=Path(__file__).resolve().parent,
            input="1\nn\nB1011+|+0110=|BBBBBB\nyes\nB0+|+0=|BBB\n\n",
            capture_output=True,
            encoding="utf-8",
            timeout=10,
            check=True,
        )

        self.assertIn("Purpose:", result.stdout)
        self.assertIn("Invalid input: Expected 3 tracks, got 1.", result.stdout)
        self.assertEqual(result.stdout.count("ACCEPTED"), 2)
        self.assertEqual(result.stdout.count("Step 1:"), 1)
        _, firstTape, secondTape = result.stdout.split("Final tape:")
        self.assertIn("Track 3:  B  B  1  0  0  0  1  B  B  B", firstTape)
        self.assertIn("Track 3:  B  B  0  0  B  B  B", secondTape)
