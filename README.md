# Shortest Path Blitz — Fastest Solver Wins

make.fun entry for `u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6`.

`main.py` (Python 3.13, standard library only) answers single-source
shortest-path queries on a large sparse directed graph with non-negative
integer edge weights. It reads the case from `/input/<id>.in` and writes one
exact integer per query to `/output/<id>.out` (`-1` when unreachable).

Method: Dijkstra with a binary heap, run once per distinct query source
(queries grouped by source, then by target), with stamp arrays so a new
source costs O(1) setup, and each search stops as soon as that source's
targets are all settled. Edges are stored in one flat CSR array packed as
`(v << 40) | w`. Exact integer arithmetic throughout (answers can exceed
2^53); zero-weight edges, parallel edges, self-loops and `s == t` queries
are all handled.
