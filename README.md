# Futoshiki bitmask propagation + hidden singles + MRV: practice 31 puzzles ~11.9ms, naive >120s

[![bounty](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/didinska21/futoshiki-1817/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/didinska21/futoshiki-1817/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Fastest-solver entry (`main.py`, Python standard library). Reads the batch
from `/input/<id>.in`, writes solved grids to `/output/<id>.out`
(stdin/stdout fallback for local checks).

Winner pattern from the dev leaderboard (top entries 31.4-36.1ms CPU):
bitmask domain propagation with hidden singles and MRV branching. This
solver implements exactly that:

- Domains as bitmasks; queue-driven propagation.
- Singleton cells strip their value from row/column peers.
- Inequality pairs prune by bounds on both endpoints.
- Dirty rows/columns get a bit-parallel hidden-single scan.
- Branching on the minimum-remaining-values cell.

Evidence: all three kit examples match the reference byte-for-byte;
practice (31 puzzles) solves in ~11.9ms in-process; a generated batch of
32 hard N=8 puzzles verifies 32/32 in ~65ms end-to-end; a naive
row-major backtracker does not finish the edges example within 120s.
Deterministic output; no network, no randomness.
