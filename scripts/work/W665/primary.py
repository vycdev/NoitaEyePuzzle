"""W665 frozen paired trial. Run from repository root with python3 -B."""
from bisect import bisect_right
from collections import Counter
import hashlib
import itertools
import json
import math
from pathlib import Path
import random
import re
import sys
import time
import unicodedata

sys.path.insert(0, 'scripts/work/W638')
import running
import samples
from work.W214.source import RUNE_EN, ROMAN
from model import SOURCES, TRAIN

OUT = Path('results/work/W665')
BULK = Path('generated/work_W665')
N = (32, 64, 96, 128)
SCORES = ('max', 'E', 'tetragram', 'MFL')
ARMS = ('uniform', 'training', 'shuffle', 'euler')
TEN = {ord(c)-65 for c in 'ETOANIRSHD'}


def save(path, obj):
    path.write_text(json.dumps(obj, sort_keys=True, separators=(',', ':')) + '\n')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rng(arm, rep):
    seed = hashlib.sha256(f'W665|{arm}|{rep}'.encode()).digest()
    return random.Random(int.from_bytes(seed, 'big'))


def english():
    # W372 via W214, restrict the input to EN here.
    book = SOURCES['EN']
    assert digest(book) == 'e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017'
    sections = RUNE_EN.split(book.read_text(encoding='utf-8-sig').split('\nEPILOGUE\n')[0])
    assert sections[1::2] == ROMAN
    result = {}
    for i, section in enumerate(sections[2::2], 1):
        content = section.lstrip().split('\n', 1)[1]
        letters = re.sub('[^A-Z]', '', unicodedata.normalize('NFC', content).upper())
        result[i] = bytes(ord(c)-65 for c in letters)
    return result


def model(book):
    assert list(TRAIN) == list(range(1, 17))
    counts = samples.counts_for({'EN': book})
    counts['FI'] = []  # W638's shared constructor expects both slots
    return running.tables_for(counts)['EN']


def score(seq, table):
    h = Counter(seq)
    terms = (running.term(q, 26, table) for q in zip(seq, seq[1:], seq[2:], seq[3:]))
    return [max(h.values()), h[4], math.fsum(terms)/(len(seq)-3), sum(h[x] for x in TEN)]


def iid(population, n, r):
    return bytes(population[r.randrange(len(population))] for _ in range(n))


def packet(book, pool, n, i, totals):
    pos = rng(f'start-{n}', i).randrange(totals[-1])
    j = bisect_right(totals, pos)
    runo, start = 17+j, pos-(totals[j-1] if j else 0)
    x = book[runo][start:start+n]
    shuf = list(x)
    rng(f'shuffle-{n}', i).shuffle(shuf)
    twin = bytes(samples.EulerSampler(x).draw(rng(f'euler-{n}', i)))
    assert Counter(shuf) == Counter(x) == Counter(twin)
    assert x[::n-1] == twin[::n-1]
    assert Counter(zip(x, x[1:])) == Counter(zip(twin, twin[1:]))
    seq = [x, iid(range(26), n, rng(f'uniform-{n}', i)),
           iid(pool, n, rng(f'training-{n}', i)), bytes(shuf), twin]
    assert all(len(s) == n for s in seq)
    return runo, start, seq


def compare(scores):
    return [int(a>b)*2 + int(a==b) for row in scores[1:] for a,b in zip(scores[0], row)]


def summarize(rows, n, labels, boot='bootstrap'):
    ids = sorted({rid for rid, _ in rows})
    groups = []
    for rid in ids:
        group = [v for k,v in rows if k==rid]
        groups.append([2*len(group), *map(sum, zip(*group))])
    values = [[] for _ in labels]
    for i in range(1999):
        r = rng(f'{boot}-{n}', i)
        denom, *sums = map(sum, zip(*(r.choice(groups) for _ in ids)))
        for v, s in zip(values, sums):
            v.append(s/denom)
    summary = {}
    for key, col, samples_ in zip(labels, zip(*(v for _,v in rows)), values):
        samples_.sort()
        summary[key] = dict(w=col.count(2), t=col.count(1), l=col.count(0),
                            rate=sum(col)/(2*len(col)), ci=[samples_[49],samples_[1949]])
    return summary


def main():
    before = time.process_time()
    book = english()
    train = b''.join(book[i] for i in TRAIN)
    table = model(book)
    result = {'source':digest(SOURCES['EN']), 'lengths':list(map(len, book.values())),
              'training_histogram':[train.count(x) for x in range(26)]}
    labels = [a+'_'+s for a in ARMS for s in SCORES]
    for n in N:
        totals = list(itertools.accumulate(len(book[k])-n+1 for k in range(17,51)))
        draws, rows = [], []
        same = [0]*4
        for i in range(256):
            runo, start, seq = packet(book, train, n, i, totals)
            scores = [score(s, table) for s in seq]
            outcomes = compare(scores)
            assert all(outcomes[j] == 1 for j in (8,9,11,12,13,15))
            for j,s in enumerate(seq[1:]):
                same[j] += s == seq[0]
            draws.append([runo,start,[s.hex() for s in seq],scores])
            rows.append((runo,outcomes))
        path = BULK/f'pairs{n}.json'
        save(path, draws)
        res = dict(starts=totals[-1], runs=Counter(k for k,_ in rows),
                   unique_starts=len({(k,j) for k,j,*_ in draws}), unchanged=same,
                   sha256=digest(path), size=path.stat().st_size,
                   cells=summarize(rows,n,labels))
        print(n, res['starts'], len(res['runs']), same, res['cells']['euler_tetragram'])
        result[n] = res
    print('CPU', time.process_time()-before)
    save(OUT/'paired.json', {str(k):v for k,v in result.items()})


if __name__ == '__main__':
    main()
