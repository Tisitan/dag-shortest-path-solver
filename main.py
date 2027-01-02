"""Exact shortest paths from 0 to n-1 in a batch of weighted DAGs."""

import gc

gc.disable()

import os
from _collections import deque
from _operator import itemgetter
from itertools import islice


INF = 10_000_000_000_000


def solve(data):
    _iter = iter
    _next = next
    _type = type
    _list = list
    _int = int
    _len = len
    _str = str
    _zip = zip
    _map = map
    _INF = INF
    _ig = itemgetter
    _extend = list.extend
    _clear = list.clear
    _islice = islice
    consume = deque(maxlen=0).extend
    data_find = data.find

    dlen = _len(data)
    while dlen and data[dlen - 1] == 10:
        dlen -= 1
    end = data_find(b"\n", 16384)
    if end < 0 or end >= dlen:
        end = dlen
    fields = data[0:end].replace(b"\n", b" ").decode("latin-1").split(" ")
    start = end + 1
    flen = _len(fields)
    graphs = _int(fields[0])
    i = 1
    incoming = {}
    all_rows = []
    keys = []
    answers = []
    stack = []
    push = stack.append
    pop = stack.pop

    for g in range(graphs):
        if i == flen:
            end = data_find(b"\n", start + 16384)
            if end < 0 or end >= dlen:
                end = dlen
            fields = data[start:end].replace(b"\n", b" ").decode("latin-1").split(" ")
            start = end + 1
            flen = _len(fields)
            i = 0
        n = _int(fields[i])
        m = _int(fields[i + 1])
        i += 2
        if not m:
            answers.append("INF")
            continue

        cur = _len(all_rows)
        if n > cur:
            for j in range(cur, n):
                k = _str(j)
                row = []
                incoming[k] = row
                all_rows.append(row)
                keys.append(k)

        while m:
            if i == flen:
                end = data_find(b"\n", start + 16384)
                if end < 0 or end >= dlen:
                    end = dlen
                fields = data[start:end].replace(b"\n", b" ").decode("latin-1").split(" ")
                start = end + 1
                flen = _len(fields)
                i = 0
            count = (flen - i) // 3
            if count > m:
                count = m
            e = i + 3 * count
            if count > 1:
                consume(
                    _map(
                        _extend,
                        _ig(*fields[i + 1:e:3])(incoming),
                        _zip(fields[i:e:3], fields[i + 2:e:3]),
                    )
                )
            else:
                incoming[fields[i + 1]].extend((fields[i], fields[i + 2]))
            i = e
            m -= count

        t_edges = incoming[keys[n - 1]]
        if not t_edges:
            answers.append("INF")
        elif _len(t_edges) == 2 and t_edges[0] == "0":
            answers.append(t_edges[1])
        else:
            cache = incoming.copy()
            cache["0"] = 0
            cur_u = None
            row = _iter(t_edges)
            best = _INF
            while True:
                for u in row:
                    w = _next(row)
                    d = cache[u]
                    if d is _INF:
                        continue
                    if _type(d) is _list:
                        if not d:
                            cache[u] = _INF
                            continue
                        push((cur_u, row, best, w))
                        cur_u = u
                        row = _iter(d)
                        best = _INF
                        break
                    c = d + _int(w)
                    if c < best:
                        best = c
                else:
                    if cur_u is None:
                        break
                    cache[cur_u] = best
                    res = best
                    cur_u, row, best, w = pop()
                    if res is not _INF:
                        c = res + _int(w)
                        if c < best:
                            best = c
            answers.append("INF" if best is _INF else _str(best))

        if g + 1 < graphs:
            consume(_map(_clear, all_rows if n == _len(all_rows) else _islice(all_rows, n)))

    return "\n".join(answers) + "\n"


def main():
    source = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    destination = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name, = os.listdir(source)
    fd = os.open(source + "/" + name, os.O_RDONLY)
    size = os.fstat(fd).st_size
    data = os.read(fd, size)
    if len(data) < size:
        chunks = [data]
        rem = size - len(data)
        while rem > 0:
            part = os.read(fd, rem)
            if not part:
                break
            chunks.append(part)
            rem -= len(part)
        data = b"".join(chunks)
    os.close(fd)

    out = solve(data).encode("ascii")
    out_fd = os.open(
        destination + "/" + name[:-3] + ".out",
        os.O_WRONLY | os.O_CREAT | os.O_TRUNC,
        0o644,
    )
    written = os.write(out_fd, out)
    if written < len(out):
        mv = memoryview(out)
        total = len(out)
        while written < total:
            written += os.write(out_fd, mv[written:])
    os.close(out_fd)


if __name__ == "__main__":
    main()
    os._exit(0)
