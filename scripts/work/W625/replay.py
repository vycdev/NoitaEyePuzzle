"""Independent CSV replay of both 48-setting experiments."""
import csv
import hashlib
import itertools
import json
from pathlib import Path
import random
import re
import time

OUT=Path('results/work/W625')
BULK=Path('generated/work_W625')
names='east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
letters='ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '
alphabet=letters+''.join(chr(i) for i in range(33,112) if not 65<=i<=90)
pattern=re.compile('[A-Za-zÅÄÖ ]+')


def load():
    data={name:[] for name in names}
    with open('data/derived/trigrams.csv') as f:
        for record in csv.DictReader(f):
            v=data[record['message']]
            assert int(record['index'])==len(v)
            v.append(int(record['digits_base5'],5))
    chart=sorted({x for v in data.values() for x in v[1:]})
    rank=dict(zip(chart,range(83)))
    assert all(rank[v[1]]==66 for v in data.values())
    return [[rank[x] for x in v[2:]] for v in data.values()],data,chart


def reconstruct(row,key):
    a,b,c,d,mode=key
    root={3:55,5:33}[d]
    scale=pow(b,81,83)
    diffs=[pow((y-a-t*c)*scale,root,83) for t,y in enumerate(row)]
    if mode=='P':
        return [s%83 for s in itertools.accumulate([66]+diffs)][1:]
    return [(v+w)%83 for v,w in zip(diffs,[66]+row)]


def emit(xs,key):
    a,b,c,d,mode=key
    ys=[66]
    for i,x in enumerate(xs):
        last=ys[i] if mode=='C' or i==0 else xs[i-1]
        ys.append((a+b*pow(x-last,d,83)+i*c)%83)
    return ys


def shuffle(v,rng):
    for n in range(len(v),1,-1):
        j=n
        while j>=n:
            j=rng.getrandbits(n.bit_length())
        v[n-1],v[j]=v[j],v[n-1]


def surrogate(packet,arm,i):
    rng=random.Random(int(hashlib.sha256(('W625|%s|%d'%(arm,i)).encode()).hexdigest(),16))
    if arm=='R':
        free=[j for j in range(83) if j!=66]
        shuffle(free,rng)
        free.insert(66,66)
        return [[free[y] for y in row] for row in packet]
    changed=[]
    for row in packet:
        copy=list(row)
        while True:
            shuffle(copy,rng)
            if not any(x==y for x,y in zip([66]+copy,copy)):
                break
        changed.append(copy)
    return changed


def audit():
    start=time.monotonic()
    stats=json.loads((OUT/'screen.json').read_text())
    rep=json.loads((OUT/'labels.json').read_text())
    packet,data,chart=load()
    assert alphabet==stats['alphabet'] and chart==stats['chart']
    assert [v[0] for v in data.values()]==stats['raw']
    assert len(set(map(tuple,stats['menu'])))==48
    for d,e in [(3,55),(5,33)]:
        assert stats['inverse'][str(d)]==[pow(x,e,83) for x in range(83)]
    read=(BULK/'read.txt').read_text().splitlines()
    extra=(BULK/'labels.txt').read_text().splitlines()
    hits={}
    for arm,expected in [('actual',[stats['actual']]),('N',stats['null']),('R',rep['null'])]:
        if arm!='actual':
            assert len(expected)==199
        for i,scores in enumerate(expected):
            wire=packet if arm=='actual' else surrogate(packet,arm,i)
            assert len(scores)==48
            for j,key in enumerate(stats['menu']):
                assert sorted(key[:3]) in ([-33,3,20],[3,20,33]) and key[4] in ['P','C']
                xs=[reconstruct(row,key) for row in wire]
                rows=[''.join(map(alphabet.__getitem__,r)) for r in xs]
                runs=[(len(m[0]),names[k],m.start(),m[0]) for k,r in enumerate(rows)
                      for m in pattern.finditer(r)]
                assert max(runs)[0]==scores[j]
                if arm=='actual':
                    for r,original in zip(xs,data.values()):
                        assert [original[0]]+[chart[y] for y in emit(r,key)]==original
                    assert rows==read[j*10+1:j*10+10]
                    if j<4 or scores[j]==max(scores):
                        hits[j]=[r for r in runs if r[0]==scores[j]]
                elif [i,j]==(stats if arm=='N' else rep)['best']:
                    assert rows==(read if arm=='N' else extra)[-9:]
                    hits[arm]=[r for r in runs if r[0]==scores[j]]
                    assert all(emit(r,key)==[66]+w for r,w in zip(xs,wire))
        if arm!='actual':
            receipt=stats if arm=='N' else rep
            s,i,j=max((v,-i,-j) for i,row in enumerate(expected) for j,v in enumerate(row))
            assert receipt['best']==[-i,-j]
            assert receipt['p']==1-sum(max(r)<max(stats['actual']) for r in expected)/200
    files={}
    for path in (BULK/'read.txt',BULK/'labels.txt'):
        files[str(path)]=[path.stat().st_size,hashlib.sha256(path.read_bytes()).hexdigest()]
    result=dict(hits=hits,files=files,seconds=time.monotonic()-start)
    print(result)
    (OUT/'replay.json').write_text(json.dumps(result,ensure_ascii=False)+'\n')


if __name__=='__main__':
    audit()
