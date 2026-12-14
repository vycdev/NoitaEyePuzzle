"""Controls and Eye runs for the both-tails paired machine.
  python -B both_run.py controls
  python -B both_run.py eyes <engine: main|audit> <cap seconds> <tag> [cells]
  python -B both_run.py etail <cap seconds>     (independent audit of W725's E1-tail result, D gather c1/c3)
"""
import itertools as it
import json
import random
import sys
import time

import both
from both import (Cell, COPY, cells, eye_wires, digits, compile_both, job, native, Reference, slots)
from automata import alternate, pack, equivalent
from decision import brute
from model import ALPHA, KEYWORDS, books, encode, literal

GEN = both.GEN
SEED = 748
ORDER = ['D-g-c1-m3', 'D-g-c3-m3', 'D-s-c3-m3']


def ordered():
    cs = list(cells([3]))
    by = {c.name: c for c in cs}
    return [by[n] for n in ORDER] + [c for c in cs if c.name not in ORDER]


def tiny():
    """All pairs of 3-slot rows, m=1..3, two wires with forks/copies and tails of different lengths.
    Exact = W725's brute over every bit table on the FULL wires. Engines must never report empty when
    a table exists; count exact agreements."""
    out = dict(cases=0, feasible=0, main_empty_on_feasible=0, audit_empty_on_feasible=0,
               main_empty=0, audit_empty=0, sep_possible_joint_impossible=0)
    rng = random.Random(SEED)
    jobs_m, jobs_a, exact, sep = [], [], [], []
    for p, q in it.product(list(it.permutations(range(3))), repeat=2):
        for m in (1, 2, 3):
            c = Cell('tiny', 'g', 1, m, bytes(range(4)), (bytes(p), bytes(q)))
            ref = Reference(c, True)
            for _ in range(3):
                # 3 shared, fork at raw 4, copy 5..6, fork 7, copy 8, tails after 9 (end=9)
                def wire(n, base=None):
                    w = [0]
                    while len(w) < n:
                        k = len(w)
                        if base is not None and k < len(base) and (k < 4 or k in (5, 6, 8)):
                            g = base[k]
                        else:
                            g = rng.choice([x for x in range(4) if x != w[-1]])
                        if g == w[-1]:
                            return None
                        w.append(g)
                    return bytes(w)
                e = wire(12)
                wv = wire(13, e) if e else None
                if not e or not wv:
                    continue
                ws = [e, wv]
                kw = dict(split=4, gap=1, length=2, end=9)
                a = both.pack_both(c, ws, **kw)
                b = both.alternate_both(c, ws, toy=True, **kw)
                assert equivalent(a, b)
                cp = (5, 6, 8)
                for n in (1, 2, 3):
                    ex = brute(ref, ws, n, cp)[0]
                    exE = brute(ref, [e, wv[:9]], n, cp)[0]
                    exW = brute(ref, [e[:9], wv], n, cp)[0]
                    exact.append(ex)
                    sep.append(int(exE and exW and not ex))
                    jobs_m.append(job(a, n, 1, 1))
                    jobs_a.append(job(b, n, 1, 1))
    rm = native(jobs_m, False)
    ra = native(jobs_a, True)
    for ex, s, x, y in zip(exact, sep, rm, ra):
        out['cases'] += 1
        out['feasible'] += ex
        out['main_empty'] += x[0] == 0
        out['audit_empty'] += y[0] == 0
        out['main_empty_on_feasible'] += ex and x[0] == 0
        out['audit_empty_on_feasible'] += ex and y[0] == 0
        out['sep_possible_joint_impossible'] += s
    assert out['main_empty_on_feasible'] == 0 and out['audit_empty_on_feasible'] == 0, out
    out['infeasible'] = out['cases'] - out['feasible']
    return out


