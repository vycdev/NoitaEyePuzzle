import hashlib
import json
import random
import sys
from itertools import product, combinations_with_replacement
from pathlib import Path
from time import perf_counter

from wheels import measure, place, modular

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'results/work/W636'
sys.path.insert(0, str(ROOT / 'scripts/work/W426'))
import run as prior


def rng(arm, rep):
    key = f'W636|{arm}|{rep}'.encode()
    return random.Random(int.from_bytes(hashlib.sha256(key).digest(), 'big'))


def eyes():
    packet, count = prior.load_eyes()
    messages = prior.corpus.load()
    for name, body in zip(prior.corpus.NAMES, packet):
        rows = messages[name]['rows']
        raw = []
        for a, b in zip(rows[::2], rows[1::2]):
            for j in range(0, len(a), 3):
                raw.append(a[j]*25+a[j+1]*5+b[j])
                if j+2 < len(a):
                    raw.append(b[j+2]*25+b[j+1]*5+a[j+2])
        assert raw == messages[name]['values'] and raw[1:] == body
    assert count == 3*(sum(map(len, packet))+9)
    return packet


def lists(packet, trim):
    table = [[[] for _ in packet] for _ in range(83)]
    for p, panel in enumerate(packet):
        for x, y in zip(panel[trim:], panel[trim+1:]):
            table[x][p].append(y)
    return table


def verify(packet, trim, table, solutions):
    for p, panel in enumerate(packet):
        wire = panel[trim:]
        for x, rows in enumerate(table):
            assert rows[p] == [wire[i+1] for i in range(len(wire)-1) if wire[i] == x]
        cursor = [s['starts'][p] for s in solutions]
        walk = [wire[0]]
        for _ in wire[1:]:
            x = walk[-1]
            word = solutions[x]['word']
            walk.append(word[cursor[x] % len(word)])
            cursor[x] += 1
        assert walk == wire


def tiny():
    counts = []
    for q, limit in [(2, 3), (3, 2)]:
        universe = [r for l in range(limit+1) for r in product(range(q), repeat=l)]
        cases = checks = 0
        # Each explicit word contributes all its factors up to the test limit.
        masks = {}
        for k in range(1, 3*limit+1):
            masks[k] = []
            for w in product(range(q), repeat=k):
                long = w*(1+limit)
                masks[k].append(({long[s:s+l] for s in range(k) for l in range(limit+1)},
                                 {long[:l] for l in range(limit+1)}))
        masks[0] = [({()}, {()})]
        for rows in combinations_with_replacement(universe, 3):
            s = measure(rows)
            minima = [None, None]
            for k in range(sum(map(len, rows))+1):
                for fixed in range(2):
                    ok = any(set(rows) <= m[fixed] for m in masks[k])
                    assert ok == bool(place(rows, k, fixed))
                    if not fixed:
                        assert ok == modular(rows, k)
                    if ok and minima[fixed] is None:
                        minima[fixed] = k
                    checks += 1
            assert minima == [s['minimum'], s['zero']]
            cases += 1
        counts.append([q, cases, checks])
    return counts


def planted(rep):
    rand = rng('plant', rep)
    size = (2, 3, 5, 8)[rep % 4]
    wheels = [rand.sample([y for y in range(83) if x != y], size) for x in range(83)]
    packet = []
    for n in prior.LENGTHS:
        pos = [rand.randrange(size) if rep % 3 else 0 for _ in wheels]
        panel = [66]
        while len(panel) < n:
            x = panel[-1]
            panel.append(wheels[x][pos[x] % size])
            pos[x] += 1
        packet.append(panel)
    return packet


def shuffled(packet, rep):
    rand = rng('N', rep)
    result = []
    for panel in packet:
        while True:
            new = [panel[0]] + rand.sample(panel[1:], len(panel)-1)
            if all(x != y for x, y in zip(new, new[1:])):
                break
        assert sorted(new) == sorted(panel)
        result.append(new)
    return result


def analyze(packet, trim):
    table = lists(packet, trim)
    answers = [measure(rows) for rows in table]
    verify(packet, trim, table, answers)
    return answers


def summary(answers):
    totals = {key: sum(a[key] for a in answers)
              for key in ('exits', 'support', 'minimum', 'extra')}
    totals.update(fail=sum(bool(a['extra']) for a in answers),
                  zero_fail=sum(a['zero'] is None for a in answers),
                  trials=sum(a['extra']+1 for a in answers))
    return totals


def save(name, value):
    (OUT / (name+'.json')).write_text(json.dumps(value, separators=(',', ':'))+'\n')


def main():
    start = perf_counter()
    controls = dict(tiny=tiny(), plants=[], N=[])
    print(controls['tiny'], flush=True)
    for i in range(24):
        pair = [summary(analyze(planted(i), t)) for t in range(2)]
        assert all(a['extra'] == 0 for a in pair)
        if not i % 3:
            assert not pair[0]['zero_fail']
        controls['plants'].append(pair)
    print('plants pass', perf_counter()-start, flush=True)
    packet = eyes()
    for i in range(99):
        null = shuffled(packet, i)
        controls['N'].append([[x for x, rows in enumerate(lists(null, t))
                               if not measure(rows, True)] for t in range(2)])
    save('controls', controls)
    for t in range(2):
        counts = [len(pair[t]) for pair in controls['N']]
        print(min(counts), max(counts), sum(counts))
        answers = analyze(packet, t)
        print(summary(answers))
        save(('body', 'payload')[t], answers)
    print('elapsed', perf_counter()-start)


if __name__ == '__main__':
    main()
