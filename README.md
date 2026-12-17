# Desktop Pets — autonomous behavior prototype

A tiny Windows desktop pet built with Python + PySide6.

## Run

1. Install Python 3.10 or newer.
2. Double-click `run.bat`, or run `py -m pip install -r requirements.txt` then `py main.py`.

## Controls

- Left-click and drag: move the cat.
- Right-click: pause/resume or quit.
- The last position is saved in `data/settings.json`.

## New behavior

The cat now uses a small randomized behavior state machine:
- Idle/rest periods last several seconds.
- Slow walks cover short distances.
- Occasional faster runs cover longer distances.
- Sitting and sleeping are selected randomly.
- Small hops can happen while travelling (a vertical bounce, since this sprite sheet has no dedicated jump animation).

Adjust timings, speeds, probabilities and distances in `pets/cat/pet.json`.
Movement speeds are in screen pixels per second, so the cat should move much more slowly than the first prototype.

## Sprite mapping

The initial mapping is still provisional:
- Idle: frames 0 and 4
- Walk/run: frames 1, 2, 5, 6, 9 and 10
- Sit: frame 11
- Sleep: frames 12–15