def plants():
    """Bilingual plants with copied returns and different tails, every cell: small-support (9 letters,
    capacity 9) must stay live; 37-rank keys: the forced first path's projection must stay live."""
    rng = random.Random(SEED)
    small = [0, 0]
    full = 0
    for lang, book, _ in books():
        for c in cells([3]):
            off = rng.randrange(len(book) - 400)
            excerpt = book[off:off + 120]
            key = literal(lang, KEYWORDS[lang], rng.randrange(82))
            letters = 'AIMNOSTU '
            s = ''.join(letters[ALPHA[lang].index(ch) % len(letters)] for ch in excerpt)
            off2 = rng.randrange(len(book) - 400)
            tail = ''.join(letters[ALPHA[lang].index(ch) % len(letters)] for ch in book[off2:off2 + 60])
            right = list(s[:50 - c.start]) + list(tail[:103 - 50])
            for k in (*range(25, 29), *range(33, 37)):
                t = k - c.start
                right[t] = rng.choice([x for x in letters if x != s[t] and key[x][1] ^ key[s[t]][1] == lang])
            ws = [encode(c, i, text, key) for i, text in enumerate((s[:99 - c.start], right))]
            small[int(any(ws[0][k] != ws[1][k] for k in COPY))] += 1
            a, b = compile_both(c, ws)
            assert native([job(a, 9, 5, 3)], False)[0][0] == 1
            assert native([job(b, 9, 5, 3)], True)[0][0] == 1
    for c in cells([3]):
        for eng in (False, True):
            key = {i: (r, int(eng) if i < 19 else rng.randrange(2)) for i, r in enumerate(rng.sample(range(82), 37))}
            s = list(range(19)) + [rng.randrange(19) for _ in range(30)] + list(range(19, 37)) + \
                [rng.randrange(37) for _ in range(99 - c.start - 67)]
            right = s[:50 - c.start] + [rng.randrange(37) for _ in range(103 - 50)]
            for k in (*range(25, 29), *range(33, 37)):
                i = k - c.start
                right[i] = (s[i] + 1) % 19
            ws = [encode(c, i, text, key) for i, text in enumerate((s, right))]
            a, b = compile_both(c, ws)
            v = native([job(b if eng else a, 37, 19, 7, 20)], eng)[0]
            assert v[6] == 1 and v[2] == 1, (c.name, eng, v)
            full += 1
    return dict(small_support_plants=sum(small), small_glyphs_differ_in_copy=small[1], full_37_plants=full)


def eyes(audit, cap_s, tag, pick=None):
    ws = (digits() if audit else eye_wires())[:2]
    rows = []
    for c in ordered():
        if pick and c.name not in pick:
            continue
        a, b = compile_both(c, ws)
        mach = b if audit else a
        base = 10
        t0 = time.time()
        try:
            line = native([job(mach, 37, 19, base, 2_000_000)], audit, cap_s)[0]
        except Exception:
            line = None
        row = dict(cell=c.name, engine='audit' if audit else 'main', layers=len(mach),
                   width=max(map(len, mach)), seconds=round(time.time() - t0, 2), counts=line,
                   status=('TIMEOUT' if line is None else {0: 'EMPTY', 1: 'LIVE', -1: 'CAPPED'}[line[0]]))
        print(json.dumps(row), flush=True)
        rows.append(row)
        (GEN / f'both_{tag}.json').write_text(json.dumps(rows) + '\n')


def etail(cap_s, pick=('D-g-c1-m3', 'D-g-c3-m3')):
    """W725's E1-retained copy machine for D gather c1/c3, built by the independent backward construction
    (alternate, E1 order) and run on the XOR engine: independent of W725's modular-sum pass."""
    ws = digits()[:2]
    rows = []
    for c in ordered():
        if c.name not in pick:
            continue
        a = pack(c, ws)
        b = alternate(c, ws)
        assert equivalent(a, b)
        t0 = time.time()
        try:
            line = native([job(b, 37, 19, 10, 2_000_000)], True, cap_s)[0]
        except Exception:
            line = None
        row = dict(cell=c.name, arm='E1 tail retained', engine='audit(XOR)+backward machine',
                   seconds=round(time.time() - t0, 2), counts=line,
                   status=('TIMEOUT' if line is None else {0: 'EMPTY', 1: 'LIVE', -1: 'CAPPED'}[line[0]]))
        print(json.dumps(row), flush=True)
        rows.append(row)
    (GEN / f'both_etail_{int(cap_s)}.json').write_text(json.dumps(rows) + '\n')


if __name__ == '__main__':
    what = sys.argv[1]
    if what == 'controls':
        t0 = time.time()
        r = dict(tiny=tiny())
        print(json.dumps(r), flush=True)
        r['plants'] = plants()
        r['seconds'] = round(time.time() - t0, 1)
        print(json.dumps(r), flush=True)
        (GEN / 'both_controls.json').write_text(json.dumps(r) + '\n')
    elif what == 'eyes':
        eyes(sys.argv[2] == 'audit', float(sys.argv[3]), sys.argv[4], sys.argv[5].split(',') if len(sys.argv) > 5 else None)
    elif what == 'etail':
        etail(float(sys.argv[2]), *(sys.argv[3:4] and [sys.argv[3].split(',')]))
