"""Run from repo root with python3 -B after build.sh."""
import csv, ctypes as ct, hashlib, itertools as it, json, random, sys, time
from collections import Counter
from pathlib import Path
sys.path.insert(0,'scripts/work/W117')
from screen import PANELS, NAMES, read_eyes

OUT=Path('results/work/W580')
LIB=ct.CDLL('generated/work_W580/scan.so')
LIB.scan.argtypes=[ct.c_char_p,ct.c_int,ct.c_int,ct.c_char_p,ct.c_char_p]
MODES=list(it.product(range(2),repeat=3))
LABELS=['-'.join(q[i] for q,i in zip([('body','payload'),('F','R'),('min','max')],m)) for m in MODES]

def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W580|{arm}|{i}'.encode()).digest(),'big'))

def save(name,obj):
    data=json.dumps(obj,indent=1)+'\n'
    assert len(data)<2**20
    (OUT/name).write_text(data)

def inputs():
    physical,csv_body,digests=read_eyes()
    assert physical==csv_body
    full={k:[] for k in NAMES}
    with open('data/derived/trigrams.csv') as f:
        for r in csv.DictReader(f):
            full[r['message']].append(int(r['value']))
    raw=[full[k][0] for k in NAMES]
    chart=sorted(set(it.chain(*physical.values())))
    assert len(chart)==83
    bodies=[bytes(chart.index(v)+1 for v in physical[p]) for p in PANELS]
    assert list(map(len,bodies))==[98,102,117,101,136,123,118,119,113]
    assert all(physical[p][0]==66 and legal(b) for p,b in zip(PANELS,bodies))
    return bodies,raw,dict(chart=chart,hashes=digests)

def legal(b):
    return all(a!=c for a,c in zip(b,b[1:]))

def shuffle(b,r):
    while True:
        t=list(b[1:])
        r.shuffle(t)
        x=b[:1]+bytes(t)
        if legal(x): return x

def frame(b,mode):
    drop,rev,_=mode
    return b[drop:][::-1 if rev else 1]

def scan(x,h,sources=False):
    n=len(x)
    g=ct.create_string_buffer(n+1)
    s=ct.create_string_buffer(n*(n+1)) if sources else None
    k=LIB.scan(x,n,h,g,s)
    gaps=list(g.raw[:k])
    if sources: return {j:s.raw[i*n:(i+1)*n] for i,j in enumerate(gaps)}
    return gaps

def encode(s,h):
    marker=bytes([84*h])
    w=s+marker
    last=b''.join(z[-1:] for z in sorted(w[i:]+w[:i] for i in range(len(w))))
    return last.replace(marker,b''),last.index(marker)

def controls():
    counts=[]
    for n in range(8):
        words=list(map(bytes,it.product((1,2,3),repeat=n)))
        for h in range(2):
            expected={x:{} for x in words}
            for w in words:
                x,g=encode(w,h)
                assert g not in expected[x]
                expected[x][g]=w
            for x in words: assert scan(x,h,True)==expected[x]
        counts.append([n,2*len(words),2*(n+1)*len(words)])
    direct=[]
    for i in range(24):
        r=rng('source',i)
        s=bytes(r.randrange(1,(2,6,28,84)[(i//2)%4]) for _ in range(98+i))
        x,g=encode(s,i%2)
        found=scan(x,i%2,True)
        assert found[g]==s
        direct.append([len(s),i%2,g,len(found)])
    save('controls.json',dict(length_columns_gaps=counts,n_high_gap_count=direct))

def evaluate(bodies,raw):
    return [[scan(frame(b,m),m[2]) for b in bodies] for m in MODES]

def scores(grid,raw):
    return [[sum(map(bool,row)),sum(v in g for v,g in zip(raw,row))] for row in grid]

def maxima(rows):
    return list(map(max,zip(*rows)))

def compare(observed,null):
    ranks=[1+sum(y>=x for y in col) for x,col in zip(observed,zip(*null))]
    p=[v/(1+len(null)) for v in ranks]
    adj=[min(1,max(v,2*min(p))) for v in p]
    return dict(observed=observed,plus_one=ranks,p=p,holm=adj,
                calls=[x==9 and a<=.05 for x,a in zip(observed,adj)])

def surrogates(bodies,raw,arm):
    null=[]
    for i in range(199):
        r=rng(arm,i)
        packet=[shuffle(b,r) for b in bodies]
        null.append(maxima(scores(evaluate(packet,raw),raw)))
    return null

def calibration(bodies,raw):
    for arm in ('positive','negative'):
        cases=[]
        for i in range(24):
            r=rng(arm,i)
            mode=MODES[i%8]
            packet=[]
            indices=[]
            for b,v in zip(bodies,raw):
                while True:
                    a=shuffle(b,r)
                    if arm=='positive':
                        x=frame(a,mode)
                        ok=scan(x,mode[2],True)
                        if not ok: continue
                        v=r.choice(list(ok))
                        assert encode(ok[v],mode[2])==(x,v)
                    indices.append(v)
                    packet.append(a)
                    break
            rows=scores(evaluate(packet,indices),indices)
            if arm=='positive': assert rows[i%8]==[9,9]
            null=surrogates(packet,indices,f'{arm}-{i}')
            cases.append(dict(raw=indices,rows=rows,null=null,**compare(maxima(rows),null)))
        calls=list(map(sum,zip(*(c['calls'] for c in cases))))
        print(arm,calls,flush=True)
        save(arm+'.json',dict(calls=calls,cases=cases))

def main():
    start=time.perf_counter()
    controls()
    bodies,raw,meta=inputs()
    calibration(bodies,raw)
    t=time.perf_counter()
    grid=evaluate(bodies,raw)
    rows=scores(grid,raw)
    null=surrogates(bodies,raw,'N1')
    result=compare(maxima(rows),null)
    print(raw,rows,result,flush=True)
    save('eye.json',dict(**meta,panels=PANELS,raw=raw,modes=LABELS,gaps=grid,
                         rows=rows,null=null,**result,
                         calibration_seconds=t-start,main_seconds=time.perf_counter()-t))

if __name__=='__main__': main()
