"""W687 structural comparison. Run calibration before invoking the Eye stage."""
from collections import Counter
import csv
import ctypes as ct
from itertools import accumulate, product
import json
from pathlib import Path
from random import Random
import sys
import time
import source as s

U, I, P = ct.c_char_p, ct.c_int, ct.POINTER(ct.c_int)
lib = ct.CDLL(str(s.TEMP/'portable.so'))
lib.kf2088_scan.argtypes = [U,U,U,I,U,I,I,P,I,U,U]
lib.kf2088_scan.restype = None
lib.recount.argtypes = [U,P,I,U,I,P]
lib.recount.restype = None
D, SHORT = s.decks()
TAIL = D[74:]
IDENTITY = bytes(range(83))


def frame(rows, tail=TAIL):
    return [bytes([c])+bytes(row) for c,row in zip(tail, rows)]


def observations(packet, width=32):
    seen = set()
    for row in packet:
        for t in range(1, width+1):
            seen.add(row[1:t+1])
    return sorted((len(p)-1,p[-1]) for p in seen)


def traversal(packet, width=32):
    # Lexicographic order means the longest existing match is with the
    # immediately preceding path. Emit only its new suffix.
    columns = [[] for _ in range(width)]
    prev = b''
    for row in sorted(r[1:width+1] for r in packet):
        start = s.lcp(prev,row)
        for t in range(start,len(row)):
            columns[t].append(row[t])
        prev = row
    return columns


def ranks(deck):
    inv = bytearray(83)
    for i,x in enumerate(deck):
        inv[x] = i
    return inv


def actual(packet, decks):
    nodes = observations(packet)
    assert len(nodes) == 179
    clocks, cards = map(bytes,zip(*nodes))
    # Call the original one-deck kernel with identity rank and one
    # card-to-slot map per draw. Thus every maximum is for a single B.
    rename = b''.join(map(ranks,decks))
    stop = I(1)
    out = ct.create_string_buffer(len(decks))
    lib.kf2088_scan(cards,clocks,IDENTITY,1,rename,len(decks),1,ct.byref(stop),1,out,None)
    return list(out.raw)


def independent(packet, decks, width=32):
    columns = traversal(packet,width)
    obs = [(t,c) for t,col in enumerate(columns) for c in col]
    assert sorted(obs) == observations(packet,width)
    stops = (I*width)(*accumulate(map(len,columns)))
    out = (I*len(decks))()
    lib.recount(bytes(c for _,c in obs),stops,width,b''.join(decks),len(decks),out)
    assert min(out) >= 0
    return list(out)


def checked(packet, decks, other=None):
    assert all(len(b)==83 and b[74:]==TAIL and sorted(b)==s.IDENTITY for b in decks)
    scores = actual(packet,decks)
    changed = [bytes([(r[0]+1)%83])+r[1:] for r in packet]
    assert observations(changed) == observations(packet)
    assert actual(changed,decks) == scores
    assert independent(packet if other is None else other,decks) == scores
    return scores


def summarize(x, null):
    exceed = sum(v>=x for v in null)
    return dict(score=x, greater=sum(v>x for v in null), ties=null.count(x),
                numerator=1+exceed, denominator=1+len(null),
                histogram=dict(sorted(Counter(null).items())))


def significant(row):
    return row['numerator']*200 <= row['denominator']


def write(name,data):
    target = s.OUT/(name+'.json')
    target.write_text(json.dumps(data,sort_keys=True,separators=(',',':'))+'\n')


def tiny():
    rng = Random(687)
    ncases = 0
    for n in range(1,11):
        for _ in range(64):
            witness = [None]+[rng.randint(0,1) for i in range(n)]
            costs = {i:(rng.randrange(6),rng.randrange(6)) for i in range(1,n+1)}
            clauses = []
            for j in range(3*n):
                sign = rng.choice([-1,1])
                c = tuple(sign*i for i in rng.sample(range(1,n+1),rng.randint(1,min(n,4))))
                if any(witness[abs(x)] == (x>0) for x in c):
                    clauses.append(c)
            _,opt,_ = s.minimum(clauses,costs)
            brute = min(sum(pair[bits[k-1]] for k,pair in costs.items())
                        for bits in product(range(2),repeat=n)
                        if all(any(bits[abs(x)-1] == (x>0) for x in c) for c in clauses))
            assert brute == opt
            ncases += 1
    return ncases


def pins():
    paths = s.FILES + ['scripts/work/W687/'+x for x in ('primary.py','source.py','build.sh','replay.cpp')]
    return {f:s.digest(f) for f in paths}


