"""Word feedback. Run from repository root with the eyeloop Python and assertions."""
import hashlib
import json
from pathlib import Path
import sys
import time
from collections import Counter, defaultdict
from functools import lru_cache

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "W753"))
import trial as old
import certificate as independent
F = old.F
OUT = Path("results/work/W828")
BULK = Path("generated/work_W828")
LIMIT = 2_000_000


def save(name, value):
    data = json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n"
    assert len(data.encode()) < 2**20
    (OUT / name).write_text(data)


def inputs():
    wires = F.eyes()
    other = dict(independent.packets())
    packets = {}
    for frame in F.frames(max(map(len, wires))-1):
        packet = F.unmask(frame, wires)
        assert tuple(other[frame[0]]) == packet
        packets[frame[0]] = (frame, packet)
    assert len(packets) == len(other) == len({p for f, p in packets.values()}) == 36
    return wires, packets


def menu():
    for lang, key, mode, raw, digits in F.literal_menu():
        chart = {x: (v-raw[" "]) % 82 for x, v in raw.items()}
        for a in (1, -1):
            yield lang, key, mode, a, chart, digits


def encode(text, code, digits, a, n=82):
    # Whole words including an optional last delimiter.
    chunks = text.split(" ")
    h = 0
    z = []
    for w, word in enumerate(chunks):
        letters = [code[ch] for ch in word]
        d = digits[w % len(digits)] + a*h
        z.extend((x+d) % n for x in letters)
        if w+1 < len(chunks):
            z.append(d % n)
        h = sum(letters)
    return bytes(z)


def read(row, code, digits, a):
    inv = {v: x for x, v in code.items()}
    text = []
    w = h = running = 0
    for z in row:
        v = (z - digits[w % len(digits)] - a*h) % 82
        if v not in inv:
            break
        text.append(inv[v])
        if v:
            running = (running + v) % 82
        else:
            h, running = running, 0
            w += 1
    return "".join(text)


def replay(row, lang, key, mode, a):
    # Compute keyed positions from sorted first occurrences. Re-sum from
    # already read characters at each boundary. Test all forward columns.
    alpha = F.K.ALPHA[lang]
    ordered = sorted(alpha, key=(key+alpha).index)
    x = [ordered.index(ch) for ch in alpha]
    if mode == "spread":
        x = [82*j//len(alpha) for j in x]
    x = [v-x[-1] for v in x]
    text, w, h = "", 0, 0
    for z in row:
        vals = [(ord(key[w % len(key)]) + a*h + v) % 82 for v in x]
        if z not in vals:
            break
        ch = alpha[vals.index(z)]
        if ch == " ":
            h = sum(x[alpha.index(c)] for c in text.split(" ")[-1])
            w += 1
        text += ch
    return text


def wire(frame, panel, z):
    _, bank, rule, f, inv = frame
    start = F.T.start_of(*rule)
    header = [bank[74+panel], 66, 5][:start]
    y = [f[t][v] for t, v in enumerate(z)]
    if rule[0] == "SD":
        return F.T.enc_sd(bank, y, start, header)
    return F.T.enc_machine(bank, y, rule[1], header)


class Cap(Exception):
    pass


def check(search, rows, a, capacity, n=82, length=32, limit=LIMIT, deadline=float("inf")):
    """Reserve a branch before attempting a digit. Only emit decision and counters."""
    counts = Counter(branches=0, nodes=0, depth=0)
    tree = hashlib.sha256()

    def charge(w, digit):
        if counts["branches"] >= limit or (counts["branches"] % 1024 == 0
                                          and time.process_time() >= deadline):
            raise Cap
        counts["branches"] += 1
        counts["nodes"] += digit == 0
        counts["depth"] = max(w, counts["depth"])

    try:
        ok = search(rows, a, capacity, n, length, charge, counts, tree)
    except Cap:
        ok = None
    return dict(ok=ok, **counts, proof=tree.hexdigest())


def first(rows, a, cap, n, length, charge, counts, tree):
    """A. Shifted first hits with subset pruning and prefix sums."""
    ends = tuple(map(len, rows))
    sums = []
    for row in rows:
        t = [0]
        for z in row:
            t.append(t[-1]+z)
        sums.append(t)

    @lru_cache(maxsize=40000)
    def segment(i, pos, b):
        j = rows[i].find(bytes([b]), pos)
        if j == -1:
            j = ends[i]
        if not 1 <= j-pos <= length:
            return None
        u = 0
        for z in rows[i][pos:j]:
            u |= 1 << ((z-b) % n)
        return min(j+1, ends[i]), (sums[i][j]-sums[i][pos]-(j-pos)*b) % n, u

    failed = defaultdict(list)

    def visit(pos, history, used, w):
        if pos == ends:
            return True
        bad = failed[pos, history]
        for smaller in bad:
            if smaller & used == smaller:
                counts["equal" if used == smaller else "subset"] += 1
                return False
        for k in range(n):
            charge(w, k)
            tail, h = list(pos), list(history)
            union = used
            for i, t in enumerate(pos):
                if t == ends[i]:
                    continue
                edge = segment(i, t, (k+a*history[i]) % n)
                if edge is None:
                    counts["length"] += 1
                    tree.update(bytes([i, 1]))
                    break
                tail[i], h[i], mask = edge
                union |= mask
                if union.bit_count() > cap:
                    counts["capacity"] += 1
                    tree.update(bytes([i, 2]))
                    break
            else:
                tree.update(b"\xff\x00")
                if visit(tuple(tail), tuple(h), union, w+1):
                    return True
        bad[:] = [old for old in bad if used & old != used]
        bad.append(used)
        return False

    return visit((0,)*len(rows), (0,)*len(rows), 0, 0)


def endpoints(rows, a, cap, n, length, charge, counts, tree):
    """B. Enumerate endpoints by scanning once per active row and node.
    No cache. Keys of the local tables are corrected common digits.
    """
    def visit(active, used, depth):
        if not active:
            return True
        tables = []
        for i, t, h in active:
            rem = rows[i][t:]
            options = {}
            seen = set()
            for r, z in enumerate(rem[:length+1]):
                if r and z not in seen:
                    options[(z-a*h) % n] = r
                seen.add(z)
            if len(rem) <= length:
                for z in set(range(n)) - seen:
                    options[(z-a*h) % n] = len(rem)
            tables.append((i, t, h, options))
        for d in range(n):
            charge(depth, d)
            values, next_active = used.copy(), []
            for i, t, h, options in tables:
                if d not in options:
                    counts["length"] += 1
                    tree.update(bytes((i, 1)))
                    break
                end = t+options[d]
                letters = [(v-d-a*h) % n for v in rows[i][t:end]]
                assert 0 not in letters
                values.update(letters)
                if len(values) > cap:
                    counts["capacity"] += 1
                    tree.update(bytes((i, 2)))
                    break
                if end+1 < len(rows[i]):
                    next_active.append((i, end+1, sum(letters) % n))
            else:
                tree.update(bytes((255, 0)))
                if visit(next_active, values, depth+1):
                    return True
        return False

    return visit([(i, 0, 0) for i in range(len(rows)) if rows[i]], set(), 0)
