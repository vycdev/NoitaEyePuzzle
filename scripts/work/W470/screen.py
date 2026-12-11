"""From repo root: python3 -B scripts/work/W470/screen.py"""
import csv
import hashlib
import itertools
import json
from pathlib import Path
import random
import sys
import time
from collections import Counter
from matching import certificate, subset

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import corpus
from cyclic_pool_pair_bound import pair_witness

OUT = Path('results/work/W470')


def load():
    data = corpus.load()
    rows = {n: [] for n in corpus.NAMES}
    with open('data/derived/trigrams.csv') as f:
        for t in csv.DictReader(f):
            r = rows[t['message']]
            assert int(t['index']) == len(r)
            assert int(t['digits_base5'], 5) == int(t['value'])
            r.append(int(t['value']))
    bodies = []
    for n, r in rows.items():
        assert r == data[n]['values'] == [t['value'] for t in corpus.triangles(data[n]['rows'])]
        bodies.append(r[1:])
    labels = sorted(set(sum(bodies, [])))
    assert len(labels) == 83 and all(r[0] == 66 and clean(r) for r in bodies)
    return bodies, labels


def clean(r):
    return all(x != y for x, y in zip(r, r[1:]))


def rng(arm, i):
    return random.Random(int(hashlib.sha256(f'W470|{arm}|{i}'.encode()).hexdigest(), 16))


def shuffle(prefix, tail, g):
    while True:
        g.shuffle(tail)
        if tail[0] != prefix[-1] and clean(tail):
            return prefix + tail


def null(bodies, i):
    g = rng('null', i)
    packet = [shuffle(r[:24], r[24:], g) for r in bodies]
    for r, s in zip(bodies, packet):
        assert r[:24] == s[:24] and Counter(r) == Counter(s) and clean(s)
    return packet


def control(bodies, labels, i):
    g = rng('control', i)
    for attempt in itertools.count(1):
        chosen = g.sample([x for x in labels if x != 66], 14)
        pairs = sorted(tuple(sorted(p)) for p in zip(chosen[::2], chosen[1::2]))
        special = dict(pairs)
        singles = sorted(set(labels)-set(chosen))
        tokens = singles + list(special)
        tape = []
        for r in bodies:
            head = [66]
            while len(head) < 24:
                x = g.choice(tokens)
                if x != head[-1]:
                    head.append(x)
            tail = list(special)*4 + g.choices(singles, k=len(r)-52)
            tape.append(shuffle(head, tail, g))

        def expand(alt):
            result = []
            for row in tape:
                phase = {a: g.randrange(2) for a in special}
                output = []
                for x in row:
                    if x in special:
                        bit = phase[x] if alt else g.randrange(2)
                        phase[x] ^= 1
                        output.append(special[x] if bit else x)
                    else:
                        output.append(x)
                result.append(output)
            return result
        arms = [expand(True), expand(False)]
        if all(sorted(set(sum(packet, []))) == labels for packet in arms):
            break
    back = {b: a for a, b in pairs}
    for packet in arms:
        for r, s, t in zip(bodies, packet, tape):
            assert len(s) == len(r) and s[0] == 66 and clean(s) and clean(t)
            assert [back.get(x, x) for x in s] == t
            assert all(t[24:].count(a) == 4 for a in special)
    return pairs, arms, attempt


def index(row, labels):
    # For each repeated label intersect all open gaps between consecutive uses.
    positions = {x: [] for x in labels}
    for i, x in enumerate(row):
        positions[x].append(i)
    possible = {}
    counts = {}
    for x, p in positions.items():
        counts[x] = len(p)
        options = set(labels)
        for i, j in zip(p, p[1:]):
            options.intersection_update(row[i+1:j])
        possible[x] = options
    return counts, possible


