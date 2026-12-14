"""Known W693 programs only. Run from repository root with python3 -B."""
import csv
from collections import Counter
from functools import lru_cache
import hashlib
from itertools import product
import json
from pathlib import Path
import random
import re
import sys
import time
from typing import NamedTuple
import scatter

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'results/work/W693'
sys.path.insert(0, str(ROOT / 'scripts/work/W675'))
import screen as w675  # W675's JSON validator and tail constructor
P, S = 2147483647, 234899046
I = bytes(range(83))
NAMES = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
BOOKS = dict(zip(('ENlast', 'ENfirst', 'FIlast', 'FIfirst'), w675.BOOKS))


class Program(NamedTuple):
    selector: str
    stop: int
    order: str
    start: int
    init: str
    move: str
    direction: str
    evolve: str

    def tag(self):
        return '-'.join(map(str, self))

    def overlap(self):
        return (self.selector == 'rank' and self.stop == 82 and
                self.order == 'number' and self.evolve == 'static' and self.start == 1)


def programs():
    for key in product(('label', 'rank'), (9, 82), ('number', 'deck'),
                       (1, 3), ('reserved', 'frame'), ('swap', 'extract', 'cut'),
                       ('direct', 'inverse'), ('static', 'square')):
        yield Program(*key)


def save(name, value):
    data = (json.dumps(value, indent=2, ensure_ascii=False) + '\n').encode()
    assert len(data) < 2**20
    (OUT / name).write_bytes(data)


