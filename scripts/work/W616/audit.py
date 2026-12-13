"""Standalone CSV replay using raw values and direct substring matching."""
import csv, hashlib, json, random, time
from pathlib import Path
from collections import Counter, defaultdict

start=time.monotonic()
out=Path('results/work/W616')
def load(key):
    return json.loads((out/(key+'.json')).read_text())

P=defaultdict(list)
with open('data/derived/trigrams.csv') as f:
    for row in csv.DictReader(f):
        name=row['message'][0].upper()+row['message'][-1]
        if int(row['index']):
            assert len(P[name])+1==int(row['index'])
            P[name].append(int(row['digits_base5'],5))
assert list(P)=='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
atlas=json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
fixed={name:set(range(24)) for name in P}
for row in atlas['rows']:
    for name,(a,b) in zip(row['bodies'],row['coordinates']):
        fixed[name].update(range(a,b))
for name in P:
    assert len(fixed[name])==24+atlas['overlap']['unique_endpoint_coverage'][name]

def sample(k):
    r=random.Random(int(hashlib.sha256(f'W616|M|{k}'.encode()).hexdigest(),16))
    for name,seq in P.items():
        w=[x for t,x in enumerate(seq) if t not in fixed[name]]
        while True:
            # Descending Fisher-Yates with bit rejection, no shuffle() call.
            for n in range(len(w),1,-1):
                u=n
                while u>=n:u=r.getrandbits(n.bit_length())
                w[n-1],w[u]=w[u],w[n-1]
            z=iter(w)
            v=[x if t in fixed[name] else next(z) for t,x in enumerate(seq)]
            if all(a!=b for a,b in zip(v,v[1:])):
                yield name,v
                break

def recount(panel):
    bodies={name:bytes(x if t not in fixed[name] else 255 for t,x in enumerate(v))
            for name,v in panel.items()}
    words={name:{v[i:i+3] for i in range(len(v)-2) if 255 not in v[i:i+3]
                 and len(set(v[i:i+3]))==3} for name,v in bodies.items()}
    h=[]
    for src,W in words.items():
        for dst,target in bodies.items():
            if src[0]==dst[0]:continue
            for w in W:
                for s in [-1,1]:
                    x=w[::-s]
                    i=target.find(x[:2])
                    if i<0:continue
                    y=x[1:]
                    if y in target[:i] or y in target[i+2:] or (
                        target.find(x[:2],i+1)>=0 and y in target):
                        h.append((src,dst,w,s))
    D=sum(x[-1] for x in h)
    return [D,sum(x[-1]>0 for x in h),sum(x[-1]<0 for x in h)]+[
        sum(s for a,b,_,s in h if k not in a+b) for k in '12345']

obs=recount(P)
M=load('screen')['rows']['M']
rows=[recount(dict(sample(k))) for k in range(999)]
for x,col,ref in zip(obs,zip(*rows),M):
    assert x==ref['observed'] and Counter(map(str,col))==ref['hist']
    assert 1+sum(y>=x for y in col)==round(1000*ref['p'])
for row in load('calibration'):
    hist={int(k):v for k,v in row['hist'].items()}
    assert sum(hist.values())==199
    assert (1+sum(v for k,v in hist.items() if k>=row['observed']))/200==row['p']
    assert len(row['pl'])==(8 if row['arm']=='positive' else 0)
print(obs,'all M and calibration tails agree',time.monotonic()-start)
