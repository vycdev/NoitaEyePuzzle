"""Diagnostic 3+2+4 topology-matched plants and nested continuation counts."""
from collections import Counter
import json, random, time
from itertools import combinations
from screen import readbook, BOOKS, OUT, eyes
from replay import pairs

def prepare():
    runes=[]
    pools=[[] for _ in range(4)]
    for lang in BOOKS:
        for s,cuts,ln in readbook(lang):
            ri=len(runes)
            base=2*(ri//50)
            for i in range(len(s)-45):
                pools[base+cuts[i+28]].append(ri*65536+i)
            equal=[None,None]+[int.from_bytes(bytes(a==b for a,b in zip(s,s[d:])),'little')
                                for d in range(2,46)]
            runes.append((s,cuts,base,equal,int.from_bytes(b'\x01'*(len(s)-45),'little')))
    return runes,pools

def window(runes,z):
    ri,i=divmod(z,65536)
    return runes[ri][0][i:i+46]

def plant(runes,pool,split,rng):
    for trial in range(1,10001):
        z=rng.choice(pool)
        w=rng.choice(pool) if split else z
        if split and z//65536==w//65536: continue
        x=window(runes,z)[:28]+window(runes,w)[28:]
        choices=[[],[],[]]
        for i,j in pairs(x):
            if j-i>1: choices[(i>=28)+(j>=28)].append((i,j))
        used=set()
        edges=[]
        for ix,n in [(0,3),(2,2),(1,4)]:
            candidates=choices[ix]
            rng.shuffle(candidates)
            for i,j in candidates:
                if i not in used and j not in used:
                    edges.append((i,j))
                    used.update([i,j])
                    n-=1
                    if not n: break
            if n: break
        if len(edges)<9: continue
        y=list(range(46))
        for i,j in edges: y[j]=i
        assert len(set(y))==37
        for a,b in [(0,46)]+[(0,28)]*3+[(28,46)]*3:
            code=rng.sample(range(83),46)
            labels=[code[c] for c in y[a:b]]
            assert set(pairs(labels))=={(i-a,j-a) for i,j in edges if a<=i<j<b}
            assert all(len({x[t+a] for t,c in enumerate(labels) if c==h})==1 for h in labels)
        return edges,z,w,trial
    raise RuntimeError('sampling cap')

def scan(runes,edges):
    left,right=([{} for _ in range(4)] for _ in range(2))
    for ri,(s,cuts,base,equal,full) in enumerate(runes):
        for side,local,tables in [(0,edges[:3],left),(1,edges[3:5],right)]:
            m=full
            for i,j in local:
                m &= equal[j-i]>>(8*i)
            while m:
                lo=m&-m
                i=(lo.bit_length()-1)//8
                m-=lo
                tables[base+cuts[i+28]][ri*65536+i]=tuple(s[i+p[side]] for p in edges[5:])
    return left,right

def add(out,a,b):
    if b is None: return
    out[0]+=1
    for j in range(4):
        if a[j]!=b[j]: return
        out[j+1]+=1

def exchange(pools,left,right,rng):
    obs=[0]*5
    banks=[[0]*5 for _ in range(399)]
    for pool,l,r in zip(pools,left,right):
        for z,a in l.items(): add(obs,a,r.get(z))
        for bank in banks:
            for a,w in zip(l.values(),rng.sample(pool,len(l))):
                b=r.get(w)
                if b is not None: add(bank,a,b)
    return obs,[1+sum(b[j]>=obs[j] for b in banks) for j in range(5)]

def simple(runes,edges):
    counts=[0]*5
    for s,*_ in runes:
        for i in range(len(s)-45):
            for t,(a,b) in enumerate(edges):
                if s[i+a]!=s[i+b]: break
                if t>=4: counts[t-4]+=1
    return counts

def run():
    t=time.monotonic()
    runes,pools=prepare()
    P=pairs(eyes()[0][0])
    E=[p for p in P if p[1]<28]+[p for p in P if p[0]>=28]+[p for p in P if p[0]<28<=p[1]]
    l,r=scan(runes,E)
    assert sum(map(len,l))==349 and sum(map(len,r))==5809 and simple(runes,E)==[0]*5
    rng=random.Random(464405)
    null=random.Random(464406)
    records=[]
    for group in range(4):
        for split in (False,True):
            for i in range(50):
                edges,z,w,draws=plant(runes,pools[group],split,rng)
                l,r=scan(runes,edges)
                assert l[group][z]==r[group][w]
                counts,numer=exchange(pools,l,r,null)
                if i==0: assert counts==simple(runes,edges)
                if not split: assert counts[-1]>=1
                records.append(dict(group=group,split=split,z=z,w=w,draws=draws,edges=edges,
                                    counts=counts,inclusive=numer))
            print(group,split,time.monotonic()-t,flush=True)
    summary={}
    for lang,key in enumerate(BOOKS):
        for split in (False,True):
            rows=[r for r in records if r['group']//2==lang and r['split']==split]
            summary[key+str(int(split))]=dict(draws=sum(r['draws'] for r in rows),
                nonempty=[sum(r['counts'][j]>0 for r in rows) for j in range(5)],
                unique=[sum(r['counts'][j]==1 for r in rows) for j in range(5)],
                low=[sum(r['inclusive'][j]<=20 for r in rows) for j in range(5)])
    print(summary)
    (OUT/'power.json').write_text(json.dumps(dict(records=records,summary=summary,
                                  seconds=time.monotonic()-t))+'\n')
if __name__=='__main__': run()
