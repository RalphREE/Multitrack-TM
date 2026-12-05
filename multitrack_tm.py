"""CMSC 141 Final Project - XI. Multitrack TM

Classes only. Running a machine on input happens outside the classes (main.py).

Transition form (Lesson 4.1, Multiple Tracks):
    δ(q, [X1, ..., Xk]) = (p, [Y1, ..., Yk], SD)
One head reads the whole column of k track symbols at once and shifts
all tracks together: SL (shift left), SR (shift right) or S (stay).

OUTPUT FORMAT - everything printed must look like the modules (Lesson 4.1.1):

    Purpose:
    q0 (start state) – got to the rightmost symbol
    q1 – adds the two symbols (without carry)

    q0 (start state) – got to the rightmost symbol
    δ(q0, [0, 0, B]) = (q0, [0, 0, B], SR)
    δ(q0, [+, =, B]) = (q1, [+, =, B], SL)

Use formatDelta() for every δ line so both halves print the same way.
"""

from copy import deepcopy

MOVES = ("SL", "SR", "S")


def formatDelta(state, read, nextState, write, move):
    """One transition in module notation.

    formatDelta('q0', ['0', '0', 'B'], 'q0', ['0', '0', 'B'], 'SR')
    -> 'δ(q0, [0, 0, B]) = (q0, [0, 0, B], SR)'
    """
    return f"δ({state}, [{', '.join(read)}]) = ({nextState}, [{', '.join(write)}], {move})"


