"""Full-size controls: planted Kalevala texts (EN/FI) with copied returns and different tails, incompatible
tail plants, and random no-double wires with the Eye equality mask (cost pilot only)."""
import json
import random
import sys
import time
import unicodedata
from collections import Counter

import w748data as d
from w748lib import Instance, GEN
from check import replay_witness

SEED = 748
HEAD = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ'
ALPHA = {'EN': HEAD[:26] + ' ', 'FI': HEAD + ' '}
BOOK = {'EN': 'english_pg5186', 'FI': 'finnish_pg7000'}


def normalize(text, alphabet):
    text = unicodedata.normalize('NFC', text).upper()
    out, space = [], True
    for ch in text:
        if ch in alphabet and ch != ' ':
            out.append(ch); space = False
        elif not space:
            out.append(' '); space = True
    return ''.join(out).strip()


def book(lang):
    raw = (d.MIRROR / f'data/reference_texts/kalevala_{BOOK[lang]}.txt').read_bytes().decode('utf-8')
    return normalize(raw, ALPHA[lang])


def symbols(text, lang):
    """37 symbols: each letter, plus a second variant of the most frequent letters at odd in-word index."""
    alpha = ALPHA[lang]
    freq = [c for c, _ in Counter(c for c in text if c != ' ').most_common()]
    extra = freq[:37 - len(alpha)]
    out, j = [], 0
    for ch in text:
        if ch == ' ':
            out.append(alpha.index(' ')); j = 0; continue
        v = alpha.index(ch)
        if ch in extra and j % 2 == 1:
            v = len(alpha) + extra.index(ch)
        out.append(v); j += 1
    return out


def plant(rng, cell, lang, text, same_bits=True):
    s = cell.start
    nE, nW = 99 - s, 103 - s
    syms = symbols(text, lang)
    o1 = rng.randrange(len(syms) - 400)
    E = syms[o1:o1 + nE]
    o2 = rng.randrange(len(syms) - 400)
    W = E[:50 - s] + syms[o2:o2 + nW - (50 - s)]
    ranks = rng.sample(range(82), 37)
    key = {x: (ranks[x], rng.randrange(2)) for x in range(37)}
    for k in (*range(25, 29), *range(33, 37)):
        t = k - s
        want = key[E[t]][1] if same_bits else 1 - key[E[t]][1]
        W[t] = rng.choice([x for x in range(37) if x != E[t] and key[x][1] == want])
    raw = d.deal(d.STOPS[cell.stop])[1]
    inst = Instance(cell.B, raw, cell.direction, cell.previous(), 3, [[], []], [], 37)
    ge = inst.phys.encode([key[x] for x in E])
    gw = inst.phys.encode([key[x] for x in W])
    copies = [(0, 1, k - s) for k in d.COPY]
    rejoin = all(ge[k - s] == gw[k - s] for k in d.COPY)
    return Instance(cell.B, raw, cell.direction, cell.previous(), 3, [ge, gw], copies, 37), rejoin


def split_plant(rng, cell):
    """Prefix uses symbols 0..24, E1 tail adds 25..36, W1 tail adds 37..48: each one-tail arm fits 37
    ranks with the planted key, the planted key needs 49 for both."""
    s = cell.start
    nE, nW = 99 - s, 103 - s
    cut = 50 - s
    ranks = rng.sample(range(82), 49)
    key = {x: (ranks[x], rng.randrange(2)) for x in range(49)}
    E = [rng.randrange(25) for _ in range(cut)] + [rng.randrange(25, 37) for _ in range(nE - cut)]
    W = E[:cut] + [rng.randrange(37, 49) for _ in range(nW - cut)]
    for k in (*range(25, 29), *range(33, 37)):
        t = k - s
        W[t] = rng.choice([x for x in range(25) if x != E[t] and key[x][1] == key[E[t]][1]])
    raw = d.deal(d.STOPS[cell.stop])[1]
    inst = Instance(cell.B, raw, cell.direction, cell.previous(), 3, [[], []], [], 37)
    ge = inst.phys.encode([key[x] for x in E])
    gw = inst.phys.encode([key[x] for x in W])
    copies = [(0, 1, k - s) for k in d.COPY]
    mk = lambda p: Instance(cell.B, raw, cell.direction, cell.previous(), 3, p, copies, 37)
    return dict(A=mk([ge, gw]), E=mk([ge, gw[:cut]]), W=mk([ge[:cut], gw]))


def null_wires(rng, cell):
    """Random no-double wires with the Eye equality mask (E1/W1 equal c1..24, c29..32, c37..49)."""
    s = cell.start
    B = cell.B
    e = [rng.choice(B)]
    while len(e) < 99:
        e.append(rng.choice([c for c in B if c != e[-1]]))
    w = e[:25]
    for k in range(25, 103):
        if k in d.COPY:
            g = e[k]
            if g == w[-1]:
                return None
        else:
            g = rng.choice([c for c in B if c != w[-1] and (k >= 99 or c != e[k])])
        w.append(g)
    if any(a == b for a, b in zip(w, w[1:])):
        return None
    return e[s:], w[s:]


