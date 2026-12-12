"""Run from repository root with python3 -B scripts/work/W545/screen.py."""
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate, groupby
import json
from pathlib import Path
from random import Random
import sys
from time import perf_counter

sys.path.insert(0, 'scripts/work/W060')
from solver import ALPHABET, LENGTHS
sys.path.insert(0, 'scripts')
from corpus import NAMES, triangles

OUT = Path('results/work/W545')
PANELS = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
ATLAS = json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
assert len(ATLAS['rows']) == 18
MASK = [set() for _ in PANELS]
for row in ATLAS['rows']:
    for name, (lo, hi) in zip(row['bodies'], row['coordinates']):
        MASK[PANELS.index(name)].update(range(lo, hi))
assert sum(map(len, MASK)) == 363
START = [[s for s in range(24, n-15) if m.isdisjoint(range(s, s+8))]
         for n, m in zip(LENGTHS, MASK)]
TAG = bytes(map(ALPHABET.index, 'NOITA'))
assert TAG == bytes([13,14,8,19,0])
PROXY = TAG[:-1] + bytes([1])


def rng(arm, case):
    return Random(int.from_bytes(sha256(f'W545|{arm}|{case}'.encode()).digest(), 'big'))


def legal(x):
    return all(a != b for a,b in zip(x,x[1:]))