class State:
    """A state and its row of the transition table."""

    def __init__(self, name, purpose=""):
        # Owner: Ralph
        self.name = name
        self.purpose = purpose   # e.g. 'adds the two symbols (without carry)'
        # {(X1, ..., Xk): [(nextState, (Y1, ..., Yk), move)]}
        self.next = {}

    def setNext(self, symbols, moves):
        """Set the move(s) for reading the column `symbols`.

        symbols: list/tuple of k track symbols, e.g. ['0', '1', 'B']
        moves:   list of (State, [Y1, ..., Yk], 'SL' | 'SR' | 'S')
        """
        # Owner: Ralph
        self.next[tuple(symbols)] = [
            (nextState, tuple(write), move) for nextState, write, move in moves
        ]

    def delta(self, symbols):
        """Return the list of moves for this column, or [] if there is none.

        Returns a list so NTM-style machines can reuse this class.
        """
        # Owner: Ralph
        return self.next.get(tuple(symbols), [])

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
        self.checkTransitions()

    def checkTransitions(self):
        """Print an error for every transition that is not valid:
        wrong column length, symbol not in sigma + blank, move not in MOVES,
        or next state not in q. Return True if all are valid.

        Error lines quote the transition in module notation, e.g.
            Error: δ(q0, [0, 2, B]) = (q0, [0, 2, B], SR) - '2' is not in sigma
        """
        # Owner: Ralph
        symbols = set(self.sigma) | {self.blank}
        names = {state.name for state in self.q}
        valid = True

        for name in self.f:
            if name not in names:
                print(f"Error: final state {name} is not in q")
                valid = False

        for state in self.q:
            for read, moves in state.next.items():
                for nextState, write, move in moves:
                    line = formatDelta(state.name, read, nextState.name, write, move)
                    problems = []
                    if len(read) != self.tracks or len(write) != self.tracks:
                        problems.append(f"needs {self.tracks} track symbols")
                    for symbol in (*read, *write):
                        if symbol not in symbols:
                            problems.append(f"'{symbol}' is not in sigma")
                    if move not in MOVES:
                        problems.append(f"'{move}' is not a move (use SL, SR or S)")
                    if nextState.name not in names:
                        problems.append(f"{nextState.name} is not in q")
                    for problem in dict.fromkeys(problems):   # each problem once
                        print(f"Error: {line} - {problem}")
                        valid = False
        return valid

    def showTransitions(self):
        """Print the machine the way the modules write it: the Purpose list,
        then each state's purpose line followed by its δ lines.

            Purpose:
            q0 (start state) – got to the rightmost symbol
            q1 – adds the two symbols (without carry)
            q2 – adds the two symbols and the carry of 1

            q0 (start state) – got to the rightmost symbol
            δ(q0, [0, 0, B]) = (q0, [0, 0, B], SR)
            ...

        Final states with no purpose and no moves are left out.
        """
        # Owner: Ralph
        def purposeLine(state):
            start = " (start state)" if state is self.q[0] else ""
            return f"{state.name}{start} – {state.purpose}"

        withPurpose = [state for state in self.q if state.purpose]
        if withPurpose:
            print("Purpose:")
            for state in withPurpose:
                print(purposeLine(state))

        for state in self.q:
            if not state.next:
                continue
            print()
            if state.purpose:
                print(purposeLine(state))
            for read, moves in state.next.items():
                for nextState, write, move in moves:
                    print(formatDelta(state.name, read, nextState.name, write, move))

    def loadTape(self, trackStrings):
        """Put the input on the tape.

        trackStrings: k strings of equal length, one per track.
        Builds one k-tuple per cell, pads two blank cells on each end,
        puts the head on the first input cell and tapeHead on q[0].
        """
        # Owner: Ralph
        blankColumn = (self.blank,) * self.tracks
        cells = [tuple(column) for column in zip(*trackStrings)]
        self.tape = [blankColumn] * 2 + cells + [blankColumn] * 2
        self.head = 2
        self.tapeHead = self.q[0]

    def showTape(self):
        """Print the k tracks stacked, one row per track, with the head
        marker and current state under the head's column:

            Track 1:  B  B  B  1  0  1  1  +  B  B
            Track 2:  B  B  +  0  1  1  0  =  B  B
            Track 3:  B  B  B  B  B  B  B  B  B  B
                               ^ q0
        """
        # Owner: Ralph
        width = max(len(symbol) for column in self.tape for symbol in column)
        labelWidth = len(f"Track {self.tracks}:")   # widest label, so 10+ tracks line up
        for track in range(self.tracks):
            label = f"Track {track + 1}:"
            cells = "".join(f"  {column[track]:<{width}}" for column in self.tape)
            print(f"{label:<{labelWidth}}{cells}")
        stateName = self.tapeHead.name if self.tapeHead else "-"
        print(" " * (labelWidth + self.head * (width + 2) + 2) + f"^ {stateName}")

    def _parseInput(self, inputString):
        trackStrings = [track.strip() for track in inputString.split("|")]
        if len(trackStrings) != self.tracks:
            raise ValueError(f"Expected {self.tracks} tracks, got {len(trackStrings)}.")
        if len({len(track) for track in trackStrings}) != 1:
            raise ValueError("All tracks must have the same length.")
        allowedSymbols = set(self.sigma + [self.blank])
        for trackNumber, track in enumerate(trackStrings, start=1):
            for symbol in track:
                if symbol not in allowedSymbols:
                    raise ValueError(f"Invalid symbol {symbol!r} on track {trackNumber}.")
        return trackStrings

    def deltaHat(self, inputString, show=False, maxSteps=10000):
        """Run pipe-separated tracks, e.g. 'B1011+|+0110=|BBBBBB'.

        Return True on reaching a final state, even on the last allowed step.
        Return False if no move exists or maxSteps is exhausted.
        Invalid input raises ValueError. With show=True, print the starting tape,
        then each transition and its resulting tape. Print the reason for halting.
        """
        # Owner: John
        self.loadTape(self._parseInput(inputString))
        if show:
            self.showTape()
        blankColumn = (self.blank,) * self.tracks
        steps = 0

        while self.tapeHead.name not in self.f:
            if steps >= maxSteps:
                print(f"Step limit reached ({maxSteps}) - REJECTED")
                return False

            state = self.tapeHead
            read = self.tape[self.head]
            moves = state.delta(read)
            if not moves:
                print(f"No move for δ({state.name}, [{', '.join(read)}]) - REJECTED")
                return False

            nextState, write, move = moves[0]
            self.tape[self.head] = write
            if move == "SL":
                self.head -= 1
            elif move == "SR":
                self.head += 1

            if self.head < 0:
                self.tape.insert(0, blankColumn)
                self.head = 0
            elif self.head == len(self.tape):
                self.tape.append(blankColumn)

            self.tapeHead = nextState
            steps += 1
            if show:
                print(f"Step {steps}: {formatDelta(state.name, read, nextState.name, write, move)}")
                self.showTape()

        print(f"Reached final state {self.tapeHead.name} - ACCEPTED")
        return True
