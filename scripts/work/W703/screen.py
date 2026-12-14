"""W703 primary screen. Run from repository root with python3 -B."""
import base64
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
import random
import time
import zlib

from inputs703 import EN, FI, NAMES, PANELS, Q_MODES, banks, deals, eyes, orders, save, words
from machines import SELECTORS, prepare, decode, render, encrypt_text, naming
from checks import controls

CELLS = list(product(('D9', 'D'), (1, 3), (0, 1)))
AXES = list(product(Q_MODES, (0, 1), SELECTORS, CELLS))


def peak(errors):
    lengths = [[pair[0] for pair in col] for col in zip(*errors)]
    return [max(max(v) for v in lengths), max(min(v) for v in lengths),
            max(min(v[0], v[6]) for v in lengths)]


def update(values, add):
    for j, v in enumerate(add):
        values[j] = max(values[j], v)


def null_decks(deck):
    rng = random.Random(703)
    nulls = []
    for _ in range(99):
        h = list(deck[:74])
        rng.shuffle(h)
        nulls.append(tuple(h) + deck[74:])
    assert len(set(nulls + [deck])) == 100
    return nulls


def canonical(q, sel, length, horizon):
    if sel == 'rank':
        rules = q[1:]
        label = 'r'
    else:
        rules = (q[0],) if sel == 'zero' else tuple(q[t % length % 83] for t in range(horizon))
        label = 't'
    if all(row == rules[0] for row in rules):
        return ('c', rules[0])
    return label, rules


def stats():
    return dict(stop=Counter(), stop_at=Counter(), prefix=[Counter() for _ in NAMES],
                panel_complete=[0]*3, packet_complete=[0]*3, maxes=[0]*3, runs=0)


def record(row, errors, stop):
    row['runs'] += 1
    i, t, r, _ = stop
    row['stop']['pass' if i == 255 else 'top' if r == 0 else '38'] += 1
    row['stop_at'][i] += 1
    update(row['maxes'], peak(errors))
    for j, col in enumerate(zip(*errors)):
        row['prefix'][j].update(k for k, x in col)
        n = sum(x == 255 for _, x in col)
        row['panel_complete'][j] += n
        row['packet_complete'][j] += int(n == 9)


def main():
    begin = time.monotonic()
    decks, origins = deals(), words()
    wlist = list(origins)
    plants = controls(decks)
    tc = time.monotonic()
    print('plants', plants, round(tc-begin, 2), flush=True)
    two = eyes(decks)
    controls_b = null_decks(decks['D'])
    scores = [[0, 0, 0] for _ in range(100)]
    raw = defaultdict(bytearray)
    detail, total = defaultdict(stats), stats()
    best, longest, readings = {}, {}, []
    rules = {f: {} for f in (1, 3)}
    tables, banks_seen, literal = {}, set(), {f: set() for f in rules}
    horizon = max(map(len, two[0]))
    seen_orders = Counter()
    digest = sha256()
    events = null_events = 0
    for wi, w in enumerate(wlist):
        if wi % 100 == 0:
            print(wi, 'words', round(time.monotonic()-tc, 2), flush=True)
        names = [orders(w, a) for a in (EN, FI, FI)]
        for j, opts in enumerate(names):
            seen_orders[NAMES[j]] += len(set(opts))
            for mixed, order in enumerate(opts):
                assert naming(w, (EN, FI, FI)[j], mixed) == order
        for mode in Q_MODES:
            for inv, g, d in banks(w, mode):
                ops = prepare(g, d)
                ids = tuple(tables.setdefault(bytes(q), len(tables)) for q in g)
                banks_seen.add(ids)
                for sel in SELECTORS:
                    for f in rules:
                        key = canonical(ids, sel, len(w), horizon-f)
                        rule_id = rules[f].setdefault(key, len(rules[f]))
                        literal[f].update((rule_id, j, name) for j in range(3) for name in names[j])
                    for label, f, swap in CELLS:
                        axis = (mode, int(inv), sel, (label, f, swap))
                        spec = (wi, AXES.index(axis))
                        traces, errors, stop = decode(two, decks[label], f, swap, ops, sel, len(w))
                        events += sum(map(len, traces))
                        for tr in traces:
                            digest.update(tr + b'\xff')
                        record(total, errors, stop)
                        record(detail[spec[1]], errors, stop)
                        out = raw[(mode, label)]
                        out.extend(stop)
                        for panel in errors:
                            for e in panel:
                                out.extend(e)
                        for i, err in enumerate(errors):
                            for j, (n, x) in enumerate(err):
                                if n > longest.get(j, -1) or x == 255:
                                    texts = []
                                    for mixed, order in enumerate(names[j]):
                                        text = render(traces[i][:n], order, j)
                                        msg = two[0][i]
                                        ct = encrypt_text(text, w, mixed, j, msg[:f],
                                                          decks[label], swap, d, sel, len(w))
                                        assert ct == msg[:f+n]
                                        texts.append(text)
                                    if n > longest.get(j, -1):
                                        best[j] = (spec, PANELS[i], n, x, texts)
                                        longest[j] = n
                                    if x == 255:
                                        readings.append((spec, PANELS[i], j, texts))
                                        print('complete', readings[-1], flush=True)
                        if wi < 12 and label == 'D':
                            update(scores[0], peak(errors))
                            for k, b in enumerate(controls_b, 1):
                                tt, ee, _ = decode(two, b, f, swap, ops, sel, len(w))
                                null_events += sum(map(len, tt))
                                update(scores[k], peak(ee))
    assert total['runs'] == len(wlist)*len(AXES)
    for (mode, label), buf in raw.items():
        assert len(buf) == 58*len(wlist)*24
        packed = zlib.compress(bytes(buf), 9)
        save(f'first_{mode}_{label}.json', dict(
            layout='normalized word index, then axis index restricted to file mode/deck. '
                   '58 bytes: stop panel,t,rank,support; then for each panel EN,FI,spread pairs '
                   '(legal prefix length,next rank). 255 = no failure. Base64 of zlib.',
            axes=[k for k, a in enumerate(AXES) if (a[0], a[3][0]) == (mode, label)],
            data=base64.b64encode(packed).decode()))
    save('registry.json', dict(keys=wlist, origins=list(origins.values()),
                               fields=['word', 'seed_spelling'], panels=PANELS, axes=AXES))
    save('axes.json', detail)
    save('complete.json', readings)
    summary = dict(keywords=len(wlist), normalized_fields=sum(map(len, origins.values())),
                   unique_rows=len(tables), unique_banks=len(banks_seen),
                   effective_schedules={f: len(val) for f, val in rules.items()},
                   effective_literal_schedules={f: len(val) for f, val in literal.items()},
                   orders=seen_orders, plants=plants, events=events, null_events=null_events,
                   total=total, examples=best, trace_digest=digest.hexdigest(),
                   null_scores=scores, plant_seconds=tc-begin,
                   screen_seconds=time.monotonic()-tc)
    save('main.json', summary)
    print(summary, flush=True)


if __name__ == '__main__':
    main()