def load(all_nine=False):
    data = json.loads(Path('data/derived/messages.json').read_text())['messages']
    with open('data/derived/trigrams.csv') as f:
        csv_rows = list(csv.reader(f))[1:]
    expected = []
    bodies = []
    for name in NAMES:
        item = data[name]
        rows = item['rows']
        assert triangles(rows) == item['trigrams']
        values = []
        for j in range(0,len(rows),2):
            u,v = rows[j:j+2]
            # Each physical column supplies one digit to each of two paths.
            for c in range(0,len(u),3):
                top, bottom = u[c:c+3], v[c:c+3]
                paths = [top[:2]+bottom[:1], bottom[1:][::-1]+top[2:]]
                for kind,digits in zip(('up','down'),paths):
                    if digits:
                        assert len(digits)==3
                        word = ''.join(map(str,digits))
                        val = int(word,5)
                        expected.append([name,str(len(values)),str(j//2),kind,word,str(val)])
                        values.append(val)
        assert values == item['values']
        bodies.append(values[1:])
    assert expected == csv_rows and len(expected)==1036
    chart = sorted(set().union(*bodies))
    assert len(chart)==83 and tuple(map(len,bodies))==LENGTHS
    wires = [bytes(map(chart.index,b)) for b in bodies]
    assert all(b[0]==66 and legal(b) for b in wires)
    return wires if all_nine else wires[:8]


def read(x,d):
    return bytes((b-a)%83 for a,b in zip(x,x[1:])) if d else x[1:]


def encode(t,d,head=66):
    return bytes(v%83 for v in accumulate(t,initial=head)) if d else bytes([head])+bytes(t)


def index(t,i):
    ix = defaultdict(list)
    for s in START[i]:
        ix[t[s-1:s+7]].append(s)
    return ix


def scan(w, audit=False):
    # rows: reader, pair, motif witnesses, forward and reverse four tags
    rows = []
    for d in (0,1):
        for i in range(0,8,2):
            a,b = (read(x,d) for x in w[i:i+2])
            u,v = index(a,i),index(b,i+1)
            motifs = sorted((s,t) for key in u.keys() & v.keys() for s in u[key] for t in v[key])
            seams = [[x[-k:]+y[:5-k] for k in range(1,5)] for x,y in ((a,b),(b,a))]
            if audit:
                assert (motifs,seams) == replay(w,i,d)
            rows.append((d,i//2+1,motifs,seams))
    return rows


def replay(w,i,d):
    # Independent clock labels, mask by interval intersections, sorted merge.
    pool = []
    for p in (i,i+1):
        x = w[p]
        spans = [ab for row in ATLAS['rows'] for n,ab in zip(row['bodies'],row['coordinates'])
                 if n==PANELS[p]]
        for s in range(1,len(x)-7):
            if s<24 or len(x)-(s+8)<8 or any(s<b and a<s+8 for a,b in spans):
                continue
            word = tuple((x[j]+83-x[j-1])%83 if d else x[j] for j in range(s,s+8))
            pool.append((word,p,s))
    hits = []
    for _,g in groupby(sorted(pool),lambda t:t[0]):
        g = list(g)
        hits.extend((s,t) for _,p,s in g for _,q,t in g if p<q)
    seams = []
    for x,y in (w[i:i+2],w[i:i+2][::-1]):
        tags = []
        for k in range(1,5):
            out = []
            for part in (x[-k-1:],y[:6-k]):
                back = [part[0]]
                for r in part[1:]:
                    val = next(z for z in range(83) if (z+d*back[-1])%83==r)
                    out.append(val)
                    back.append((val+d*back[-1])%83)
                assert bytes(back)==part
            tags.append(bytes(out))
        seams.append(tags)
    return sorted(hits),seams


def score(rows,tag):
    return [[sum(bool(m) and tag in edges[o] for r,_,m,edges in rows if r==d)
             for d in (0,1)] for o in (0,1)]


def rotations(x):
    t = x[1:]
    return [x[:1]+t[k:]+t[:k] for k in range(len(t)) if legal(x[:1]+t[k:]+t[:k])]


def trial(w,tag,arm,case,n):
    rows = scan(w,True)
    f,r = score(rows,tag)
    options = list(map(rotations,w))
    cuts,tags = rng(arm+'-cuts',case),rng(arm+'-tags',case)
    hist = [Counter(),Counter()]
    components = [Counter(),Counter()]
    for j in range(n):
        rotated = scan([cuts.choice(opt) for opt in options],j==0)
        random_tag = bytes(tags.sample(range(83),5))
        for h,(packet,key) in enumerate(((rotated,tag),(rows,random_tag))):
            a,b = score(packet,key)
            hist[h][max(a)] += 1
            components[h]['any_forward_tag'] += any(key in edge[0] for _,_,_,edge in packet)
            components[h]['any_motif'] += any(m for _,_,m,_ in packet)
            components[h]['reverse_positive'] += max(b)>0
    p = [(1+sum(v for k,v in counter.items() if k>=max(f)))/(1+n) for counter in hist]
    call = max(f)>max(r) and min(p)<=.025 and max(p)<=.05
    return dict(forward=f,reverse=r,cuts=list(map(len,options)),hist=hist,components=components,
                p=p,call=call)


def plant(d,case):
    rand = rng('plant'+str(d),case)
    pair,k = case%4,1+(case//4)%4
    i = pair*2
    tag = PROXY if d else TAG
    starts = [rand.choice(START[p]) for p in (i,i+1)]
    motif = bytes(rand.sample(range(d,83),8))
    def fill(n,fix):
        out = []
        for j in range(1,n):
            if j in fix:
                v = fix[j]
            else:
                v = rand.randrange(d,83)
                while not d and v in (out[-1] if out else 66,fix.get(j+1)):
                    v = rand.randrange(83)
            out.append(v)
        return encode(out,d)
    controls = []
    positives = []
    for p,n in enumerate(LENGTHS[:8]):
        fix = {}
        if p in (i,i+1):
            fix.update(enumerate(motif,starts[p-i]))
        neg = fill(n,fix)
        controls.append(neg)
        if p in (i,i+1):
            t = bytearray(read(neg,d))
            if p==i:
                t[-k:] = tag[:k]
                if not d and t[-k-1]==t[-k]:
                    t[-k-1] = rand.choice(sorted(set(range(83))-{t[-k-2],t[-k]}))
            else:
                t[:5-k] = tag[k:]
                if not d and t[5-k]==t[4-k]:
                    t[5-k] = rand.choice(sorted(set(range(83))-{t[4-k],t[6-k]}))
            positives.append(encode(t,d))
        else:
            positives.append(neg)
    for packet in (controls,positives):
        assert all(x[0]==66 and legal(x) and encode(read(x,d),d)==x for x in packet)
        row = scan(packet)[4*d+pair]
        assert tuple(starts) in row[2]
    assert row[3][0][k-1]==tag
    return dict(pair=pair+1,k=k,starts=starts,
                positive=trial(positives,tag,f'pos{d}',case,199),
                negative=trial(controls,tag,f'neg{d}',case,199))


if __name__=='__main__':
    start = perf_counter()
    for a in range(83):
        for b in range(83):
            x = encode(bytes([b]),1,a)
            assert read(x,1)==bytes([b]) and legal(x)==(b!=0)
    controls = [[plant(d,j) for j in range(24)] for d in range(2)]
    for group in controls:
        print([sum(t[key]['call'] for t in group) for key in ('positive','negative')],flush=True)
    time_controls = perf_counter()-start
    (OUT/'controls.json').write_text(json.dumps(controls))
    w = load()
    result = trial(w,TAG,'eye',0,999)
    result['starts'] = list(map(len,START))
    result['detail'] = [dict(reader=d,pair=i,motifs=m,
                             seams=[[''.join(ALPHABET[c] for c in word) for word in side]
                                    for side in edges]) for d,i,m,edges in scan(w,True)]
    result['seconds'] = [time_controls,perf_counter()-start-time_controls]
    print(result)
    (OUT/'screen.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
