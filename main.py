"""Driver: build a MultiTrackTM from a machine file and run it on input.

Usage:
    python main.py machines/addition.txt

Machine file format (one item per line, '#' starts a comment):
    tracks: 3
    sigma: 0,1,+,=
    blank: B
    final: qf
    q0 [0,0,B] -> q0 [0,0,B] SR

The first state named in a transition line is the start state.
"""

import sys

from multitrack_tm import MultiTrackTM, State


def loadMachine(path):
    """Read a machine file and return a MultiTrackTM.

    Steps: read the header lines (tracks, sigma, blank, final), create one State
    per state name, call setNext for every transition line, then build the TM.
    """
    # Owner: Partner
    # TODO
    raise NotImplementedError


def main():
    # Owner: Partner
    if len(sys.argv) != 2:
        print("Usage: python main.py <machine file>")
        return
    tm = loadMachine(sys.argv[1])
    # TODO: loop: ask for input (tracks joined by '|'), ask whether to show steps,
    #       call tm.deltaHat(...) and print ACCEPTED / REJECTED and the final tape.


if __name__ == "__main__":
    main()
