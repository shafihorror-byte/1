# Adventure Grid Game

This repository contains a lightweight terminal adventure game. You explore a grid, avoid hidden hazards, and try to find the treasure before running out of turns.

## How to play

1. Run the game:
   ```bash
   python game.py
   ```
2. Enter moves using `n`, `s`, `e`, or `w` to travel north, south, east, or west.
3. Find the treasure before you run out of turns or step on a hazard.

### Options

You can tweak the experience with a few flags:

```bash
python game.py --size 6 --hazards 5 --seed 123
```

* `--size`: the width and height of the square grid (minimum 3).
* `--hazards`: number of hidden hazard tiles to avoid.
* `--seed`: deterministic seed for repeatable board layouts.

## Running tests

```bash
python -m pytest
```
