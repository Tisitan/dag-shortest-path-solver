"""Exact shortest paths from 0 to n-1 in a batch of weighted DAGs."""

import gc

gc.disable()

import os
from _collections import deque
from _operator import itemgetter


INF = 10_000_000_000_000
READ_SIZE = 65536
CHUNK_SIZE = 16384


def _tail_chain(t_edges, incoming):
    """Collapse a unique-predecessor chain ending at target before copying incoming."""
    u = t_edges[0]
    if u == "0":
        return t_edges[1], None, None
    ws = [t_edges[1]]
    wapp = ws.append
    d = incoming[u]
    while len(d) == 2:
        wapp(d[1])
        u = d[0]
        if u == "0":
            return str(sum(map(int, ws))), None, None
        d = incoming[u]
    if not d:
        return "INF", None, None
    return None, d, ws


def main():
    source = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    destination = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name, = os.listdir(source)
    fd = os.open(source + "/" + name, os.O_RDONLY)

    _read = os.read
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
    consume = deque(maxlen=0).extend

    buf = b""
    blen = 0
    bpos = 0
    bfind = buf.find
    eof = False

    def next_fields():
        nonlocal buf, blen, bpos, bfind, eof
        while True:
            if bpos < blen:
                end = bfind(b"\n", bpos + CHUNK_SIZE)
                if end >= 0:
                    toks = buf[bpos:end].decode("latin-1").split()
                    bpos = end + 1
                    if toks:
                        return toks
                    continue
                last_nl = buf.rfind(b"\n", bpos)
                if last_nl >= 0:
                    toks = buf[bpos:last_nl].decode("latin-1").split()
                    bpos = last_nl + 1
                    if toks:
                        return toks
                    continue
                if eof:
                    toks = buf[bpos:].decode("latin-1").split()
                    bpos = blen
                    return toks
                rem = buf[bpos:]
            else:
                if eof:
                    return []
                rem = b""
            raw = _read(fd, READ_SIZE)
            if not raw:
                eof = True
                if rem:
                    toks = rem.decode("latin-1").split()
                    buf = b""
                    blen = 0
                    bpos = 0
                    bfind = buf.find
                    return toks
                return []
            buf = rem + raw if rem else raw
            blen = _len(buf)
            bpos = 0
            bfind = buf.find

    fields = next_fields()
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
            fields = next_fields()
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
                fields = next_fields()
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
        elif n == 2:
            answers.append(
                t_edges[1]
                if _len(t_edges) == 2
                else _str(min(_map(_int, t_edges[1::2])))
            )
        else:
            tail_ws = None
            if _len(t_edges) == 2:
                done_ans, t_edges, tail_ws = _tail_chain(t_edges, incoming)
                if done_ans is not None:
                    answers.append(done_ans)
                    t_edges = None
            if t_edges is not None:
                cache = incoming if g + 1 == graphs else incoming.copy()
                cache["0"] = 0
                cur_u = None
                row = _iter(t_edges)
                best = _INF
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
                            best = _INF
                            break
                        c = d + _int(w)
                        if c < best:
                            best = c
                    else:
                        if cur_u is None:
                            break
                        if best is _INF:
                            cache[cur_u] = None
                            cur_u, row, best, w = pop()
                        else:
                            cache[cur_u] = best
                            res = best
                            cur_u, row, best, w = pop()
                            c = res + _int(w)
                            if c < best:
                                best = c
                if best is _INF:
                    answers.append("INF")
                elif tail_ws is None:
                    answers.append(_str(best))
                else:
                    answers.append(_str(best + sum(_map(_int, tail_ws))))

        if g + 1 < graphs:
            consume(_map(_clear, all_rows if n == _len(all_rows) else all_rows[:n]))

    os.close(fd)
    out = ("\n".join(answers) + "\n").encode("ascii")
    out_fd = os.open(
        destination + "/" + name[:-3] + ".out",
        os.O_WRONLY | os.O_CREAT | os.O_TRUNC,
        0o644,
    )
    written = os.write(out_fd, out)
    if written < _len(out):
        mv = memoryview(out)
        total = _len(out)
        while written < total:
            written += os.write(out_fd, mv[written:])
    os.close(out_fd)
    os._exit(0)


if __name__ == "__main__":
    main()