@lru_cache(None)
def materials(stop):
    deck, s = list(I), S
    for i in range(82, 82 - stop, -1):
        s = 16807 * s % P
        j = (i*s + P//2) // P
        deck[i], deck[j] = deck[j], deck[i]
    rows = []
    for _ in I:
        tail, s = w675.fy(s, I[1:])
        rows.append(b'\0' + tail)
    return bytes(deck), tuple(rows)


def check_generator():
    receipt = json.loads((ROOT / 'results/work/W671/deck.json').read_text())
    assert (receipt['initial_state'], receipt['p'], receipt['multiplier']) == (S, P, 16807)
    draws = [scatter.state(t) for t in range(1, 83)]
    idx = [scatter.draw(t, 83-t) for t in range(1, 83)]
    assert draws == receipt['raw_draws'] and idx == receipt['j']
    assert draws[-1] == receipt['state_after_shuffle'] == 278659395
    checks = {}
    for stop in (9, 82):
        d, rows = materials(stop)
        assert list(d[-9:]) == receipt['c0_by_id']
        pos, dest = scatter.materials(stop)
        assert d == scatter.inverse(pos)
        assert all(g == scatter.inverse(h) and sorted(g) == list(I) and g[0] == 0
                   for g, h in zip(rows, dest))
        if stop == 82:
            assert list(d) == receipt['deck'] and d == w675.D
            assert rows == tuple(b'\0'+r for r in w675.rows('continue', [I[1:]]*83))
        checks[stop] = dict(state=draws[stop-1], deck=list(d),
                            rows_sha256=hashlib.sha256(b''.join(rows)).hexdigest())
    return checks


def init_deck(d, init, frame):
    deck = list(d)
    if init == 'frame':
        r = deck.index(frame[-1])
        deck[0], deck[r] = deck[r], deck[0]
    return bytes(deck)


@lru_cache(None)
def orient(q, direction):
    if direction == 'direct':
        return q
    a = bytearray(len(q))
    for j, v in enumerate(q):
        a[v] = j
    return bytes(a)


def physical(key, frame, events, encrypt, custom=None):
    """Gather after each physical move. Truncate only on the reserved top."""
    d, rows = materials(key.stop) if custom is None else custom
    deck = list(init_deck(d, key.init, frame))
    labels = {'number': I, 'deck': d, 'framed': deck}[key.order]
    bank = {label: orient(q, key.direction) for label, q in zip(labels, rows)}
    out = bytearray()
    for e in events:
        r = e if encrypt else deck.index(e)
        if r == 0:
            break
        g = deck[r]
        out.append(g if encrypt else r)
        selector = g if key.selector == 'label' else r
        q = bank[selector]
        if key.move == 'swap':
            deck[0], deck[r] = deck[r], deck[0]
        elif key.move == 'extract':
            deck.insert(0, deck.pop(r))
        else:
            assert key.move == 'cut'
            deck = deck[r:] + deck[:r]
        deck = [deck[j] for j in q]
        if key.evolve == 'square':
            bank[selector] = bytes(q[j] for j in q)
        assert deck[0] == g
    return bytes(out), bytes(deck)


def texts():
    for code, path in [('EN', 'english_pg5186'), ('FI', 'finnish_pg7000')]:
        raw = (ROOT / ('data/reference_texts/kalevala_' + path + '.txt')).read_text()
        letters = BOOKS[code+'last'][:-1]
        clean = re.sub('[^' + letters + ']+', ' ', raw.upper())
        yield code, clean[len(clean)//5:-len(clean)//5]


def support(ranks):
    used = set()
    overflow = None
    for i, r in enumerate(ranks):
        used.add(r)
        if overflow is None and len(used) > 37:
            overflow = i
    return len(used), overflow


def literal(ranks, n):
    runs = []
    start = 0
    for t, r in enumerate(ranks):
        if r > n:
            runs.append((start, t))
            start = t + 1
    runs.append((start, len(ranks)))
    return runs[0][1], max(j-i for i, j in runs), runs


def control_cases(key, rng, sources):
    frame = bytes([50, 66, 5][:key.start])
    for name, book in BOOKS.items():
        text = sources[name[:2]]
        i = rng.randrange(len(text)-136)
        sample = text[i:i+136]
        ranks = bytes(book.index(c)+1 for c in sample)
        assert ''.join(book[r-1] for r in ranks) == sample
        yield name, frame, ranks
    yield '37-high', frame, bytes(range(46, 83)) * 2
    yield '38', frame, bytes(range(1, 39))
    yield 'all', frame, I[1:]
    yield 'return', frame, bytes([1, 82, 12, 27, 38, 7])*48


def controls(keys):
    rng = random.Random(693)
    sources = dict(texts())
    n = Counter()
    for k in keys:
        for name, frame, ranks in control_cases(k, rng, sources):
            wire, deck = physical(k, frame, ranks, True)
            assert all(a != b for a, b in zip(wire, wire[1:]))
            if k.init == 'frame':
                assert wire[0] != frame[-1]
            pos = scatter.inverse(deck)
            assert scatter.stream(k, frame, ranks, True) == (wire, pos)
            assert scatter.stream(k, frame, wire, False) == (ranks, pos)
            assert physical(k, frame, wire, False) == (ranks, deck)
            if name in BOOKS:
                assert literal(ranks, len(BOOKS[name]))[0] == len(ranks)
            elif name == '37-high':
                assert support(ranks) == (37, None) and literal(ranks, 30)[0] == 0
            elif name == '38':
                assert support(ranks) == (38, 37)
            elif name == 'all':
                assert support(ranks) == (82, 37)
            elif name == 'return':
                assert len(set(zip(wire, ranks))) > len(set(wire))
                assert max(Counter(wire).values()) >= 4
                for field, value in [('selector', 'rank' if k.selector == 'label' else 'label'),
                                     ('evolve', 'static' if k.evolve == 'square' else 'square')]:
                    other = k._replace(**{field: value})
                    assert scatter.stream(other, frame, wire, False)[0] != ranks
                    n['wrong_'+field] += 1
            n[name] += 1
        top = init_deck(materials(k.stop)[0], k.init, frame)[0]
        for bad, want in [(bytes([top]), b''), (wire[:1]*2, ranks[:1])]:
            assert physical(k, frame, bad, False)[0] == want
            assert scatter.stream(k, frame, bad, False)[0] == want
            n['top'] += 1
    return dict(n)


def packet():
    messages, js = w675.messages()
    other = scatter.from_digits()
    assert messages == other
    return messages, other, dict(messages=js, trigrams=hashlib.sha256(
        (ROOT / 'data/derived/trigrams.csv').read_bytes()).hexdigest())


def crosscheck(k, a, b):
    frame = a[:k.start]
    ranks, deck = physical(k, frame, a[k.start:], False)
    check, pos = scatter.stream(k, b[:k.start], b[k.start:], False)
    assert ranks == check and scatter.inverse(pos) == deck
    encrypted, final = scatter.stream(k, b[:k.start], ranks, True)
    assert pos == final and frame + encrypted == b[:k.start+len(ranks)]
    if len(ranks) != len(a)-k.start:
        assert deck[0] == b[k.start+len(ranks)]
    return ranks


def summarize(keys, rows, messages):
    stats = {}
    for selector in ('label', 'rank'):
        group = [k for k in keys if k.selector == selector]
        if not group:
            continue
        r = [rows[k] for k in group]
        v = [item for z in r for item in z['panels']]
        widths = [item['width'] for item in v if item['top'] is None]
        stats[selector] = dict(
            programs=len(group), w675=sum(k.overlap() for k in group),
            panels=len(v), events=sum(item['size'] for item in v),
            top=sum(item['top'] is not None for item in v),
            packet_width=dict(Counter(z['width'] for z in r)),
            panels_width=dict(sorted(Counter(widths).items())),
            min_by_panel=[min(z['panels'][i]['width'] for z in r) for i in range(9)],
            max_by_panel=[max(z['panels'][i]['width'] for z in r) for i in range(9)],
            latest_overflow_c=max((item['overflow'] for item in v
                                   if item['overflow'] is not None), default=None),
            complete_width37=sum(w <= 37 for w in widths),
            unique_traces=len(set(z['digest'] for z in r)),
            max_runs=[max(item[field] for item in v) for field in ('run27','run30')],
            max_prefixes=[max(item[field] for item in v) for field in ('pre27','pre30')],
            complete_by_size=[sum(item['pre'+str(n)] == len(messages[i])-k.start
                                  for k in group for i,item in enumerate(rows[k]['panels']))
                              for n in (27,30)])
    return stats


def evaluate(keys, stem):
    messages, other, hashes = packet()
    results, readings = {}, []
    for k in keys:
        panels = []
        union = set()
        digest = hashlib.sha256()
        for i, (a, b) in enumerate(zip(messages, other)):
            assert a[0] == materials(k.stop)[0][74+i]
            ranks = crosscheck(k, a, b)
            digest.update(bytes([len(ranks)]) + ranks)
            union.update(ranks)
            width, over = support(ranks)
            # Independent counts, including the first 38th rank as an order statistic.
            firsts = sorted(ranks.index(j) for j in I[1:] if j in ranks)
            assert width == len(firsts) and over == (firsts[37] if width >= 38 else None)
            end = k.start + len(ranks)
            row = dict(panel=NAMES[i], size=len(ranks), width=width,
                       overflow=None if over is None else k.start+over,
                       top=end if end < len(a) else None)
            for n in (27,30):
                prefix, longest, runs = literal(ranks, n)
                assert prefix == next((u for u,x in enumerate(ranks) if x>n), len(ranks))
                row['pre'+str(n)] = prefix
                row['run'+str(n)] = longest
                row['fail'+str(n)] = None if k.start+prefix == len(a) else k.start+prefix
                for lo,hi in runs:
                    if hi-lo >= 20 or hi-lo == len(a)-k.start:
                        for name, book in BOOKS.items():
                            if len(book) == n:
                                readings.append([k.tag(), NAMES[i], name, k.start+lo,
                                                 ''.join(book[r-1] for r in ranks[lo:hi])])
            panels.append(row)
        results[k] = dict(width=len(union), panels=panels, digest=digest.hexdigest())
    with (OUT / (stem + '.csv')).open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['program', 'W675', 'packet_width', *row])
        for k, result in results.items():
            for record in result['panels']:
                writer.writerow([k.tag(), int(k.overlap()), result['width'], *record.values()])
    return dict(hashes=hashes, stats=summarize(keys, results, messages), readings=readings)


def main():
    before = time.monotonic()
    keys = list(programs())
    assert len(set(keys)) == 384 and sum(k.overlap() for k in keys) == 12
    primary = dict(generator=check_generator(), controls=controls(keys))
    mid = time.monotonic()
    print('controls', primary['controls'], flush=True)
    primary.update(evaluate(keys, 'panels'))
    primary['seconds'] = dict(controls=mid-before, eyes=time.monotonic()-mid)
    save('main.json', primary)
    for field in ['stats', 'readings', 'seconds']:
        print(field, primary[field])


if __name__ == '__main__':
    main()
