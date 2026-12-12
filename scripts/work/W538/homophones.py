"""Generate input for homophones.cpp and audit actual mask scores."""
import json,sys,time
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product,groupby
from screen import OUT,NAMES,PH,data,rng,packet,prepare,tags,canon
from length import variants
D=Path('generated/work_W538')

def rowpacket(seqs,h,k):
    g=rng('row',k)
    out=[]
    for p in seqs:
        groups=[p[:24]]+[p[a:a+26] for a in range(24,len(p),26)]
        while True:
            for w in groups:g.shuffle(w)
            y=sum(groups,[])
            if prepare.legal(y,h):break
        assert Counter(y)==Counter(p)
        out.append(y)
    return out

def write():
    h,seqs,ends=data()
    start=time.perf_counter()
    with (D/'inputs.txt').open('w') as f:
        for i,e in enumerate(ends):print(len(seqs[i]),e['full']-1,e['physical']-1,file=f)
        for w in PH:
            masks=[s.replace('Ä','Q').replace(' ','_') for s in variants(w)]
            print(len(masks),*masks,file=f)
        for k in range(24):
            g=rng('hom',k)
            a,b=[g.choice([s for s in variants(w) if not s.endswith(' ')]) for w in PH[::1-2*(k%2)]]
            u=g.sample([i for i in range(83) if i!=h],80)
            indices=iter(canon(tags(a.strip(),'V')+tags(b.strip(),'V')))
            s=a+'  '+b
            y=[u[next(indices)] if c!=' ' else u[70+i%2] for i,c in enumerate(s)]
            assert prepare.legal(y,h)
            z=y.copy()
            z[len(a)+2]=z[0]
            assert a[0]!=b[0] and prepare.legal(z,h)
            print(k%2,a.replace('Ä','Q').replace(' ','_'),b.replace('Ä','Q').replace(' ','_'),*y,*z,file=f)
        for a in range(3):
            for k in range(1,2 if not a else 1000):
                rows=seqs if not a else (packet if a==1 else rowpacket)(seqs,h,k)
                for p in rows:print(*p,file=f)
    print(time.perf_counter()-start)

def check():
    start=time.perf_counter()
    h,seqs,ends=data()
    records=[]
    for order,words in zip(['AB','BA'],[PH,PH[::-1]]):
        for name,p,ee in zip(NAMES,seqs,ends):
            for label,e in ee.items():
                vals=Counter()
                for s,t in product(*map(variants,words)):
                    if len(s)+len(t)>e-1:continue
                    y=p[:len(s)]+p[e-1-len(t):e-1]
                    pairs=sorted((r,c) for r,c in zip(y,s+t) if c!=' ')
                    cost=0
                    for _,g in groupby(pairs,key=lambda q:q[0]):
                        chars=[c for r,c in g]
                        cost+=len(chars)-max(chars.count(c) for c in set(chars))
                    vals[cost]+=1
                if vals:records.append([order,name,label,min(vals),vals[min(vals)]])
    stats=json.loads((OUT/'hom.json').read_text())
    assert records==stats['anchors']
    print(records)
    for k,v in stats['tails'].items():print(k,v)
    print(time.perf_counter()-start)
if __name__=='__main__':(write if sys.argv[1]=='write' else check)()
