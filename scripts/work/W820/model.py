"""Printed-card and draw conventions. Run from repository root with python3 -B."""
import hashlib
import itertools as it
import json
from pathlib import Path
from random import Random
import sys
import time

sys.path[:0] = ['scripts/work/' + k for k in ('W732', 'W709', 'W713')]
import common as c
import controls as old
import w709lib as b
import frames
w = c.w
N, P = c.N, c.P
OUT = Path('results/work/W820')
GEN = Path('generated/work_W820')
PAIRS = [(d, s) for d in c.STOPS for s in c.STOPS[d]]
MENU = list(it.product(range(3), w.YRULES, (0, 1)))
BOOKS = list(it.product(range(2), b.CHARTS, b.KEYWORDS))
QS = (2, 4, 8, 16)


def save(name, value):
    data = json.dumps(value, separators=(',', ':'), ensure_ascii=False) + '\n'
    assert len(data.encode()) < 2**20
    (OUT / (name + '.json')).write_text(data)


def rng(arm):
    return Random('820/' + arm)


def label(setting):
    i, (k, f), mode = setting
    return '-'.join((('D9', 'D82', 'D83')[i], k, f, 'FR'[mode]))


def decks():
    d = w.decks()
    assert d == frames.decks() == {k: list(v) for k,v in b.decks().items()}
    assert c.step(c.STOPS['D'][0]) == c.STOPS['D'][1]
    return d


def eyes():
    rows = b.load_wires()
    assert rows == w.load_messages() == w.load_trigrams()
    assert tuple(len(r)-1 for r in rows) == c.LENS
    assert all(r[1:3] == [66, 5] for r in rows)
    frames.check_openings([r[1:] for r in rows], 0)
    return rows


def packets():
    msgs, d = eyes(), decks()
    yield 'eyes', d, msgs
    g = rng('glyphs')
    for i in range(8):
        p = g.sample(range(83), 83)
        yield 'G'+str(i), d, [[r[0]]+[p[x] for x in r[1:]] for r in msgs]
    g = rng('decks')
    for i in range(8):
        ix = g.sample(range(74), 74)
        yield 'B'+str(i), {k:[v[x] for x in ix]+v[74:] for k,v in d.items()}, msgs


def table(lang, chart, word):
    alpha = b.ALPHA[lang]
    book = b.allocation(lang, N, chart)
    return [[i for i,x in enumerate(book) if x == a] for a in alpha]


def rotate(row, j, h, word):
    k = ord(word[(h+j) % len(word)]) % len(row)
    return row[k:]+row[:k]


def named(spec):
    rows = table(*spec)
    return [[rotate(r,j,h,spec[-1]) for j,r in enumerate(rows)] for h in range(8)]


def emit(B, rule, mode, stop, head, text, orders):
    """Spell integer letters by physical deck. Return glyphs and spelling ranks."""
    start = w.start_of(*rule)
    assert len(head) == start
    deck, s = B[:], stop
    if start == 3:
        i = deck.index(head[-1])
        deck[i], deck[0] = deck[0], deck[i]
    out, ranks = list(head), []
    for j in text:
        g = deck[0]
        group = orders[B.index(g) % len(orders)][j]
        s = c.step(s)
        y = group[c.ordinal(s, len(group), mode)]
        ranks.append(y)
        if rule[0] == 'SD':
            r = y + (y >= B.index(g))
            deck[0] = B[r]
        else:
            r = y+1
            deck[0], deck[r] = deck[r], deck[0]
            if rule[1].endswith('U1'):
                deck = [deck[0]]+deck[r+1:]+deck[1:r+1]
        assert deck[0] != g
        out.append(deck[0])
    return out, ranks


def trace(B, rule, msgs):
    """W721 retrieval and physical check even if c2 is changed by a null."""
    start = w.start_of(*rule)
    initial = B[0] if start == 1 else msgs[0][2]
    assert start == 1 or all(r[2] == initial for r in msgs)
    if any(r[start] == initial for r in msgs):
        return None
    ys, fails = w.y_streams(B, msgs, rule)
    assert not any(t is not None for t in fails)
    if start == 1 or initial == 5:
        c.replay(B, rule, ys, msgs)
    out = []
    for msg, row in zip(msgs, ys):
        physical = B[:]
        k = physical.index(initial)
        physical[0], physical[k] = physical[k], physical[0]
        seen = []
        for y, x in zip(row, msg[start:]):
            bar = physical[0]
            seen.append((y,B.index(bar)))
            if rule[0] == 'SD':
                assert [v for v in B if v != bar][y] == x
                physical[0] = x
            else:
                tail = physical[1:]
                assert tail[y] == x
                tail[y] = bar
                if rule[1].endswith('U1'):
                    for _ in range(y+1):
                        tail.append(tail.pop(0))
                physical = [x]+tail
        assert len(seen) == len(msg)-start
        out.append(seen)
    return out