def graphs(rows, labels):
    panels = [index(r, labels) for r in rows]
    dev, test, exposed, strict, eligible, initial = [], [], [], [], [], []
    for a, b in itertools.combinations(labels, 2):
        edge = (a, b)
        d = sum(c[a] >= 2 and c[b] >= 2 for c, _ in panels[:6]) >= 2
        h = (sum(c[a] > 0 and c[b] > 0 for c, _ in panels[6:]) >= 2 and
             sum(max(0, c[a]+c[b]-1) for c, _ in panels[6:]) >= 8)
        if d:
            eligible.append(edge)
            if h:
                exposed.append(edge)
        if all(b in p[a] and a in p[b] for _, p in panels[:6]):
            initial.append(edge)
            if d:
                dev.append(edge)
            if all(b in p[a] and a in p[b] for _, p in panels[6:]):
                strict.append(edge)
                if d and h:
                    test.append(edge)
    return dict(dev=dev, test=test, exposed=exposed, strict=strict,
                eligible=eligible, initial=initial)


def project(rows, a, b):
    return [[x for x in r if x == a or x == b] for r in rows]


def audit(rows, labels, graph, full):
    # Direct projections and literal forecasts independent of open-gap intersections.
    check = {k: [] for k in graph}
    for e in itertools.combinations(labels, 2):
        a, b = e
        if not full and sum(r.count(a) >= 2 and r.count(b) >= 2 for r in rows[:6]) < 2:
            continue
        seq = project(rows, a, b)
        d = sum(min(r.count(a), r.count(b)) >= 2 for r in seq[:6]) >= 2
        h = (sum(len(set(r)) == 2 for r in seq[6:]) >= 2 and
             sum(len(r[1:]) for r in seq[6:]) >= 8)
        if d:
            check['eligible'].append(e)
            if h:
                check['exposed'].append(e)
        if all(clean(r) for r in seq[:6]):
            check['initial'].append(e)
            if d:
                check['dev'].append(e)
            if all(clean(r) for r in seq[6:]):
                check['strict'].append(e)
                if d and h:
                    check['test'].append(e)
    for k in graph:
        if full or k not in ('initial', 'strict'):
            assert check[k] == graph[k], k


def screen(packet, labels, full=False):
    rows = [r[24:] for r in packet]
    graph = graphs(rows, labels)
    audit(rows, labels, graph, full)
    stats = {}
    for k, edges in graph.items():
        if full or k in ('dev', 'test'):
            c = certificate(edges)
            if k in ('dev', 'test'):
                assert subset(edges) == c['size']
            stats[k] = c
    if full:
        for k in ('initial', 'strict', 'dev', 'test'):
            stats[k]['all'] = graph[k]
        stats['forecasts'] = [dict(pair=e, projections=project(rows, *e)) for e in graph['dev']]
        assert graph['strict'] == [e for e in itertools.combinations(labels, 2)
                                   if pair_witness(rows, *e) is None]
    return stats, graph


def main():
    start = time.monotonic()
    bodies, labels = load()
    controls = []
    for i in range(24):
        pairs, packets, attempt = control(bodies, labels, i)
        row = dict(case=i, planted=pairs, attempt=attempt)
        for arm, packet in zip(('alt', 'fair'), packets):
            stats, graph = screen(packet, labels)
            row[arm] = dict(stats, retained=len(set(pairs) & set(graph['test'])),
                            selected=len(set(pairs) & set(stats['test']['pairs'])),
                            opportunities=len(set(pairs) & set(graph['exposed'])))
        controls.append(row)
    eye, _ = screen(bodies, labels, True)
    nulls = []
    for i in range(399):
        stats, graph = screen(null(bodies, i), labels)
        nulls.append([len(graph[k]) for k in ('dev','test')] +
                     [stats[k]['size'] for k in ('dev','test')])
    p = (1 + sum(r[-1] >= eye['test']['size'] for r in nulls))/400
    result = dict(lengths=list(map(len, bodies)), labels=labels, eye=eye, p=p, controls=controls,
                  null_columns=['dev_edges','test_edges','dev_size','test_size'], nulls=nulls,
                  seconds=time.monotonic()-start)
    (OUT/'screen.json').write_text(json.dumps(result, indent=1)+'\n')
    print({k: (v['edges'],v['size']) for k,v in eye.items() if isinstance(v,dict)}, p)
    print(Counter(map(tuple,nulls)),result['seconds'])


if __name__ == '__main__':
    main()
