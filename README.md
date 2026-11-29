# Multitrack-TM
Code Implementation of Multitrack TM (CMSC 141 Final Project, item XI).

## Files

| File | What it holds | Owner |
| --- | --- | --- |
| `multitrack_tm.py` | `State` and `MultiTrackTM` classes | Ralph (State, setup, tape) · John (`deltaHat`) |
| `main.py` | Builds a machine from a text file and runs it on input | John |
| `machines/` | Machine files, one per problem | Both |

## Run

```
python main.py machines/addition.txt
```

Input is one string per track, joined by `|`, all the same length, e.g. `B1011+|+0110=|BBBBBB`.

## Machine file format

```
tracks: 3
sigma: 0,1,+,=
blank: B
final: qf
q0 [0,0,B] -> q0 [0,0,B] SR
```

Moves: `SL` (shift left), `SR` (shift right), `S` (stay). The first state in a transition line is the start state.

## Team

- Ralph Ryan Escabarte
- John Matthew Fallarme ([@Matty05](https://github.com/Matty05))