def events(tr, stop):
    tape = c.tape(c.step(stop), max(map(len,tr)))
    return [(y,x,tape[t]) for row in tr for t,(y,x) in enumerate(row)]


def alternate(B, rule, msgs, stop):
    """Derive ranks independently from positions, draw by modular powers."""
    start = w.start_of(*rule)
    seq = []
    for msg in msgs:
        prev = B[0] if start == 1 else msg[2]
        pos = {v:i for i,v in enumerate(B)}
        pos[prev], pos[B[0]] = 0, pos[prev]
        for t, glyph in enumerate(msg[start:]):
            if glyph == prev:
                return None
            if rule[0] == 'SD':
                r = B.index(glyph) - int(B.index(glyph)>B.index(prev))
            else:
                i = pos[glyph]
                assert i and not pos[prev]
                r = i-1
                pos[glyph], pos[prev] = 0,i
                if rule[1].endswith('U1'):
                    pos = {k:1+(v-1-i)%82 if v else 0 for k,v in pos.items()}
            seq.append((r, B.index(prev), stop*pow(16807,t+1,P)%P))
            prev = glyph
    return seq


def visits(B, rule, msgs, stop):
    tr = trace(B,rule,msgs)
    ev = None if tr is None else events(tr,stop)
    assert ev == alternate(B,rule,msgs,stop)
    return tr, ev


def literal(B, setting, msgs, tr, spec, orders, display=True):
    """Check all legal prefixes and the first conflict by re-spelling."""
    i, rule, mode = setting
    stop = PAIRS[i][1]
    lang, chart, word = spec
    start = w.start_of(*rule)
    alpha, book = b.ALPHA[lang], b.allocation(lang,N,chart)
    rows = table(*spec)
    where = [(alpha.index(ch), book[:r].count(ch)) for r,ch in enumerate(book)]
    counts = []
    for k,msg in enumerate(msgs):
        v = msg[start:]
        if tr is None:
            # All first reads are shared in these packets.
            assert v[0] == (B[0] if start == 1 else msg[2])
            counts.append(-1)
            continue
        seq, s, end = [], stop, len(v)
        for t,(y,x) in enumerate(tr[k]):
            j, pos = where[y]
            seq.append(j)
            m = len(rows[j])
            s, u = b.draw_round(s,m)
            if not mode:
                u = m*s//P
            offset = ord(word[(j+x%8)%len(word)])
            if (pos-offset)%m != u:
                end = t
                break
        out, ranks = emit(B,rule,mode,stop,msg[:start],seq,orders)
        assert out[:start+end] == msg[:start+end]
        assert ranks[:end] == [y for y,x in tr[k][:end]]
        if end < len(v):
            assert out[-1] != msg[start+end] and ranks[-1] != tr[k][end][0]
        else:
            assert out == msg
            if display: print('COMPLETE',label(setting),spec,k,''.join(alpha[j] for j in seq))
        counts.append(end)
    return counts


def literals():
    start = time.process_time()
    orders = [named(spec) for spec in BOOKS]
    assert b.check_books()
    result = {}
    for pid,d,msgs in packets():
        hist, full, record = {}, 0, []
        for setting in MENU:
            i, rule, mode = setting
            B = d[PAIRS[i][0]]
            tr,_ = visits(B,rule,msgs,PAIRS[i][1])
            for spec,order in zip(BOOKS,orders):
                sizes = literal(B,setting,msgs,tr,spec,order)
                for k, size in enumerate(sizes):
                    hist[size] = hist.get(size,0)+1
                    full += size == len(msgs[k])-w.start_of(*rule)
                if pid == 'eyes':
                    record.append(sizes)
        result[pid] = dict(hist=hist,complete=full)
        if record:
            result[pid]['first_bad_t_by_setting_book'] = record
    print({k:(max(v['hist']), v['complete']) for k,v in result.items()})
    save('literal', dict(cpu=time.process_time()-start,settings=list(map(label,MENU)),
                         books=BOOKS,distinct_orders=len(set(map(str,orders))), packets=result))


if __name__ == '__main__':
    literals()
