"""Fastest maze shortest-path solver.

Strategy (chosen by sliced benchmarks, see CANDIDATES.md):
- A bounded cell BFS out of E first: if E's region is small it either
  reaches S (exact answer) or exhausts without S (-1), which settles
  enclosed-exit mazes without searching the whole grid.  The bound caps
  the waste when E's region is large.
- Otherwise, for open / random-wall mazes, a bitset BFS: the whole
  frontier is one Python int (one bit per cell, newline column kept as a
  wall bit so rows never wrap), expanded with four shifts per level.
  `avail` holds the still-unvisited open cells, so a level is
  expand & avail, then avail ^= frontier.
- Dense / corridor mazes (many walls, or a bitset frontier that stays
  tiny / would need too many levels) use a level-by-level cell BFS over
  a padded bytearray, neighbours unrolled, stopping when E is found.
"""
import os
import sys

# byte -> 1 for wall/newline, 0 for open (cell BFS state)
_CELL = bytes(1 if i in (35, 10) else 0 for i in range(256))
# byte -> '0' for wall/newline, '1' for open (bitset parse via int(..., 2))
_BITS = bytes(48 if i in (35, 10) else 49 for i in range(256))


def _cell_bfs(m, s, e, w, limit=0):
    """Level BFS from s to e on maze bytes m (stride w, newline included).

    Returns the distance, -1 if unreachable, or None if `limit` visited
    cells were exceeded first (only used for the bounded E precheck).
    """
    st = bytearray(b"\x01" * w)
    st += m.translate(_CELL)
    st += b"\x01" * w
    s += w
    e += w
    st[s] = 1
    front = [s]
    d = 0
    seen = 1
    while front:
        d += 1
        nxt = []
        ap = nxt.append
        for p in front:
            n = p - 1
            if not st[n]:
                if n == e:
                    return d
                st[n] = 1
                ap(n)
            n = p + 1
            if not st[n]:
                if n == e:
                    return d
                st[n] = 1
                ap(n)
            n = p - w
            if not st[n]:
                if n == e:
                    return d
                st[n] = 1
                ap(n)
            n = p + w
            if not st[n]:
                if n == e:
                    return d
                st[n] = 1
                ap(n)
        front = nxt
        if limit:
            seen += len(front)
            if seen > limit:
                return None
    return -1


def _precheck(m, e, s, w, limit=700):  # cap: waste stays under ~0.4 ms
    """Bounded BFS out of E on the raw bytes (no state grid built).

    Returns the exact distance if S is reached, -1 if E's whole region
    is exhausted without S, or None once `limit` cells are visited.
    """
    n = len(m)
    seen = {e}
    front = [e]
    d = 0
    while front:
        d += 1
        nxt = []
        ap = nxt.append
        for p in front:
            for q in (p - 1, p + 1, p - w, p + w):
                if q < 0 or q >= n or q in seen:
                    continue
                c = m[q]
                if c == 35 or c == 10:
                    continue
                if q == s:
                    return d
                seen.add(q)
                ap(q)
        front = nxt
        if len(seen) > limit:
            return None
    return -1


def _bit_bfs(m, s, e, w):
    """Bitset BFS; returns distance, -1, or None to fall back to cell BFS."""
    n = len(m)
    avail = int(m.translate(_BITS), 2)
    open_cnt = avail.bit_count()
    f = 1 << (n - 1 - s)
    eb = 1 << (n - 1 - e)
    avail ^= f
    d = 0
    while f:
        d += 1
        f = ((f << 1) | (f >> 1) | (f << w) | (f >> w)) & avail
        if f & eb:
            return d
        avail ^= f
        if (d & 63) == 0:
            fc = f.bit_count()
            if fc < 12 and d <= 256:
                return None
            if 192 <= d <= 320:
                visited = open_cnt - avail.bit_count()
                if fc and d + (open_cnt - visited) // fc > 3000:
                    return None
    return -1


def solve(m):
    """One maze as bytes (rows joined by LF, trailing LF optional)."""
    if not m.endswith(b"\n"):
        m += b"\n"
    c = m.find(b"\n")
    w = c + 1
    s = m.find(b"S")
    e = m.find(b"E")
    n = len(m)
    if n >= 40000:
        # Bounded search out of E (large mazes only, where a full bitset
        # search is dear): settles small E regions exactly.
        r = _precheck(m, e, s, w)
        if r is not None:
            return r
    if n >= 6000:
        if m.count(b"#") * 100 < n * 43:
            r = _bit_bfs(m, s, e, w)
            if r is not None:
                return r
    return _cell_bfs(m, s, e, w)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = None
    try:
        for fn in os.listdir(in_dir):
            if fn.endswith(".in"):
                name = fn
                break
    except OSError:
        pass
    if name is None:
        data = sys.stdin.buffer.read()
        out = None
    else:
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
        out = os.path.join(out_dir, name[:-3] + ".out")
    answers = []
    for m in data.rstrip(b"\n").split(b"\n\n"):
        if m:
            answers.append(str(solve(m)))
    text = "\n".join(answers) + "\n"
    if out is None:
        sys.stdout.write(text)
    else:
        os.makedirs(out_dir, exist_ok=True)
        with open(out, "w") as fh:
            fh.write(text)


if __name__ == "__main__":
    main()
