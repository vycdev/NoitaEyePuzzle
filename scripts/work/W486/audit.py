"""CSV-only score replay and copy-preserving chart control."""
import csv
import json
from hashlib import sha256
from pathlib import Path
import random
from time import monotonic
from collections import Counter
from itertools import groupby

A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ !"#$%&\'()*+,-./0123456789:;<=>?@[\\]^_`abcdefghijklmno'
K = (12,4,3,8,19,0,19,4)
OUT = Path('results/work/W486')


def read():
    inventory = {66}
    panels = []
    with open('data/derived/trigrams.csv') as f:
        for name, records in groupby(csv.DictReader(f), lambda r:r['message']):
            pairs = []
            for _, row in groupby(records, lambda r:r['row_pair']):
                values = [int(x['digits_base5'], 5) for x in row]
                if not pairs:
                    assert values[1] == 66
                    values = values[2:]
                inventory.update(values)
                pairs.append(values)
            panels.append(pairs)
    return [[list(map(sorted(inventory).index,row)) for row in panel] for panel in panels], sorted(inventory)


def order(row, arm):
    if arm >= 8:
        return row
    if arm >= 4:
        row = row[::-1]
    n = len(row)//2
    return [v for pair in zip(row[:n], row[::-1][:n]) for v in pair] + row[n:len(row)-n]


def transcript(panel, arm):
    parts = []
    total = prev = 0
    for row in panel:
        seq = order(row, arm)
        if arm & 2:
            total = prev = 0
        diff = seq if arm & 1 else [a-b for a,b in zip(seq, [prev]+seq)]
        parts.append(''.join(A[(v-K[(total+i)&7])%83] for i,v in enumerate(diff)))
        total += len(row)
        prev = seq[-1]
    return parts


def longest(s):
    n = top = 0
    for c in s:
        if c.isalpha() or c == ' ':
            n += 1
            if n > top:
                top = n
        else:
            n = 0
    return top


def physical_check(parts, panel, arm, msg, chart):
    # Rebuild a canonical row by placing alternate emissions on opposing sides.
    raw = msg['values'][:2]
    j = old = 0
    for part in parts:
        if arm & 2:
            j = old = 0
        stream = []
        for c in part:
            old = (A.index(c)+K[j%8]+(0 if arm&1 else old))%83
            stream.append(chart[old])
            j += 1
        if arm < 8:
            stream = stream[::2]+stream[1::2][::-1]
            if arm >= 4:
                stream.reverse()
        raw.extend(stream)
    assert len(raw) == len(msg['trigrams'])
    rows = [[None]*len(row) for row in msg['rows']]
    for value, tri in zip(raw, msg['trigrams']):
        for (r,c),d in zip(tri['coordinates'], [25,5,1]):
            assert rows[r][c] is None
            rows[r][c] = value//d%5
    assert rows == msg['rows']


def draw(base, marker, tag, i):
    rng = random.Random(int(sha256(f'W486|{tag}|{i}'.encode()).hexdigest(),16))
    if tag == 'chart':
        ranks = [j for j in range(83) if j != marker]
        shuffled = ranks.copy()
        rng.shuffle(shuffled)
        f = dict(zip(ranks, shuffled))
        f[marker] = marker
        return [[[f[x] for x in row] for row in panel] for panel in base]
    packet = []
    for panel in base:
        while True:
            x = sum(panel, [])
            rng.shuffle(x)
            if marker != x[0] and all(x[j] != x[j-1] for j in range(1,len(x))):
                break
        rows = []
        for row in panel:
            rows.append(x[:len(row)])
            del x[:len(row)]
        packet.append(rows)
    return packet


def main():
    start = monotonic()
    base, chart = read()
    assert len(A) == len(chart) == 83
    msgs = json.loads(Path('data/derived/messages.json').read_text())['messages']
    report = json.loads((OUT/'trial.json').read_text())
    actual, chart_max, diagnostics = '', [], []
    for tag, cases in [('N', range(100)), ('chart', range(1,1000))]:
        for case in cases:
            packet = draw(base, chart.index(66), tag, case) if case else base
            scores = []
            for arm in range(12):
                parts = [transcript(p, arm) for p in packet]
                full = [''.join(rows) for rows in parts]
                scores.append(max(map(longest,full)))
                if not case:
                    seams = Counter()
                    for rows, p, msg in zip(parts, base, msgs.values()):
                        physical_check(rows, p, arm, msg, chart)
                        for x,y in zip(rows, rows[1:]):
                            k = 0
                            for a,b in zip(x[::-1], y):
                                if longest(a+b) != 2:
                                    break
                                k += 1
                            seams[k] += 1
                    ordinary = lambda t: sum(c.isalpha() or c == ' ' for c in t)
                    diagnostics.append(dict(seams=seams, ordinary=sum(map(ordinary,full)),
                        final=sum(ordinary(rows[-1]) for rows in parts)))
                if not case or tag == 'N' and [case,arm] == report['null_winner']:
                    actual += '['+('N' if case else str(arm))+']\n'+'\n'.join(full)+'\n'
            if tag == 'N':
                assert scores == report['arm_scores'][case]
            else:
                chart_max.append(max(scores))
    assert sha256(actual.encode()).hexdigest() == report['sha256']
    result = dict(physical=12*3108, replay_scores=1200, diagnostics=diagnostics,
                  chart_hist=Counter(chart_max), tail1000=1+sum(x>=report['maxima'][0] for x in chart_max),
                  seconds=monotonic()-start)
    print(result)
    (OUT/'audit.json').write_text(json.dumps(result, indent=1)+'\n')


if __name__ == '__main__':
    main()