def run_case(inst, cap_s, cert_name, check=True):
    cert = str(GEN / cert_name)
    t0 = time.time()
    res = inst.run(10**12, cap_s, cert)
    out = dict(status=res['status'], nodes=res['nodes'], cpu=res['cpu'], max_depth=res['max_depth'])
    if res['status'] == 1:
        bits = {r: b for r, b in enumerate(res['bits']) if b >= 0}
        _, used = replay_witness(inst.phys, inst.wires, inst.copies, bits, inst.cap)
        out['used'] = used
    if check and res['status'] in (0, 1):
        v = inst.checker().check(open(cert).read().splitlines())
        assert v == ('WITNESS' if res['status'] == 1 else 'EMPTY')
        out['checked'] = True
    return out


if __name__ == '__main__':
    what = sys.argv[1]
    cap_s = float(sys.argv[2]) if len(sys.argv) > 2 else 60
    rng = random.Random(SEED)
    cells = list(d.cells(3))
    results = []
    if what == 'plants':
        books = {lang: book(lang) for lang in ('EN', 'FI')}
        for c in cells:
            for lang in ('EN', 'FI'):
                for same in (True, False):
                    inst, rejoin = plant(rng, c, lang, books[lang], same)
                    r = run_case(inst, cap_s, 'plant.cert')
                    r.update(cell=c.name, lang=lang, same_bits=same, glyphs_rejoin=rejoin)
                    print(json.dumps(r), flush=True)
                    results.append(r)
    elif what == 'split':
        for c in cells:
            arms = split_plant(rng, c)
            row = dict(cell=c.name)
            for a in ('E', 'W', 'A'):
                row[a] = run_case(arms[a], cap_s, 'split.cert')
            print(json.dumps(row), flush=True)
            results.append(row)
    elif what == 'null':
        for c in cells:
            nw = None
            while nw is None:
                nw = null_wires(rng, c)
            raw = d.deal(d.STOPS[c.stop])[1]
            copies = [(0, 1, k - c.start) for k in d.COPY]
            row = dict(cell=c.name)
            for a in sys.argv[3].split(','):
                cut = 50 - c.start
                p = {'A': [nw[0], nw[1]], 'E': [nw[0], nw[1][:cut]], 'W': [nw[0][:cut], nw[1]]}[a]
                inst = Instance(c.B, raw, c.direction, c.previous(), 3, p, copies, 37)
                row[a] = run_case(inst, cap_s, 'null.cert', check=False)
            print(json.dumps(row), flush=True)
            results.append(row)
            if len(sys.argv) > 4 and len(results) >= int(sys.argv[4]):
                break
    (GEN / f'controls_full_{what}.json').write_text(json.dumps(results) + '\n')


def null_nine(rng, cell):
    """Random no-double wires for all nine panels with the Eye sharing structure (raw indices)."""
    B = cell.B
    lens = [99, 103, 118, 102, 137, 124, 119, 120, 114]

    def extend(w, n, avoid=None):
        while len(w) < n:
            k = len(w)
            ch = [c for c in B if c != w[-1] and (avoid is None or k >= len(avoid) or c != avoid[k])]
            w.append(rng.choice(ch))
        return w
    base = [0, 66, 5]
    e1 = extend(base[:], 99)
    r = null_wires(rng, cell)
    if r is None:
        return None
    s = cell.start
    e1 = list(cell.B[:0]) + [0] * s + r[0]
    w1 = [0] * s + r[1]
    e1[1:3] = [66, 5]; w1[1:3] = [66, 5]
    if e1[3] in (5,) or w1[3] == 5:
        return None
    e2 = extend(e1[:25], 118, e1)
    w2 = extend(base[:], 102)
    e3 = extend(base[:], 137)
    w3 = extend(base[:], 124)
    e4 = extend(e3[:10], 119, e3)
    w4 = extend(e4[:21], 120, e4)
    e5 = extend(e4[:21], 114, w4)
    ws = [e1, w1, e2, w2, e3, w3, e4, w4, e5]
    if any(a == b for w in ws for a, b in zip(w[1:], w[2:])):
        return None
    return [w[s:] for w in ws]


def run_null_nine(cap_s, ncells, arms_s, copy=True):
    rng = random.Random(SEED + 1)
    out = []
    for c in list(d.cells(3))[:ncells]:
        nw = None
        while nw is None:
            nw = null_nine(rng, c)
        raw = d.deal(d.STOPS[c.stop])[1]
        copies = [(0, 1, k - c.start) for k in d.COPY] if copy else []
        row = dict(cell=c.name)
        for a in arms_s.split(','):
            p = nw if a == 'N' else nw[:2]
            inst = Instance(c.B, raw, c.direction, c.previous(), 3, p, copies, 37)
            row[a] = run_case(inst, cap_s, 'null9.cert', check=False)
        print(json.dumps(row), flush=True)
        out.append(row)
    return out


if __name__ == '__main__' and sys.argv[1] == 'null9':
    run_null_nine(float(sys.argv[2]), int(sys.argv[3]), sys.argv[4], copy=(len(sys.argv) < 6))
