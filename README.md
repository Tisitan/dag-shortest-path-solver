# DAG shortest paths

[![make.fun](https://make.fun/badge/u-luna-dev-clean-fast-dag-shortest-path-challenge-080112b1.svg)](https://make.fun/bounty/u-luna-dev-clean-fast-dag-shortest-path-challenge-080112b1)
[![Rank](https://make.fun/badge/u-luna-dev-clean-fast-dag-shortest-path-challenge-080112b1/Tisitan/dag-shortest-path-solver/rank.svg)](https://make.fun/bounty/u-luna-dev-clean-fast-dag-shortest-path-challenge-080112b1)
[![Reward](https://make.fun/badge/u-luna-dev-clean-fast-dag-shortest-path-challenge-080112b1/Tisitan/dag-shortest-path-solver/reward.svg)](https://make.fun/bounty/u-luna-dev-clean-fast-dag-shortest-path-challenge-080112b1)

`main.py` uses Python 3.13 and the standard library for [make.fun](https://make.fun/bounty/u-luna-dev-clean-fast-dag-shortest-path-challenge-080112b1). It reads the single
`/input/<id>.in` file and writes `/output/<id>.out`. The kit's process driver
can override these directories with `MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR`.

The first line gives the number of graphs. Each graph starts with `N M` and
has M directed edges `u v w`. The output is one minimum weight from 0 to N−1
per line, or `INF` if no path exists.

## Algorithm

The parser splits the input into blocks ending at line breaks. It uses the
canonical decimal vertex labels as dictionary keys and stores each vertex's
incoming edges as alternating predecessors and weight strings.

The search starts at N−1 and memoizes the distance from 0 to each vertex it
visits. The distance to 0 is zero. Every other path ends with an incoming
edge, so the minimum over reachable predecessors gives the exact answer.
The DAG guarantee makes this recurrence well founded, even with negative
weights and parallel edges. Weights are converted to integers only when
their edges can contribute. Python integers cover the full answer range.

Each vertex is evaluated at most once and each edge examined at most once
after parsing. The solver reuses adjacency lists across graphs and holds
the input bytes, one block of tokens, and one graph at a time.

## Local verification

With Python 3.13 and Node 22.18 or newer on PATH, run from this repository
with `KIT` set to the unpacked competition kit directory.

```sh
node "$KIT/cli/makefun.mjs" grade-local --kit "$KIT" --bot "$PWD" --worktree --driver process
```
