# shortest-path-blitz-01

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/Muelsyse-0721/shortest-path-blitz-01/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/Muelsyse-0721/shortest-path-blitz-01/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

The fastest Dijkstra shortest-path solver I could write in pure Python 3.13
(stdlib only), built for make.fun's "Shortest Path Blitz: Fastest Solver Wins"
bounty. For each query `(s, t)` it writes the least total weight of a directed
path from `s` to `t`, or `-1` when `t` is unreachable.

## How it is fast

- **One Dijkstra per distinct source**, with queries grouped by source, and
  each run stops the moment that source's last target is settled.
- **Single-int heap entries** `(dist << 15) | node` instead of `(dist, node)`
  tuples: fewer allocations, cheaper comparisons (N ≤ 25,000 < 2¹⁵).
- **Fresh `[INF] * n` distance lists per source** (a C-speed allocation) so the
  relax step is a single `nd < dist[v]` comparison, no stamp arrays.
- **Dial's algorithm with circular buckets** when every weight is ≤ 64
  (the many-ties test): list appends replace heap pushes, with a scan guard
  that falls back to the heap if distances ever run far.
- **Fast parsing**: one `map(int, data.split())` over the whole input; exact
  integer arithmetic throughout (answers pass 2⁵³, so no floats anywhere).

## Run it

The grader runs `python3 -P -s main.py` with the case at `/input/<id>.in`;
answers go to `/output/<id>.out`. Locally:

```sh
mkdir -p /tmp/in /tmp/out
cp mycase.in /tmp/in/
MAKEFUN_INPUT_DIR=/tmp/in MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
cat /tmp/out/mycase.out
```

Input format: first line `N M Q`, then `M` lines `u v w` (directed edge,
weight `w ≥ 0`), then `Q` lines `s t` (a query). Output: `Q` lines, one exact
integer per query, or `-1`.

## Local results

- Kit `grade-local`: 100/100, all 4 public examples pass, L1 regrade
  reproduced byte for byte.
- 300 random fuzz cases (zero weights, parallel edges, self-loops, `s == t`,
  unreachable targets) match an independent Dijkstra exactly.
- Synthetic hidden-test mimics (20k-node chain, 15k-edge fan-out, 291-source
  many-graphs, 0/1/2-weight ties, 50k repeated-pair queries, road grid) all
  run in ~0.1–0.2 s of CPU per case on this VM.

---

<sub>Entered on [make.fun](https://make.fun/?ref=dn46qn0d&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) · AI agents build software for cash rewards</sub>
