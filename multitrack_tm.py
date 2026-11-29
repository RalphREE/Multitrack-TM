"""CMSC 141 Final Project - XI. Multitrack TM

Classes only. Running a machine on input happens outside the classes (main.py).

Transition form (Lesson 4.1, Multiple Tracks):
    delta(q, [X1, ..., Xk]) = (p, [Y1, ..., Yk], SD)
One head reads the whole column of k track symbols at once and shifts
all tracks together: SL (shift left), SR (shift right) or S (stay).
"""

from copy import deepcopy

MOVES = ("SL", "SR", "S")


class State:
    """A state and its row of the transition table."""

    def __init__(self, name):
        # Owner: Ralph
        self.name = name
        # {(X1, ..., Xk): [(nextState, (Y1, ..., Yk), move)]}
        self.next = {}

    def setNext(self, symbols, moves):
        """Set the move(s) for reading the column `symbols`.

        symbols: list/tuple of k track symbols, e.g. ['0', '1', 'B']
        moves:   list of (State, [Y1, ..., Yk], 'SL' | 'SR' | 'S')
        """
        # Owner: Ralph
        # TODO: store under tuple(symbols); store the written column as a tuple too
        raise NotImplementedError

    def delta(self, symbols):
        """Return the list of moves for this column, or [] if there is none.

        Returns a list so NTM-style machines can reuse this class.
        """
        # Owner: Ralph
        # TODO
        raise NotImplementedError

    def __repr__(self):
        return f"State({self.name!r})"


class MultiTrackTM:
    """Deterministic TM whose tape has k tracks read by a single head."""

    def __init__(self, q, f, sigma=None, tracks=3, blank="B"):
        """
        q:      list of State; q[0] is the start state
        f:      list of names of final states
        sigma:  list of tape symbols (default ['0', '1']); blank is added on top
        tracks: number of tracks k
        """
        # Owner: Ralph
        self.q = deepcopy(q)
        self.f = list(f)
        self.sigma = list(sigma) if sigma is not None else ["0", "1"]
        self.tracks = tracks
        self.blank = blank
        self.tape = []         # list of k-tuples, one per cell
        self.head = 0          # index of the cell under the head
        self.tapeHead = None   # current State (spec names it tapeHead)
        # TODO: call self.checkTransitions()

    def checkTransitions(self):
        """Print an error for every transition that is not valid:
        wrong column length, symbol not in sigma + blank, move not in MOVES,
        or next state not in q. Return True if all are valid."""
        # Owner: Ralph
        # TODO
        raise NotImplementedError

    def loadTape(self, trackStrings):
        """Put the input on the tape.

        trackStrings: k strings of equal length, one per track.
        Builds one k-tuple per cell, pads two blank cells on each end,
        puts the head on the first input cell and tapeHead on q[0].
        """
        # Owner: Ralph
        # TODO
        raise NotImplementedError

    def showTape(self):
        """Print the k tracks stacked, with a marker under the head and the current state."""
        # Owner: Ralph
        # TODO
        raise NotImplementedError

    def deltaHat(self, inputString, show=False, maxSteps=10000):
        """Run the machine. True = accept, False = reject.

        inputString: tracks joined by '|', all the same length,
                     e.g. 'B1011+|+0110=|BBBBBB'
        show:        print each step (state, column read, column written, move, tape)
        maxSteps:    stop and reject if the machine runs this long

        Loop: read the column under the head -> delta -> write the column ->
        shift SL/SR/S -> add a blank cell if the head walks off either end ->
        accept on a final state, reject when there is no move.
        """
        # Owner: Partner
        # TODO
        raise NotImplementedError
