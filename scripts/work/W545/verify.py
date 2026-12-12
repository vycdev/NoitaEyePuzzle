"""Replay with independent wire parser, index, scanner, nulls and certificates."""
from collections import Counter
import csv
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import random
from time import perf_counter
import screen
import alternative

P=Path('results/work/W545')
NAMES=[side+str(k) for k in range(1,5) for side in ('east','west')]
N=[98,102,117,101,136,123,118,119]
A=json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
OK=[set(range(24,n-15)) for n in N]
for row in A['rows']:
    for panel,(lo,hi) in zip(row['bodies'],row['coordinates']):
        idx=(int(panel[-1])-1)*2+(panel[0]=='W')
        if idx<8:
            OK[idx].difference_update(range(lo-7,hi))
TAG=bytes([13,14,8,19,0])


def actual():
    data={}
    for row in csv.DictReader(open('data/derived/trigrams.csv')):
        if int(row['index']):
            data.setdefault(row['message'],[]).append(int(row['digits_base5'],5))
    chart=sorted(set(sum(data.values(),[])))
    return [bytes(chart.index(v) for v in data[name]) for name in NAMES]


def get_rng(name,k):
    return random.Random(int(sha256(('|'.join(['W545',name,str(k)])).encode()).hexdigest(),16))


def legal(x):
    return len(x)==sum(a!=b for a,b in zip(x,x[1:]))+1 and x[0]==66 and max(x)<83


def packet(x,i,alt):
    # Polynomial prefix index with exact integers. Prefixes include clock zero.
    out=[]
    for y in [x,bytes([66]+[(x[j]-x[j-1]+83)%83-int(alt) for j in range(1,len(x))])]:
        z=[0]
        for c in y:
            z.append(83*z[-1]+c)
        out.append(({z[j+8]-z[j]*83**8 for j in OK[i]},y[1:5],y[-4:]))
    return out


def evaluate(p,tag):
    pos=[0,0]
    neg=[0,0]
    for i,d in product([0,2,4,6],range(2)):
        a,b=p[i][d],p[i+1][d]
        if a[0].intersection(b[0]):
            pos[d]+=tag in a[2]+b[1]
            neg[d]+=tag in b[2]+a[1]
    return pos,neg


def check(w,tag,arm,k,n,old,alt):
    assert list(map(len,w))==N and all(legal(x) for x in w)
    opts=[]
    for i,x in enumerate(w):
        ring=x[1:]*2
        opts.append([packet(y,i,alt) for j in range(N[i]-1)
                     if legal(y:=bytes([66])+ring[j:j+N[i]-1])])
    base=[o[0] for o in opts]
    f,r=evaluate(base,tag)
    assert f==old['f' if alt else 'forward'] and r==old['b' if alt else 'reverse']
    cuts=get_rng(arm+'-cuts',k)
    tags=get_rng(arm+'-tags',k)
    hist=[Counter(),Counter()]
    for _ in range(n):
        random_packet=[o[cuts.randrange(len(o))] for o in opts]
        hist[0][max(evaluate(random_packet,tag)[0])]+=1
        hist[1][max(evaluate(base,bytes(tags.sample(range(83),5)))[0])]+=1
    assert json.loads(json.dumps(hist))==old['hist']
    p=[(n+1-sum(ct for z,ct in h.items() if z<max(f)))/(n+1) for h in hist]
    assert p==old['p']
    size=4 if alt else 2
    assert old['call']==(max(f)>max(r) and all(t*(size-j)<=.05 for j,t in enumerate(sorted(p))))


def certificates(w):
    rows=json.loads((P/'distance.json').read_text())['certificates']
    assert len({(c['pair'],c['reverse'],c['k']) for c in rows})==32
    for c in rows:
        i=2*(c['pair']-1)+c['reverse']
        j=i^1
        a,b=w[i],w[j]
        k=c['k']
        l=5-k
        edge=5-sum(x==y for x,y in zip(TAG,a[-k:]+b[1:l+1]))
        forced=int(a[-1-k]==13)+int(b[1+l]==0)
        best=max(sum(a[s+z]==b[t+z] for z in range(8)) for s,t in product(OK[i],OK[j]))
        assert 8-best+edge+forced==c['total']
        x,y=bytearray(a),bytearray(b)
        for wire,changes in zip((x,y),c['edits']):
            for idx,value in changes:
                wire[idx]=value
            assert legal(wire)
        assert sum(u!=v for u,v in zip(x+y,a+b))==c['total']
        assert x[-k:]+y[1:l+1]==TAG
        assert packet(x,i,False)[0][0] & packet(y,j,False)[0][0]


if __name__=='__main__':
    start=perf_counter()
    w=actual()
    certificates(w)
    alt=json.loads((P/'alternative.json').read_text())
    check(w,TAG,'eye',0,999,json.loads((P/'screen.json').read_text()),False)
    check(w,TAG,'alternative-eye',0,999,alt['eye'],True)
    # Intercept the generators before any scoring, using only the wire inputs.
    screen.trial=lambda *args: args
    for d,group in enumerate(json.loads((P/'controls.json').read_text())):
        for j,record in enumerate(group):
            packets=screen.plant(d,j)
            for key,arm in [('positive','pos'),('negative','neg')]:
                x=packets[key][0]
                check(x,TAG[:-1]+bytes([d]),arm+str(d),j,199,record[key],False)
        print('primary',d,flush=True)
    alternative.evaluate=lambda w,*args: dict(w=w)
    for arm,group in alt['controls'].items():
        for j,record in enumerate(group):
            x=alternative.plant(arm,j)['w']
            check(x,TAG,'alternative-'+arm,j,199,record,True)
        print(arm,flush=True)
    print('verified',perf_counter()-start)
