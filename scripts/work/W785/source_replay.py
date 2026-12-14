"""Reconstruct the original practice inputs from the seeds without W773/W767 samplers."""
from functools import lru_cache
import json
from time import perf_counter

from inputs import CELLS, E, L, OUT, TMP, W, constraints, rng_for, save
from surgery import components

START = bytes(W.D.index(g) for g in range(83))
BOOK = {lang: bytes(t) for lang, (t, _) in W.TEXT.items()}


@lru_cache(None)
def layout(source, ks):
    eq, neq = constraints(source, ks)
    groups = components(eq)
    panels = []
    for q, n in enumerate(L):
        ids = [min(groups.get((q, c), [(q, c)])) for c in range(1, n+1)]
        diffs = [(i, a-1, b-1) for i, a, j, b in neq if j == q]
        panels.append((ids, diffs))
    return panels


def letters(rng, source, book):
    retries = 0
    for _ in range(200):
        ks = tuple(1+rng.randrange(4) for i in range(3)) + (1,)
        edits = {1: [(0, 24, ks[0]), (0, 32, ks[1])],
                 8: [(6, 20, ks[2]), (6, 27, ks[3])]}
        values = {}
        rows = []
        for j, (ids, diffs) in enumerate(layout(source, ks)):
            for attempt in range(50):
                draft = values.copy()
                for i, c, k in edits.get(j, ()):
                    while True:
                        u = rng.randrange(len(book)-k)
                        if all(book[u+t] != rows[i][c+t] for t in (0, k-1)):
                            break
                    for t in range(k):
                        draft.setdefault(ids[c+t], book[u+t])
                u = rng.randrange(len(book)-len(ids)-1)
                row = bytes([draft.setdefault(x, v) for x, v in zip(ids, book[u:u+len(ids)])])
                if all(rows[i][a] != row[b] for i, a, b in diffs):
                    rows.append(row)
                    values = draft
                    break
                retries += 1
            else:
                break
        else:
            return rows, list(ks), retries
    raise AssertionError("packet retries exhausted")


def emit(rng, law, size, rows):
    slots = range(83)
    reads = rng.sample(slots, size)
    bank = set(reads)
    other = sorted(set(slots) - bank)
    images = rng.sample(other, size)
    rest = sorted(set(slots) - set(images))
    rng.shuffle(rest)
    shuffle = dict(zip(reads + other, images + rest))
    # Work in positions of the 83 named cards. First apply inverse shuffle,
    # then exchange two positions. A read card must finish outside the bank.
    inverse = bytearray(range(256))
    for to, old in shuffle.items():
        inverse[old] = to
    actions = []
    for read in reads:
        move = inverse.copy()
        h = move[read]
        assert h not in bank
        if rng.random() < (0.5 if law == "NC50" else 1):
            while True:
                a, b = rng.sample(slots, 2)
                if (a == h and b in bank) or (b == h and a in bank):
                    continue
                move[shuffle[a]], move[shuffle[b]] = b, a
                break
        actions.append(bytes(move))
    out = bytearray()
    for row in rows:
        loc = START
        for x in row:
            out.append(loc.index(reads[x]))
            loc = loc.translate(actions[x])
    return out


def header():
    plan = []
    for j, n in enumerate(L):
        cells = []
        for c in range(1, n+1):
            eligible = [i for i in range(j)
                        if c <= {(0, 1): 49, (6, 8): 31}.get((i, j), W.SPRE[i, j]+1)]
            copy = next((i for i in eligible if E[i][c] == E[j][c]), None)
            cells.append((copy, eligible))
        plan.append(cells + [(None, [])])
    return plan


def labels(rng, plan):
    rows = []
    for cells in plan:
        row = bytearray()
        for c, (copy, earlier) in enumerate(cells[:-1]):
            if copy is not None:
                row.append(rows[copy][c])
                continue
            banned = {rows[i][c] for i in earlier}
            if c:
                banned.add(row[-1])
            nxt = cells[c+1][0]
            if nxt is not None:
                banned.add(rows[nxt][c+1])
            x = rng.randrange(83)
            while x in banned:
                x = rng.randrange(83)
            row.append(x)
        rows.append(row)
    return b"".join(rows)


def run():
    start = perf_counter()
    manifest = json.loads((OUT/"manifest.json").read_text())["cells"]
    plan = header()
    checks = {}
    for cell in CELLS:
        records = json.loads((TMP/(cell+".json")).read_text())
        checks[cell] = {}
        with (TMP/(cell+".bin")).open("rb") as stream:
            for tag, count in (("ref", 2000), ("check", 300)):
                assert len(records[tag]) == count
                rng = rng_for(cell, tag)
                retries = 0
                for index, (_, _, expected) in enumerate(records[tag]):
                    if cell == "N3":
                        raw = labels(rng, plan)
                        assert not expected
                    else:
                        source, law, lang = cell.split("-")
                        tx, ks, failed = letters(rng, source, BOOK[lang])
                        assert ks == expected, (cell, tag, index)
                        retries += failed
                        glyphs = emit(rng, law, len(W.TEXT[lang][1]), tx)
                        raw = glyphs + b"".join(tx)
                    assert stream.read(len(raw)) == raw, (cell, tag, index)
                assert retries == manifest[cell][tag]["panel_retries"]
                checks[cell][tag] = dict(packets=count, retries=retries)
            assert not stream.read(1)
        print(cell, "passed", flush=True)
    elapsed = perf_counter()-start
    save("source_replay.json", dict(cells=checks, seconds=elapsed))
    print("seconds", elapsed)


if __name__ == "__main__":
    run()
