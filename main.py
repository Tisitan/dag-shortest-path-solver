"""Exact shortest paths from 0 to n-1 in a batch of weighted DAGs."""

import gc
import os
import sys
from operator import itemgetter


# A path may contain all 5,000 vertices.
sys.setrecursionlimit(10_000)


def blocks(data):
    """Split on line boundaries so no token can straddle two blocks."""
    start = 0
    while start < len(data):
        end = data.find(b"\n", start + 32768)
        end = len(data) if end < 0 else end + 1
        yield data[start:end].decode("ascii").split()
        start = end


def visit(edges, cache):
    """Return the minimum prefix cost, or None if unreachable from 0."""
    best = None
    row = iter(edges)
    for u in row:
        weight = next(row)
        d = cache[u]
        if type(d) is list:
            cache[u] = d = visit(d, cache)
        if d is not None:
            candidate = d + int(weight)
            if best is None or candidate < best:
                best = candidate
    return best


def solve(data):
    chunks = blocks(data)
    fields = next(chunks)
    graphs = int(fields[0])
    i = 1
    incoming = {}
    all_rows = []
    answers = []
    for _ in range(graphs):
        if i == len(fields):
            fields = next(chunks)
            i = 0
        n = int(fields[i])
        m = int(fields[i + 1])
        i += 2
        if not m:
            answers.append("INF")
            continue
        # Decimal labels are canonical, so string equality is vertex equality.
        for j in range(len(incoming), n):
            row = []
            incoming[str(j)] = row
            all_rows.append(row)

        while m:
            if i == len(fields):
                fields = next(chunks)
                i = 0
            count = min(m, (len(fields) - i) // 3)
            end = i + 3 * count
            # Fetch destination lists in bulk. A single key returns the list itself.
            rows = itemgetter(*fields[i + 1:end:3])(incoming)
            if count == 1:
                rows = (rows,)
            pairs = zip(fields[i:end:3], fields[i + 2:end:3])
            # extend returns None, so any consumes all the pairs.
            any(map(list.extend, rows, pairs))
            i = end
            m -= count

        # Replace rows with distances as we go. Stop at 0 even if it has parents.
        cache = incoming.copy()
        cache["0"] = 0
        result = visit(incoming[str(n - 1)], cache)
        answers.append("INF" if result is None else str(result))
        any(map(list.clear, all_rows[:n]))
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