def grade(cases):
    cells = {}
    assert len(cases)==128 and [r['i'] for r in cases]==list(range(128))
    for lang in ('EN','FI'):
        for size in (8,16):
            arm = [r for r in cases if r['lang']==lang and r['size']==size]
            assert len(arm)==32
            hits,fp = [sum(significant(r[k]) for r in arm) for k in ('plant','control')]
            cells[lang+str(size)] = dict(hits=hits,flags=fp,passed=hits>=26 and fp<=2)
    return cells


def calibrate():
    t0 = time.perf_counter()
    fixed = pins()
    tests = tiny()
    cases = []
    print('tiny brute force passed',tests,flush=True)
    for i,v in enumerate(s.seeds()[:128]):
        lang = ('EN','FI')[i//64]
        size = (8,16)[(i//32)%2]
        cache = s.TEMP/f'primary-{i}.json'
        if cache.exists():
            saved = s.read(cache)
            # The first uninterrupted shard used the original ARM kernel.
            # Accept only those two known driver hashes, all science inputs
            # unchanged. Independently validate the cached tails again in width.py.
            prior = dict(fixed)
            prior['scripts/work/W687/build.sh']='906c70b0ea78a0385316d6c8784a7699c71ac7337a4c77266c5ce490132eb423'
            prior['scripts/work/W687/primary.py']='fcf7eb2b8e15116aed5f01c27b33d7c3c4b32c9f2eee6d31f262c9e8ffb7d2fe'
            assert saved['files'] in (fixed,prior) and saved['row']['i']==i
            cases.append(saved['row'])
            continue
        rng,a,b,row = s.pair(i,v,lang,size)
        decks = [D]+[s.head(rng,D) for _ in range(999)]
        for field,rows in [('plant',a),('control',b)]:
            x,*null = checked(frame(rows),decks)
            row[field] = summarize(x,null)
        cache.write_text(json.dumps(dict(files=fixed,row=row)))
        cases.append(row)
        if i%8==7:
            print('pairs',i+1,round(time.perf_counter()-t0,2),flush=True)
    cells = grade(cases)
    assert fixed == pins()
    data = dict(cases=cases,cells=cells,tiny=tests,passed=all(r['passed'] for r in cells.values()),
                seconds=time.perf_counter()-t0,files=fixed)
    write('calibration',data)
    print(cells, data['seconds'])


def require_calibration():
    rec = s.read(s.OUT/'calibration.json')
    assert rec['files'] == pins() and rec['passed']
    cells = grade(rec['cases'])
    assert cells == rec['cells'] and all(row['passed'] for row in cells.values())


def eye_packet():
    require_calibration()
    names = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
    raw = s.read('data/derived/messages.json')['messages']
    data = [bytes(raw[n]['values']) for n in names]
    rows = {k:bytearray() for k in names}
    with (s.ROOT/'data/derived/trigrams.csv').open(newline='') as f:
        for r in csv.DictReader(f):
            acc = rows[r['message']]
            assert int(r['index']) == len(acc)
            value = int(r['digits_base5'],5)
            assert int(r['value']) == value
            acc.append(value)
    other = [bytes(rows[k]) for k in names]
    assert data == other and bytes(r[0] for r in data) == TAIL
    assert list(map(len,data)) == [n+1 for n in s.LENGTHS]
    assert s.prefix_lengths([r[1:] for r in data]) == s.PAIRS
    return data,other


def eyes():
    t0 = time.perf_counter()
    packet,other = eye_packet()
    rng = Random(s.seeds()[-1])
    decks = [D,SHORT]+[s.head(rng,D) for _ in range(9999)]
    d,short,*null = checked(packet,decks,other)
    stats = {'D':summarize(d,null),'D9':summarize(short,null)}
    lo,hi = sorted(stats,key=lambda k:stats[k]['numerator'])
    adj = {lo:min(10000,2*stats[lo]['numerator'])}
    adj[hi] = max(adj[lo],stats[hi]['numerator'])
    data = dict(stats=stats,holm_over_10000=adj,credit_D=adj['D']<=100 and d>short,
                nodes=list(map(len,traversal(other))),seconds=time.perf_counter()-t0,
                files={x:s.digest('data/derived/'+x) for x in ('messages.json','trigrams.csv')})
    write('eye',data)
    print(data)


if __name__ == '__main__':
    assert __debug__
    {'calibrate':calibrate, 'eyes':eyes}[sys.argv[1]]()
