# Minimum Spanning Tree Blitz — Fastest Solver

![bounty](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)
![rank](https://make.fun/badge/ban10ultra-ui/mst-blitz/rank.svg)
![reward](https://make.fun/badge/ban10ultra-ui/mst-blitz/reward.svg)

Exact minimum spanning tree solver for the make.fun bounty
**"Minimum Spanning Tree Blitz: Fastest Solver Wins"**
(`u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa`).

`main.py` (Python 3.13, standard library only) reads the sole graph file
`/input/<id>.in` — first line `n m`, then `m` lines `u v w` with 0-based
endpoints and `0 <= w < 2^62` — and writes one line to `/output/<id>.out`:
the exact total weight of a minimum spanning tree, or `-1` when the graph
is disconnected. A single vertex answers `0`. Loops never join a tree,
parallel edges are handled, and the total is an exact Python integer
(it can exceed 2^63).

## Algorithm

Kruskal's algorithm with union-find (union by size encoded as negative
parent entries, path halving), choosing the edge ordering by graph shape
so the expensive work is skipped whenever the shape allows it:

- **Disconnected fast path** — endpoints are marked first; a vertex on no
  edge answers `-1` before any weight is parsed or sorted.
- **Dense graphs** (`m > 16n`) — edges are bucketed by weight digit
  length and sorted as weight bytes (lexicographic order within one
  length is numeric order), so only the `n - 1` tree edges are ever
  converted to integers.
- **Few distinct short weights** — edges are grouped by exact weight
  bytes (counting sort), avoiding a comparison sort entirely.
- **General case** — each edge is packed into one integer
  `w<<32 | u<<16 | v` and the packed ints are sorted, the fastest
  ordering CPython offers; the union-find scan stops as soon as the
  tree is complete.

Parsing uses `bytes.split()` plus `map(int, ...)` over column slices, all
C-speed loops. Tie-breaking never affects the total, and every path is
deterministic, so repeated runs write identical bytes.

## Tests

`tests/test_mst.py` checks fixed edge cases (single vertex, loop-only
vertex, zero weights, weights past 2^53 and 2^62 bounds, answers past
2^63) and fuzzes 600 random graphs — disconnected, duplicate weights,
self-loops, dense small graphs — against a brute-force Kruskal.

## License

MIT — see `LICENSE`.
