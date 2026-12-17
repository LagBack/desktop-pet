# Desktop Pets — autonomous behavior prototype

## Run
Install Python 3.10+, then double-click `run.bat`.

## Controls
- Left-click and drag: move the cat.
- Right-click: pause/resume or quit.
- Position is saved in `data/settings.json`.

## Current sprite mapping
- Idle: frames 0 and 4
- Walk/run: frames 1, 2, 5, 6, 9 and 10
- Sit: frame 11
- Sleep: frames 12–15

## Movement
Walking and running use a fractional position accumulator for smooth slow movement.
The walk animation stops when the cat reaches its destination; resting states clear
any remaining movement speed and return to idle.
Behavior timings, speeds, probabilities and distances are in `pets/cat/pet.json`.

- Held/picked up: frame 7 (1-based numbering; sprite index 6)
