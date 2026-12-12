"""W478 literal three-stream menu. Run with python3 -B from repo root."""
import csv
import hashlib
import itertools
import json
import random
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, 'scripts')
import corpus

OUT = Path('results/work/W478')
HEAD = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '
ABC = (HEAD + ''.join(chr(i) for i in range(32, 127) if chr(i) not in HEAD))[:83]
WORDS = ('BLOOD', 'WHISKEY', 'SILVER')
MENU = [(''.join(w[0] for w in order) + mode, order, mode)
        for order in itertools.permutations(WORDS) for mode in 'FRI']
STEPS = {'F': [(1, 0), (2, 1), (0, 2)], 'I': []}
STEPS['R'] = STEPS['F'][::-1]


def mix(x, order, mode, inverse, t):
    x = list(x)
    steps = STEPS[mode]
    if inverse:
        for i, j in reversed(steps):
            if max(i, j) < len(x):
                x[i] = (x[i] - x[j]) % 83
    for i, w in enumerate(order[:len(x)]):
        x[i] = (x[i] + (-1 if inverse else 1) * ABC.index(w[t % len(w)])) % 83
    if not inverse:
        for i, j in steps:
            if max(i, j) < len(x):
                x[i] = (x[i] + x[j]) % 83
    return x


def transform(a, order, mode, inverse=True):
    return [v for i in range(0, len(a), 3)
            for v in mix(a[i:i+3], order, mode, inverse, i//3)]


def mul(a, b):
    return [[sum(x*y for x, y in zip(row, col)) % 83
             for col in zip(*b)] for row in a]


def matrices(n, mode):
    ident = [[int(i == j) for j in range(n)] for i in range(n)]
    # Elementary left factors, listed in forward product order.
    factors = {'F': [(0, 2), (2, 1), (1, 0)],
               'R': [(1, 0), (2, 1), (0, 2)], 'I': []}
    a = b = ident
    for i, j in factors[mode]:
        if i >= n or j >= n:
            continue
        shear = [row[:] for row in ident]
        shear[i][j] = 1
        a = mul(a, shear)
        shear[i][j] = -1
        b = mul(shear, b)
    assert mul(a, b) == mul(b, a) == ident
    return a, b


M = {(n, m): matrices(n, m) for n in range(1, 4) for m in 'FRI'}


def encode(text, order, mode):
    streams = [itertools.cycle(ord(c)-65 for c in w) for w in order]
    out = []
    for i in range(0, len(text), 3):
        vec = [[ABC.index(c)+next(stream)] for c, stream in zip(text[i:i+3], streams)]
        out.extend(row[0] for row in mul(M[len(vec), mode][0], vec))
    return out


def verses():
    for book, first in [('english_pg5186', 1110), ('finnish_pg7000', 98)]:
        lines = Path(f'data/reference_texts/kalevala_{book}.txt').read_text().splitlines()
        text = ' '.join(' '.join(lines[first-1:first+119]).upper().split())
        text = ''.join(c for c in text if c in HEAD)
        assert len(text) > 902
        yield ' '.join(text.split())


def controls():
    assert len(set(ABC)) == 83
    books = list(verses())
    checks = pulses = plants = 0
    for _, order, mode in MENU:
        for n in range(1, 4):
            for book in books:
                s = book[:899+n]
                assert len(s) == 899+n
                c = encode(s, order, mode)
                p = list(map(ABC.index, s))
                assert transform(c, order, mode) == p
                assert transform(p, order, mode, False) == c
                plants += 1
            for j in range(n):
                base = list(range(n))
                for v in range(83):
                    p = base[:]
                    p[j] = v
                    c = mix(p, order, mode, False, 0)
                    assert encode(''.join(ABC[u] for u in p), order, mode) == c
                    assert mix(c, order, mode, True, 0) == p
                    assert mix(mix(p, order, mode, True, 0), order, mode, False, 0) == p
                    checks += 1
                    for direct in (0, 1):
                        q = p[:]
                        q[j] = (q[j]+1) % 83
                        a, b = [mix(x, order, mode, direct, 0) for x in (p, q)]
                        assert [(y-x) % 83 for x, y in zip(a, b)] == [
                            row[j] for row in M[n, mode][direct]]
                        pulses += 1
    return dict(plants=plants,rank_cases=checks,unit_impulses=pulses)


def data():
    messages = corpus.load()
    raw = []
    with open('data/derived/trigrams.csv') as f:
        rows = csv.DictReader(f)
        for name in corpus.NAMES:
            msg = messages[name]
            physical = corpus.triangles(msg['rows'])
            assert physical == msg['trigrams']
            col = []
            for t in physical:
                r = next(rows)
                assert (r['message'], int(r['index']), int(r['row_pair']), r['type']) == (
                    name, t['index'], t['row_pair'], t['type'])
                v = int(r['digits_base5'], 5)
                assert v == int(r['value']) == t['value']
                col.append(v)
            assert col == msg['values'] and col[1] == 66
            raw.append(col)
        assert next(rows, None) is None
    chart = sorted({v for row in raw for v in row[1:]})
    assert len(chart) == 83
    return raw, chart, [[chart.index(v) for v in row[2:]] for row in raw]


def shuffle(packet, marker, case):
    rng = random.Random(int(hashlib.sha256(f'W478|N|{case}'.encode()).hexdigest(), 16))
    for row in packet:
        while True:
            x = row[:]
            rng.shuffle(x)
            if x[0] != marker and all(a != b for a,b in zip(x,x[1:])):
                assert sorted(x) == sorted(row)
                yield x
                break


def pulse(row, plain, order, mode):
    for i in range(len(row)):
        x = row[:]
        x[i] = (x[i]+1) % 83
        s = 3*(i//3)
        diff = [0]*len(row)
        diff[s:s+3] = [r[i%3] for r in M[min(3,len(row)-s),mode][1]]
        test = transform(x, order, mode)
        assert test != plain and [(b-a)%83 for a,b in zip(plain,test)] == diff


def score(texts):
    return max(((m.end()-m.start(), -i, -m.start())
                for i,s in enumerate(texts) for m in re.finditer('[A-Za-zÅÄÖ ]+',s)),
               default=(0,0,0))


def main():
    start = time.perf_counter()
    stats = controls()
    raw, chart, packet = data()
    records = []
    null_max = -1
    reads = {}
    for case in range(100):
        p = list(shuffle(packet,chart.index(66),case)) if case else packet
        best = -1
        entries = {}
        for tag, order, mode in MENU:
            texts = []
            for ref, row in zip(raw,p):
                plain = transform(row,order,mode)
                if case == 0:
                    pulse(row,plain,order,mode)
                s = ''.join(ABC[j] for j in plain)
                replay = [ref[0],66]+[chart[j] for j in encode(s,order,mode)]
                assert replay == (ref[:2]+[chart[j] for j in row] if case else ref)
                texts.append(s)
            length, neg_i, neg_pos = score(texts)
            entries[tag] = [length,corpus.NAMES[-neg_i],-neg_pos,
                            sum(c in HEAD for s in texts for c in s),
                            sum(c.isalpha() or c==' ' for s in texts for c in s)]
            if length > best:
                best = length
                winner = tag
            if not case:
                reads[tag] = texts
            elif length > null_max:
                null_max = length
                strongest = (case,tag,texts)
        records.append(dict(case=case,maximum=best,winner=winner,scores=entries))
    reads['null%d_%s'%strongest[:2]] = strongest[2]
    stats.update(alphabet=ABC, payload_lengths=list(map(len,packet)),
                 actual_pulses=18*sum(map(len,packet)), distinct=len(set(map(tuple,reads.values()))),
                 actual_max=records[0]['maximum'],actual_winner=records[0]['winner'],
                 null_winner=strongest[:2],null_max=null_max,
                 tail=sum(r['maximum']>=records[0]['maximum'] for r in records)/100,
                 matrices={str(k):v for k,v in M.items()},seconds=time.perf_counter()-start)
    for name,obj in [('summary',stats),('scores',records),('read',reads)]:
        (OUT/(name+'.json')).write_text(json.dumps(obj,ensure_ascii=False,indent=1)+'\n')
    print(stats)


if __name__ == '__main__':
    main()
