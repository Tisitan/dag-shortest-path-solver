"""Exact shortest paths from 0 to n-1 in a batch of weighted DAGs."""

import gc

gc.disable()

import os
from _collections import deque
from _operator import itemgetter


FINF = float("inf")


def _dfs(
    cache,
    row,
    push,
    pop,
    _next=next,
    _type=type,
    _list=list,
    _float=float,
    _FINF=FINF,
    _iter=iter,
):
    cur_u = None
    best = _FINF
    while True:
        for u in row:
            w = _next(row)
            d = cache[u]
            if d is None:
                continue
            if _type(d) is _list:
                if not d:
                    cache[u] = None
                    continue
                push((cur_u, row, best, w))
                cur_u = u
                row = _iter(d)
                best = _FINF
                break
            c = d + _float(w)
            if c < best:
                best = c
        else:
            if cur_u is None:
                return best
            if best is _FINF:
                cache[cur_u] = None
                cur_u, row, best, w = pop()
            else:
                cache[cur_u] = best
                c = best
                cur_u, row, best, w = pop()
                c += _float(w)
                if c < best:
                    best = c


def solve(data):
    _iter = iter
    _int = int
    _len = len
    _zip = zip
    _map = map
    _min = min
    _sum = sum
    _FINF = FINF
    _ig = itemgetter
    _extend = list.extend
    _clear = list.clear
    consume = deque(maxlen=0).extend
    data_find = data.find
    dfs = _dfs

    dlen = _len(data)
    while dlen and data[dlen - 1] == 10:
        dlen -= 1
    end = data_find(b"\n", 16384)
    if end < 0 or end >= dlen:
        end = dlen
    fields = data[0:end].replace(b"\n", b" ").split(b" ")
    start = end + 1
    flen = _len(fields)
    graphs = _int(fields[0])
    i = 1
    incoming = {}
    all_rows = []
    answers = []
    stack = []
    push = stack.append
    pop = stack.pop

    for g in range(graphs):
        if i == flen:
            end = data_find(b"\n", start + 16384)
            if end < 0 or end >= dlen:
                end = dlen
            fields = data[start:end].replace(b"\n", b" ").split(b" ")
            start = end + 1
            flen = _len(fields)
            i = 0
        n = _int(fields[i])
        m = _int(fields[i + 1])
        i += 2
        if not m:
            answers.append(b"INF")
            continue
        if m == 1:
            if i == flen:
                end = data_find(b"\n", start + 16384)
                if end < 0 or end >= dlen:
                    end = dlen
                fields = data[start:end].replace(b"\n", b" ").split(b" ")
                start = end + 1
                flen = _len(fields)
                i = 0
            if fields[i] == b"0" and fields[i + 1] == b"%d" % (n - 1):
                answers.append(fields[i + 2])
            else:
                answers.append(b"INF")
            i += 3
            continue

        cur = _len(all_rows)
        if n > cur:
            for j in range(cur, n):
                row = []
                incoming[b"%d" % j] = row
                all_rows.append(row)

        while m:
            if i == flen:
                end = data_find(b"\n", start + 16384)
                if end < 0 or end >= dlen:
                    end = dlen
                fields = data[start:end].replace(b"\n", b" ").split(b" ")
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

        t_edges = all_rows[n - 1]
        if not t_edges:
            answers.append(b"INF")
        elif n == 2:
            answers.append(
                t_edges[1]
                if _len(t_edges) == 2
                else b"%d" % _min(_map(_int, t_edges[1::2]))
            )
        else:
            tail_ws = None
            if _len(t_edges) == 2:
                u = t_edges[0]
                if u == b"0":
                    answers.append(t_edges[1])
                    t_edges = None
                else:
                    d = incoming[u]
                    if not d:
                        answers.append(b"INF")
                        t_edges = None
                    else:
                        ws = [t_edges[1]]
                        wapp = ws.append
                        while _len(d) == 2:
                            wapp(d[1])
                            u = d[0]
                            if u == b"0":
                                answers.append(b"%d" % _sum(_map(_int, ws)))
                                t_edges = None
                                break
                            d = incoming[u]
                        if t_edges is not None:
                            if not d:
                                answers.append(b"INF")
                                t_edges = None
                            else:
                                t_edges = d
                                tail_ws = ws
            if t_edges is not None:
                cache = incoming if g + 1 == graphs else incoming.copy()
                cache[b"0"] = 0.0
                best = dfs(cache, _iter(t_edges), push, pop)
                if best is _FINF:
                    answers.append(b"INF")
                elif tail_ws is None:
                    answers.append(b"%d" % _int(best))
                else:
                    answers.append(b"%d" % (_int(best) + _sum(_map(_int, tail_ws))))

        if g + 1 < graphs:
            consume(_map(_clear, all_rows if n == _len(all_rows) else all_rows[:n]))

    return b"\n".join(answers) + b"\n"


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

    out = solve(data)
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
