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

import re
import sys

from multitrack_tm import MOVES, MultiTrackTM, State


STATE_NAME = r"[^\s,()\[\]]+"
PURPOSE_LINE = re.compile(rf"({STATE_NAME})(\s*\(start\s+state\))?\s+[-–]\s*(.+)")
DELTA_LINE = re.compile(
    rf"(?:δ|d)\s*\(\s*({STATE_NAME})\s*,\s*\[([^\]]*)\]\s*\)\s*=\s*"
    rf"\(\s*({STATE_NAME})\s*,\s*\[([^\]]*)\]\s*,\s*([^\s,()]+)\s*\)"
)


def commaSeparated(value):
    return tuple(part.strip() for part in value.split(",")) if value.strip() else ()


def parseMachine(path):
    """Return the header, purposes by state name, start name, and transition rules."""
    header = {}
    purposes = {}
    start = None
    rules = []
    seen = set()
    fields = ("tracks", "sigma", "blank", "final")

    with open(path, encoding="utf-8-sig") as machineFile:
        lines = (
            (number, raw.partition("#")[0].strip())
            for number, raw in enumerate(machineFile, start=1)
        )
        for number, line in lines:
            if not line:
                continue
            if line == "Purpose:":
                break
            key, separator, value = line.partition(":")
            key = key.strip()
            if not separator or key not in fields:
                raise ValueError(f"{path}:{number}: Invalid machine header line.")
            if key in header:
                raise ValueError(f"{path}:{number}: Duplicate {key!r} header.")
            header[key] = value.strip()
        else:
            raise ValueError(f"{path}: Missing Purpose section.")

        missing = [key for key in fields if key not in header]
        if missing:
            raise ValueError(f"{path}: Missing header fields: {', '.join(missing)}.")
        if not header["tracks"].isdecimal() or int(header["tracks"]) < 1:
            raise ValueError(f"{path}: Track count must be a positive integer.")
        if not header["blank"]:
            raise ValueError(f"{path}: Blank symbol is required.")

        header["tracks"] = int(header["tracks"])
        header["sigma"] = commaSeparated(header["sigma"])
        header["final"] = commaSeparated(header["final"])
        if "" in header["sigma"]:
            raise ValueError(f"{path}: Sigma has an empty symbol.")
        if any(not re.fullmatch(STATE_NAME, name) for name in header["final"]):
            raise ValueError(f"{path}: Invalid final state name.")
        symbols = set(header["sigma"]) | {header["blank"]}

        for number, line in lines:
            if not line:
                continue
            location = f"{path}:{number}"
            purposeLine = PURPOSE_LINE.fullmatch(line)
            if purposeLine:
                name, startMarker, purpose = purposeLine.groups()
                if name in purposes:
                    # Module notation repeats the purpose above a state's rules.
                    if purposes[name] != purpose or bool(startMarker) != (name == start):
                        raise ValueError(f"{location}: Conflicting purpose for {name!r}.")
                    continue
                if startMarker:
                    if start is not None:
                        raise ValueError(f"{location}: More than one start state.")
                    start = name
                purposes[name] = purpose
                continue

            deltaLine = DELTA_LINE.fullmatch(line)
            if not deltaLine:
                raise ValueError(f"{location}: Expected a Purpose line or a δ rule.")
            source, readText, target, writeText, move = deltaLine.groups()
            read = commaSeparated(readText)
            write = commaSeparated(writeText)
            tracks = header["tracks"]
            if len(read) != tracks or len(write) != tracks:
                raise ValueError(f"{location}: Expected {tracks} symbols in each column.")
            for symbol in (*read, *write):
                if symbol not in symbols:
                    raise ValueError(f"{location}: Unknown tape symbol {symbol!r}.")
            if move not in MOVES:
                raise ValueError(f"{location}: Invalid move {move!r}. Use SL, SR or S.")
            if (source, read) in seen:
                raise ValueError(f"{location}: Duplicate δ rule for {source}, {read}.")
            seen.add((source, read))
            rules.append((source, read, target, write, move))

    if start is None:
        raise ValueError(f"{path}: Mark one state with (start state).")
    return header, purposes, start, rules


def loadMachine(path):
    """Build a MultiTrackTM from a machine file."""
    header, purposes, start, rules = parseMachine(path)
    purposes = {start: purposes[start], **purposes}
    for name in header["final"]:
        purposes.setdefault(name, "")
    for source, _, target, _, _ in rules:
        purposes.setdefault(source, "")
        purposes.setdefault(target, "")

    states = {name: State(name, purpose) for name, purpose in purposes.items()}
    for source, read, target, write, move in rules:
        states[source].setNext(read, [(states[target], write, move)])

    return MultiTrackTM(
        list(states.values()), header["final"], sigma=header["sigma"],
        tracks=header["tracks"], blank=header["blank"],
    )


def main():
    # Owner: John
    sys.stdout.reconfigure(encoding="utf-8")   # Windows console cannot print δ otherwise
    if len(sys.argv) != 2:
        print("Usage: python main.py <machine file>", file=sys.stderr)
        return 2
    try:
        tm = loadMachine(sys.argv[1])
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    tm.showTransitions()
    print(f"\nSeparate the {tm.tracks} tape track(s) with '|'. Press Ctrl+C to quit.")
    try:
        while True:
            tapeInput = input("\nTape input: ")
            show = input("Show steps? [y/N] ").strip().lower() in ("y", "yes")
            try:
                tm.deltaHat(tapeInput, show=show)
            except ValueError as error:
                print(f"Invalid input: {error}")
                continue
            print("Final tape:")
            tm.showTape()
    except (EOFError, KeyboardInterrupt):
        print()
        return 0


if __name__ == "__main__":
    sys.exit(main())
