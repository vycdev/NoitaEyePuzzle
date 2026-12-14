"""Reproduce the W718 witnesses, W671 receipt and Batch 43 traces. Run from repo root."""
import csv
import hashlib
import json
import re
import sys
import time
import unicodedata
from fractions import Fraction
from pathlib import Path
from string import ascii_uppercase

sys.path.insert(0, 'scripts/work/W718')
from base import A as G, S, P, check_deal, deal, helpers, forward
from precision import build
sys.path.pop(0)
sys.path.insert(0, 'scripts/work/W709')
from w709lib import KEYWORDS
sys.path.pop(0)

# Only this pure helper needed from W721, no NumPy.
y_sd, = helpers('scripts/work/W721/w721lib.py', ('y_sd',))
OUT = Path('results/work/W740')
PRIOR = Path('results/work/W718')
GEN = Path('generated/work_W740')
STOPS = {'D9': (1465118639,), 'D': (278659395, 1914101305)}
NAMES = 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
A_SET = {27: ascii_uppercase+' ', 30: ascii_uppercase+'ÅÄÖ '}
CODES = tuple(tuple(j if mode == 0 else j*82//a for j in range(a))
              for a in A_SET for mode in range(2))
LABELS = ['EN', 'ENspread', 'FI', 'FIspread']
COPY = (*range(29,33), *range(37,50))


class Clock:
    def __init__(self):
        self.start = time.process_time()
        self.wall = time.monotonic()

    def check(self):
        cpu = time.process_time()-self.start
        if cpu >= 1500:
            raise TimeoutError('UNKNOWN, traversal over CPU budget')
        return dict(cpu=round(cpu,4), elapsed=round(time.monotonic()-self.wall,4))


def save(name, value):
    data = json.dumps(value, ensure_ascii=False, indent=1)+'\n'
    assert len(data.encode()) < 2**20
    (OUT/(name+'.json')).write_text(data)


def alphabet(a, word):
    return ''.join(dict.fromkeys(ch for ch in word+A_SET[a] if ch in A_SET[a]))


def book(a):
    title = {27:'english_pg5186',30:'finnish_pg7000'}[a]
    data = Path('data/reference_texts/kalevala_'+title+'.txt').read_text()
    raw = unicodedata.normalize("NFC", data).upper()
    return re.sub('[^'+A_SET[a][:-1]+']+', ' ', raw).strip()


def traces():
    info = check_deal()
    assert G*info['after82']%P == STOPS['D'][1]
    docs = json.loads(Path('data/derived/messages.json').read_text())['messages']
    glyphs = [docs[n]['values'] for n in NAMES]
    seen = [[] for _ in NAMES]
    with open('data/derived/trigrams.csv') as fp:
        for record in csv.DictReader(fp):
            n = NAMES.index(record['message'])
            i = int(record['index'])
            assert i == len(seen[n])
            a,b,c = map(int,record['digits_base5'])
            v = (5*a+b)*5+c
            assert v == int(record['value'])
            seen[n].append(v)
    assert seen == glyphs and all(m[1:3] == [66,5] for m in glyphs)
    for first,l in [(0,24), (6,20)]:
        assert next(i for i,s in enumerate(zip(*glyphs[first:first+3]))
                    if i and len(set(s))>1) == l+1
    assert all(glyphs[0][i]==glyphs[1][i] for i in COPY)
    streams = {}
    for deck in STOPS:
        B = info[deck]
        pos = [B.index(c) for c in range(83)]
        for start in [1,3]:
            paths = []
            for g in glyphs:
                m = g[start:]
                pre = [B[0] if start==1 else 5]+m[:-1]
                ys = [pos[x]-(pos[h]<pos[x]) for x,h in zip(m,pre)]
                assert ys == y_sd(B,g,start)[0]
                assert [B[y+(y>=pos[h])] for y,h in zip(ys,pre)] == m
                paths.append(bytes(ys))
            streams[deck,start] = tuple(paths)
    return glyphs, streams


def bank_list():
    grid = json.loads((PRIOR/'grid_check.json').read_text())
    free = json.loads((PRIOR/'simple.json').read_text())['records'][-1]
    precise = json.loads((PRIOR/'precision.json').read_text())['rows']
    assert grid['columns'][-1]=='seed82'
    entries = {(u,v):([d,i,j],seed,[(u+t*v)%83 for t in range(82)])
               for u,v,d,i,j,_,_,_,seed in grid['rows']}
    assert len(entries)==len(grid['rows'])==166
    rev = free['backwards']
    assert len(rev)==82 and free['triple']==[4,0,1]
    entries['free',] = (free['triple'], rev[-1]['predecessor'], [r['hold'] for r in rev])
    assert len(precise)==len(entries)==167
    for row in precise:
        grid, seed, holds = entries.pop(tuple(row['hold']))
        assert grid == row['grid'] and seed == row['seed']
        yield row, holds, (free if row['hold']==['free'] else None)
    assert not entries


def construct():
    """Forward physical simulation vs backward stream and ordered first-arrival times."""
    clock = Clock()
    receipt = deal(S)
    banks, rows, orders, lens = [], [], set(), []
    xs = [S*pow(G,-k,P)%P for k in range(40000)]
    for case,holds,free in bank_list():
        d,i,j = case['grid']
        x = case['seed']
        n = case['draws']
        assert xs[n]==x
        bins = [((82*d+i)*s+j*P)//(d*P) for s in xs[:n]]
        status,lengths,flat = build(bins,holds)
        assert status=='exact' and len(lengths)==82
        table = []
        cursor = n
        for ri,h in enumerate(holds[::-1]):
            if free:
                record = free['backwards'][81-ri]
                assert record['length']==lengths[ri] and record['predecessor']==x
            x, count, actual = forward(x,83,(Fraction(i,d),Fraction(j,d)),True,h)
            assert count == lengths[ri] and actual == flat[82*ri:82*(ri+1)]
            # In reversed time, largest index of a label is its earliest
            # arrival. Penultimate first arrival is the forced-last cutoff.
            first = [-1]*83
            for k in range(max(cursor-4096,0),cursor):
                first[bins[k]]=k
            ordinal = [label for label in range(83) if label!=h]
            order = sorted(ordinal,key=first.__getitem__,reverse=True)
            cursor = first[order[-2]]
            assert cursor>=0 and x==xs[cursor] and order==actual
            row = bytes(v-(v>h) for v in actual)
            assert row==bytes(ordinal.index(v) for v in order)
            table.append(row)
        assert cursor==0 and x==S and deal(x)==receipt
        if free:
            replay = free['checks']['82']['replay']
            assert hashlib.sha256(bytes(flat).hex().encode()).hexdigest()==replay['order_sha256']
        orders.update(table)
        lens.extend(lengths)
        banks.append(tuple(table))
        rows.append(dict(hold=case['hold'], grid=case['grid'], seed=case['seed'], draws=n,
                         lengths=lengths, sha256=hashlib.sha256(b''.join(table)).hexdigest()))
        clock.check()
    return banks,dict(tables=len(banks), distinct=len(set(banks)),rows=len(lens),
                      distinct_rows=len(orders), draws=sum(lens), minmax=[min(lens),max(lens)],
                      certificates=rows, timing=clock.check())


def inverse(q):
    result = []
    for row in q:
        inv = bytearray(len(q))
        for z,y in enumerate(row):
            inv[y] = z
        result.append(bytes(inv))
    return tuple(result)


def variants(banks):
    for w,table in enumerate(banks):
        rev = inverse(table)
        assert inverse(rev)==table
        for direction in (1,-1):
            for inv in (0,1):
                q,b = (rev,table) if inv else (table,rev)
                yield (w,direction,inv),q[::direction],b[::direction]


def main():
    banks, audit = construct()
    audit['distinct_Q'] = len(set(q for _,q,_ in variants(banks)))
    glyphs, streams = traces()
    audit['panel_lengths'] = list(map(len,glyphs))
    audit['SD_sha256'] = {B+str(c):hashlib.sha256(b''.join(path)).hexdigest()
                          for (B,c),path in streams.items()}
    save('audit',audit)
    print({k:v for k,v in audit.items() if k!='certificates'})


if __name__=='__main__':
    main()
