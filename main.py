"""Exact shortest paths from 0 to n-1 in a batch of weighted DAGs."""

import gc
import os
import sys
from itertools import islice


# No simple path can weigh more than 4,999 * 1,000,000.
INF = 10_000_000_000
sys.setrecursionlimit(10_000)


def blocks(data):
    """Split on line boundaries so no token can straddle two blocks."""
    start = 0
    while start < len(data):
        end = data.find(b"\n", start + 32768)
        end = len(data) if end < 0 else end + 1
        fields = data[start:end].decode("ascii").split()
        yield iter(fields), len(fields)
        start = end


def visit(v, incoming, distance):
    """Evaluate the minimum prefix cost once per ancestor of the target."""
    best = INF
    row = iter(incoming[v])
    for u in row:
        weight = next(row)
        d = distance.get(u)
        if d is None:
            d = visit(u, incoming, distance)
        if d != INF:
            candidate = d + int(weight)
            if candidate < best:
                best = candidate
    distance[v] = best
    return best


def solve(data):
    chunks = blocks(data)
    tokens, left = next(chunks)
    graphs = int(next(tokens))
    left -= 1
    incoming = {}
    answers = []
    for _ in range(graphs):
        if not left:
            tokens, left = next(chunks)
        n = int(next(tokens))
        m = int(next(tokens))
        left -= 2
        # Decimal labels are canonical, so string equality is vertex equality.
        for i in range(len(incoming), n):
            incoming[str(i)] = []

        while m:
            if not left:
                tokens, left = next(chunks)
            # A block can also contain the start of the next graph.
            count = min(m, left // 3)
            # Each row alternates predecessor and weight, without edge tuples.
            for u, v, weight in islice(zip(tokens, tokens, tokens), count):
                row = incoming[v]
                row.append(u)
                row.append(weight)
            m -= count
            left -= 3 * count

        # Stop at 0 even when it has incoming edges.
        result = visit(str(n - 1), incoming, {"0": 0})
        answers.append("INF" if result == INF else str(result))
        for row in incoming.values():
            row.clear()
    return "\n".join(answers) + "\n"


def main():
    gc.disable()
    source = os.getenv("MAKEFUN_INPUT_DIR", "/input")
    destination = os.getenv("MAKEFUN_OUTPUT_DIR", "/output")
    name, = os.listdir(source)
    with open(os.path.join(source, name), "rb") as f:
        result = solve(f.read())
    with open(os.path.join(destination, name[:-3] + ".out"), "wb") as f:
        f.write(result.encode("ascii"))


if __name__ == "__main__":
    main()
    # Both files have closed. No interpreter cleanup is needed for this batch.
    os._exit(0)
