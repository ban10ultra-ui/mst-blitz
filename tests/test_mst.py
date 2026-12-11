"""Correctness tests for main.solve against a brute-force Kruskal."""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from main import solve


def brute(n, edges):
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    total = 0
    taken = 0
    for w, u, v in sorted((w, u, v) for u, v, w in edges if u != v):
        ru, rv = find(u), find(v)
        if ru != rv:
            parent[ru] = rv
            total += w
            taken += 1
    return total if taken == n - 1 else -1


def encode(n, edges):
    return (f'{n} {len(edges)}\n'
            + ''.join(f'{u} {v} {w}\n' for u, v, w in edges)).encode()


def test_fixed():
    assert solve(b'1 0\n') == 0
    assert solve(b'1 3\n0 0 5\n0 0 0\n0 0 9\n') == 0
    assert solve(b'2 0\n') == -1
    assert solve(b'2 1\n0 0 3\n') == -1  # loop only
    assert solve(b'3 3\n0 1 0\n1 2 0\n0 2 0\n') == 0
    assert solve(b'4 5\n0 1 1\n1 2 2\n2 3 3\n0 3 4\n1 3 5\n') == 6
    assert solve(b'3 1\n0 1 7\n') == -1
    assert solve(b'2 2\n0 1 4611686018427387903\n'
                 b'1 0 4611686018427387902\n') == 4611686018427387902
    # weights past float53 precision and an answer past 2^63
    assert solve(b'3 3\n0 1 9007199254740993\n1 2 9007199254740995\n'
                 b'0 2 4611686018427387903\n') == 18014398509481988


def test_fuzz(trials=600, seed=7):
    rng = random.Random(seed)
    for _ in range(trials):
        n = rng.choice((1, 2, 3, 5, 8, 20, 60, 200, 400))
        m = rng.randrange(0, 3 * n + 5)
        style = rng.randrange(6)
        edges = []
        for _ in range(m):
            u = rng.randrange(n)
            v = rng.randrange(n)
            if style == 0:
                w = rng.choice((0, 1, 2, 3))
            elif style == 1:
                w = rng.randrange(1 << 62)
            elif style == 2:
                w = rng.choice((0, (1 << 62) - 1, (1 << 53) + 1, (1 << 53) + 3))
            elif style == 3:
                w = rng.randrange(10 ** rng.randrange(1, 20))
            elif style == 4:
                w = rng.choice((5, 5, 5, 7))
            else:
                w = rng.randrange(100)
            edges.append((u, v, w))
        if style == 4 and n > 2 and rng.random() < 0.5:
            edges = [e for e in edges if e[0] != n - 1 and e[1] != n - 1]
        if style == 5 and n > 3:
            # dense-ish small graph: exercises the m > 16n bucket path
            edges = [(rng.randrange(n), rng.randrange(n), rng.randrange(1 << 62))
                     for _ in range(20 * n)]
        assert solve(encode(n, edges)) == brute(n, edges), (n, edges)


if __name__ == '__main__':
    test_fixed()
    test_fuzz()
    print('all tests passed')
