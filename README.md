# Multitrack-TM
Code Implementation of Multitrack TM (CMSC 141 Final Project, item XI).

## Files

| File | What it holds |
| --- | --- |
| `multitrack_tm.py` | `State` and `MultiTrackTM` classes |
| `main.py` | Builds a machine from a text file and runs it on input |
| `machines/` | Machine files, one per problem. `Defense.txt` is a blank template to fill in |
| `tests/` | Two checks that the program adds the module example, 1011 + 0110 = 10001 |

## Run

```
python main.py machines/addition.txt
```

Input is one string per track, joined by `|`, all the same length, e.g. `B1011+|+0110=|BBBBBB`.
Enter `y` to trace the run or press Enter to skip the trace. The program prints the result and final tape after each run. Press Ctrl+C to quit.
To run the tests:

```
python -m unittest
```

## Machine file format

Machine files use the same notation as the modules (Lesson 4.1.1), so a problem can be typed in as the slides write it:

```
tracks: 3
sigma: 0,1,+,=
blank: B
final: qf

Purpose:
q0 (start state) – got to the rightmost symbol
q1 – adds the two symbols (without carry)

δ(q0, [0, 0, B]) = (q0, [0, 0, B], SR)
```

Moves: `SL` (shift left), `SR` (shift right), `S` (stay). `d(` works in place of `δ(` and `-` in place of `–`.

## Output

The program prints in module notation too: the Purpose list, each state's δ lines, and with step-by-step on, the δ line used at each step followed by the tracks stacked with the head marker.

```
Step 1: δ(q0, [B, +, B]) = (q0, [B, +, B], SR)
Track 1:  B  B  B  1  0  1  1  +  B  B
Track 2:  B  B  +  0  1  1  0  =  B  B
Track 3:  B  B  B  B  B  B  B  B  B  B
                   ^ q0
```

## Team

- Ralph Ryan Escabarte
- John Matthew Fallarme ([@Matty-05](https://github.com/Matty-05))
