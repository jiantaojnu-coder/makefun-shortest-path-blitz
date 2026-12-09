"""Shortest-path solver: Dijkstra once per distinct source, early stop.

Reads the single case file in /input, writes answers to /output.
Input format: N M Q, then M lines u v w, then Q lines s t.
Output: one exact integer per query, or -1 when unreachable.

Speed notes: edges are packed into one flat CSR array as (v << 40) | w
(weights are < 2**40), queries are grouped by source and then by target,
distances use stamp arrays so a new source costs O(1) setup, and each
search stops as soon as its source's targets are all settled.
"""
import os
from heapq import heappush, heappop

MASK = (1 << 40) - 1  # weights < 2**40, nodes < 2**15: pack edge as (v<<40)|w


def main():
    in_dir = "/input"
    out_dir = "/output"
    in_name = os.listdir(in_dir)[0]
    case_id = in_name[:-3] if in_name.endswith(".in") else in_name
    with open(os.path.join(in_dir, in_name), "rb") as f:
        a = list(map(int, f.read().split()))
    n = a[0]
    m = a[1]
    q = a[2]

    # CSR adjacency, two passes over the flat int array (no temp edge lists).
    deg = [0] * n
    p = 3
    for _ in range(m):
        deg[a[p]] += 1
        p += 3
    off = [0] * (n + 1)
    for i in range(n):
        off[i + 1] = off[i] + deg[i]
    adj = [0] * m
    cur = off[:-1][:]
    p = 3
    for _ in range(m):
        u = a[p]
        v = a[p + 1]
        w = a[p + 2]
        p += 3
        j = cur[u]
        cur[u] = j + 1
        adj[j] = (v << 40) | w

    # Group queries by source, then by target. s == t answers 0 at once.
    ans = [-1] * q
    by_src = {}
    p = 3 + 3 * m
    for qi in range(q):
        s = a[p]
        t = a[p + 1]
        p += 2
        if s == t:
            ans[qi] = 0
            continue
        d = by_src.get(s)
        if d is None:
            by_src[s] = {t: [qi]}
        else:
            lst = d.get(t)
            if lst is None:
                d[t] = [qi]
            else:
                lst.append(qi)

    dist = [0] * n
    seen = [0] * n
    is_tgt = [0] * n
    stamp = 0
    push = heappush
    pop = heappop
    for s, targets in by_src.items():
        stamp += 1
        for t in targets:
            is_tgt[t] = stamp
        dist[s] = 0
        seen[s] = stamp
        heap = [(0, s)]
        remaining = len(targets)
        while heap and remaining:
            du, u = pop(heap)
            if seen[u] != stamp or dist[u] != du:
                continue
            if is_tgt[u] == stamp:
                for qi in targets[u]:
                    ans[qi] = du
                remaining -= 1
                if not remaining:
                    break
            base = off[u]
            for ei in range(base, off[u + 1]):
                e = adj[ei]
                v = e >> 40
                nd = du + (e & MASK)
                if seen[v] != stamp or nd < dist[v]:
                    seen[v] = stamp
                    dist[v] = nd
                    push(heap, (nd, v))

    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, case_id + ".out"), "wb") as f:
        f.write("\n".join(map(str, ans)).encode())
        f.write(b"\n")


if __name__ == "__main__":
    main()
