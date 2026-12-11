"""Minimum Spanning Tree Blitz: exact MST total weight, or -1 if disconnected.

Reads the sole graph file /input/<id>.in and writes the answer to
/output/<id>.out. Input: first line "n m", then m lines "u v w" with
0-based endpoints and 0 <= w < 2^62. Loops never join a tree; parallel
edges are allowed. The answer is an exact integer (it can exceed 2^63).

Algorithm: Kruskal with union-find (union by size via negative parent
encoding, path halving), with the edge ordering chosen by graph shape:

- a vertex on no edge (or too few non-loop edges) answers -1 at once,
  before any weight is parsed or sorted;
- dense graphs (m > 16n) order edges by weight bytes bucketed by digit
  length, so only tree edges are ever converted to int;
- few distinct short weights are grouped by exact weight (counting
  sort), avoiding a comparison sort;
- otherwise edges are packed into single ints (w<<32 | u<<16 | v) and
  sorted as ints, the fastest ordering CPython offers.

Ties never affect the total, and every path is deterministic.
"""
import gc
import os
import sys


def solve(data):
    gc.disable()
    toks = data.split()
    n = int(toks[0])
    m = int(toks[1])
    if n == 1:
        return 0
    us = list(map(int, toks[2::3]))
    vs = list(map(int, toks[3::3]))
    ws = toks[4::3]
    del toks
    need = n - 1

    # One pass marks every endpoint and counts non-loop edges: a vertex
    # on no edge, or fewer than n-1 non-loop edges, means no spanning
    # tree exists, so answer -1 before any weight is converted or sorted.
    seen = bytearray(n)
    nonloop = 0
    for u, v in zip(us, vs):
        seen[u] = 1
        seen[v] = 1
        nonloop += u != v
    if nonloop < need or seen.count(0):
        return -1
    del seen

    # par[x] >= 0: parent of x; par[root] < 0: minus the tree size.
    par = [-1] * n
    total = 0
    taken = 0

    if m > 16 * n:
        # Dense: bucket weight bytes by digit length (lexicographic order
        # within one length is numeric order), convert only tree edges.
        buckets = [[] for _ in range(20)]
        for w, u, v in zip(ws, us, vs):
            if u != v:
                buckets[len(w)].append((w, u, v))
        del ws, us, vs
        for b in buckets:
            if not b:
                continue
            b.sort()
            for w, u, v in b:
                ru = u
                while par[ru] >= 0:
                    nxt = par[ru]
                    if par[nxt] >= 0:
                        par[ru] = par[nxt]
                    ru = nxt
                rv = v
                while par[rv] >= 0:
                    nxt = par[rv]
                    if par[nxt] >= 0:
                        par[rv] = par[nxt]
                    rv = nxt
                if ru != rv:
                    if par[ru] > par[rv]:
                        ru, rv = rv, ru
                    par[ru] += par[rv]
                    par[rv] = ru
                    total += int(w)
                    taken += 1
                    if taken == need:
                        return total
        return total if taken == need else -1

    if n <= 65535 and ws and max(map(len, ws)) <= 4 and len(set(ws)) <= 128:
        # Few distinct short weights: group by exact weight bytes.
        groups = {}
        for w, u, v in zip(ws, us, vs):
            if u != v:
                g = groups.get(w)
                if g is None:
                    groups[w] = [(u << 16) | v]
                else:
                    g.append((u << 16) | v)
        del ws, us, vs
        for w in sorted(groups, key=lambda b: (len(b), b)):
            iw = int(w)
            for uv in groups[w]:
                u = uv >> 16
                v = uv & 65535
                ru = u
                while par[ru] >= 0:
                    nxt = par[ru]
                    if par[nxt] >= 0:
                        par[ru] = par[nxt]
                    ru = nxt
                rv = v
                while par[rv] >= 0:
                    nxt = par[rv]
                    if par[nxt] >= 0:
                        par[rv] = par[nxt]
                    rv = nxt
                if ru != rv:
                    if par[ru] > par[rv]:
                        ru, rv = rv, ru
                    par[ru] += par[rv]
                    par[rv] = ru
                    total += iw
                    taken += 1
                    if taken == need:
                        return total
        return total if taken == need else -1

    if n <= 65535:
        # map(int, ...) feeds the comprehension directly, so no
        # intermediate list of converted weights is ever built.
        packed = [(w << 32) | (u << 16) | v
                  for w, u, v in zip(map(int, ws), us, vs) if u != v]
        del ws, us, vs
        if len(packed) < need:
            return -1
        packed.sort()
        for p in packed:
            u = (p >> 16) & 65535
            v = p & 65535
            ru = u
            while par[ru] >= 0:
                nxt = par[ru]
                if par[nxt] >= 0:
                    par[ru] = par[nxt]
                ru = nxt
            rv = v
            while par[rv] >= 0:
                nxt = par[rv]
                if par[nxt] >= 0:
                    par[rv] = par[nxt]
                rv = nxt
            if ru != rv:
                if par[ru] > par[rv]:
                    ru, rv = rv, ru
                par[ru] += par[rv]
                par[rv] = ru
                total += p >> 32
                taken += 1
                if taken == need:
                    break
        return total if taken == need else -1

    # Fallback for n beyond the packed encoding (outside the brief's cap).
    edges = [(int(w), u, v) for w, u, v in zip(ws, us, vs) if u != v]
    del ws, us, vs
    if len(edges) < need:
        return -1
    edges.sort()
    for w, u, v in edges:
        ru = u
        while par[ru] >= 0:
            nxt = par[ru]
            if par[nxt] >= 0:
                par[ru] = par[nxt]
            ru = nxt
        rv = v
        while par[rv] >= 0:
            nxt = par[rv]
            if par[nxt] >= 0:
                par[rv] = par[nxt]
            rv = nxt
        if ru != rv:
            if par[ru] > par[rv]:
                ru, rv = rv, ru
            par[ru] += par[rv]
            par[rv] = ru
            total += w
            taken += 1
            if taken == need:
                break
    return total if taken == need else -1


def main():
    if len(sys.argv) > 1:
        # Local testing: main.py <input> [output]. An explicit path
        # wins over /input so examples run on a machine whose /input
        # holds another case; grading passes no arguments, so this
        # branch never fires there.
        with open(sys.argv[1], 'rb') as f:
            data = f.read()
        answer = solve(data)
        out = sys.argv[2] if len(sys.argv) > 2 else None
        if out:
            with open(out, 'w') as f:
                f.write(str(answer) + '\n')
        else:
            sys.stdout.write(str(answer) + '\n')
        return
    try:
        # Sorted, so the choice is deterministic even if /input were
        # to hold more than the one file the rules promise.
        names = sorted(f for f in os.listdir('/input')
                       if f.endswith('.in'))
    except OSError:
        names = []
    if names:
        name = names[0]
        with open('/input/' + name, 'rb') as f:
            data = f.read()
        answer = solve(data)
        os.makedirs('/output', exist_ok=True)
        with open('/output/' + name[:-3] + '.out', 'w') as f:
            f.write(str(answer) + '\n')


if __name__ == '__main__':
    main()
