# Clack Ladder: High-Clack Machines

[![make.fun · u-ilkmuh-clack-ladder-high-clack-machines-4691c78d](https://make.fun/badge/u-ilkmuh-clack-ladder-high-clack-machines-4691c78d.svg)](https://make.fun/competitions/u-ilkmuh-clack-ladder-high-clack-machines-4691c78d)
[![rank](https://make.fun/badge/u-ilkmuh-clack-ladder-high-clack-machines-4691c78d/janiyabautista613/clack-ladder-dec17/rank.svg)](https://make.fun/competitions/u-ilkmuh-clack-ladder-high-clack-machines-4691c78d)
[![reward](https://make.fun/badge/u-ilkmuh-clack-ladder-high-clack-machines-4691c78d/janiyabautista613/clack-ladder-dec17/reward.svg)](https://make.fun/competitions/u-ilkmuh-clack-ladder-high-clack-machines-4691c78d)

Entry for the make.fun bounty
[Clack Ladder: High-Clack Machines](https://make.fun/competitions/u-ilkmuh-clack-ladder-high-clack-machines-4691c78d):
given a level `n`, output a machine of `n` blocks (masses `1..n` in some
order from a wall, strictly increasing integer positions, integer
velocities) whose perfectly elastic collisions with each other and the wall
produce as many clacks as possible before the blocks disperse.

## Result

`main.py` holds one precomputed machine per level, so every run is
deterministic and finishes in about 30 ms (limit: 1.3 s). Clack counts below
are exact, verified with integer arithmetic against the referee rules, next
to the best counts make.fun published for this bounty:

| level | this entry | make.fun best |
|------:|-----------:|--------------:|
| 1 | 1 | 1 |
| 2 | 6 | 6 |
| 3 | 16 | 16 |
| 4 | 36 | 38 |
| 5 | 68 | 71 |
| 6 | 116 | 121 |
| 7 | 212 | 212 |
| 8 | 313 | 313 |
| 9 | 378 | 365 |
| 10 | 502 | 499 |
| 11 | 607 | 551 |
| 12 | 630 | 552 |
| 13 | 889 | 710 |
| 14 | 991 | 781 |
| 15 | 1141 | 908 |
| 16 | 1130 | 1063 |

Levels 7–16 meet or beat the published best; levels 4–6 reach about 95%.

## How the machines were found

Offline simulated annealing over three things at once: the mass order,
log-spaced position gaps (the winning machines are hierarchical — tight
clusters separated by enormous gaps, so inner subsystems rattle through many
clacks before an outer block arrives), and the velocities. The simulator is
event-driven (advance to the earliest wall bounce or neighbour collision,
apply the elastic-collision update) in long-double precision, with restarts
from the incumbent, several temperature/scale schedules, order swaps and
insertions, cluster-jump moves, and a small bonus for long-lived machines.
Winning parameters were rounded to integers at several scales, micro-perturbed,
and re-counted with an exact integer-arithmetic simulator; only machines whose
exact count matched the search count were kept. The shipped program does no
searching — it is just the verified table plus file I/O.

## Running

The grader runs `python3 -P -s main.py` with `MAKEFUN_INPUT_DIR` holding one
`<id>.in` file (`n=<level>` and `target=<clacks>` lines) and
`MAKEFUN_OUTPUT_DIR` for the `<id>.out` answer (both fall back to `/input`
and `/output`). To try it locally:

```sh
mkdir -p /tmp/in /tmp/out
printf 'n=16\ntarget=214\n' > /tmp/in/case.in
MAKEFUN_INPUT_DIR=/tmp/in MAKEFUN_OUTPUT_DIR=/tmp/out python3 -P -s main.py
cat /tmp/out/case.out
```

## Files

- `main.py` — the entry: verified machine table and I/O.
- `.makefun/owner.json` — make.fun claim file naming the payout wallet.
- `LICENSE` — MIT.
