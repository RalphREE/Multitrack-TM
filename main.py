"""Driver: build a MultiTrackTM from a machine file and run it on input.

Usage:
    python main.py machines/addition.txt

Machine files are written in the same notation as the modules, so a problem
from the slides (or the defense) can be typed in as it is written:

    tracks: 3
    sigma: 0,1,+,=
    blank: B
    final: qf

    Purpose:
    q0 (start state) – got to the rightmost symbol
    q1 – adds the two symbols (without carry)

    δ(q0, [0, 0, B]) = (q0, [0, 0, B], SR)

'#' starts a comment. 'd(' is accepted in place of 'δ(' and '-' in place of '–'
so a line can be typed on any keyboard. The state marked (start state) is q[0].
"""

import sys

from multitrack_tm import MultiTrackTM, State


def loadMachine(path):
    """Read a machine file and return a MultiTrackTM.

    Steps: open with encoding='utf-8' (the file has δ and –), read the header
    lines (tracks, sigma, blank, final), read the Purpose lines into
    State(name, purpose), call setNext for every δ line, then build the TM.
    """
    # Owner: John
    # TODO
    raise NotImplementedError


def main():
    # Owner: John
    sys.stdout.reconfigure(encoding="utf-8")   # Windows console cannot print δ otherwise
    if len(sys.argv) != 2:
        print("Usage: python main.py <machine file>")
        return
    tm = loadMachine(sys.argv[1])
    # TODO: tm.showTransitions() first, so the machine prints like the slides.
    # TODO: loop: ask for input (tracks joined by '|'), ask whether to show steps,
    #       call tm.deltaHat(...) and print ACCEPTED / REJECTED and the final tape.


if __name__ == "__main__":
    main()
