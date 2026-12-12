"""Ordered stem skeleton, arbitrary gaps and independent starting phases."""
import time,json
from collections import defaultdict,Counter
from itertools import product,combinations
from guide import OUT,rng,load
BASE='DEFEAT THE DRAGON DEFEAT THE DRAGON THE THE THE'.split()
CAP=100000000
class Cap(Exception): pass

def order(w):
    return sorted(range(len(w)),key=lambda i:['DEFEAT','THE','DRAGON'].index(w[i]))

def accepted(t,q,p):
    groups=defaultdict(set)
    for c,x in zip(t,q):
        groups[c].add(x)
        if len(groups[c])>p:return False
    return sum(map(len,groups.values()))==len(set(q))

def direct(w,v,p):
    seq=order(w)
    options={}
    for word in set(w):
        options[word]=[]
        for j in range(len(v)-len(word)+1):
            q=v[j:j+len(word)]
            if len(set(q))==len(set(word))+(p-1)*word.count('F') and accepted(word,q,p):
                options[word].append((j,q))
    counts=[0]*len(w)
    visited=0
    def step(k,t,vals,chosen):
        nonlocal visited
        if k==len(seq):return
        i=seq[k]
        word=w[i]
        start=max((s+len(w[h]) for h,s in chosen if h<i),default=0)
        end=min((s for h,s in chosen if h>i),default=len(v))-len(word)
        for j,q in options[word]:
            if j<start: continue
            if j>end: break
            visited+=1
            if visited>CAP:raise Cap
            if accepted(t+word,vals+q,p):
                counts[k]+=1
                step(k+1,t+word,vals+q,chosen+[(i,j)])
    step(0,'',[],[])
    return counts,visited

def valid(w,v,p,coords):
    # Explicit same-rank implications, same-word parity, and no three
    # pairwise unequal ranks for occurrences of a single letter.
    cells=[(i,j,w[i][j],v[s+j]) for i,s in coords.items() for j in range(len(w[i]))]
    for (i,u,c,x),(j,z,d,y) in combinations(cells,2):
        if c!=d and x==y:return False
        if c==d and (p==1 or i==j):
            if (x==y)!=((w[i][:u].count(c)-w[j][:z].count(d))%p==0):return False
    for c in set(a[2] for a in cells):
        ranks=[a[3] for a in cells if a[2]==c]
        if any(x!=y and x!=z and y!=z for x,y,z in combinations(ranks,3)):return False
    return all(coords[i]+len(w[i])<=coords[j] for i,j in combinations(sorted(coords),2))

def replay(w,v,p):
    seq=[i for a in ('DEFEAT','THE','DRAGON') for i,x in enumerate(w) if a==x]
    end=defaultdict(list)
    for i,x in enumerate(v):end[x].append(i)
    active=[{}]
    counts=[]
    attempts=0
    for i in seq:
        after=[]
        for row in active:
            if row and w[i] in ('DEFEAT','THE'):
                where=next(iter(row))
                base=row[where]
                a={v[base+1],v[base+3]} if w[where]=='DEFEAT' else {v[j+2] for j in row.values()}
                col=1 if w[i]=='DEFEAT' else 2
                candidates=[j-col for x in a for j in end[x]] if len(a)==p else range(len(v))
            else:
                candidates=range(len(v))
            for j in candidates:
                if j<0 or j+len(w[i])>len(v):continue
                if any((l<i and pos+len(w[l])>j) or (l>i and j+len(w[i])>pos) for l,pos in row.items()):continue
                attempts+=1
                if attempts>CAP:raise Cap
                cur={**row,i:j}
                if valid(w,v,p,cur):after.append(cur)
        counts.append(len(after))
        active=after
    return counts,attempts

def check():
    for i in range(72):
        r=rng('stem-small',i)
        v=r.choices(range(9),k=r.randrange(9,18))
        w=r.choices(['DEFEAT','THE','DRAGON'],k=2)
        for p in (1,2):
            b=sum(valid(w,v,p,{0:j,1:k}) for j in range(len(v)-len(w[0])+1) for k in range(j+len(w[0]),len(v)-len(w[1])+1))
            assert direct(w,v,p)[0]==replay(w,v,p)[0] and direct(w,v,p)[0][-1]==b
    for i in range(24):
        r=rng('stem',i)
        p=i%2+1
        chars=sorted(set(''.join(BASE)))
        ranks=list(range(83))
        r.shuffle(ranks)
        pos={}
        v=[]
        for j,a in enumerate(BASE):
            pos[j]=len(v)
            initial={c:r.randrange(p) for c in chars}
            for h,c in enumerate(a):
                v.append(ranks[2*chars.index(c)+(initial[c]+a[:h].count(c))%p])
            v.append(ranks[-1])
        assert all(x!=y for x,y in zip(v,v[1:]))
        assert valid(BASE,v,p,pos)
        assert direct(BASE,v,p)[0][-1]>0
        v[pos[1]+1]=v[0]
        assert not valid(BASE,v,p,pos)
        assert not accepted(''.join(BASE),[v[s+j] for i,s in pos.items() for j in range(len(BASE[i]))],p)

def main():
    start=time.monotonic()
    check()
    d=load()
    panels=[v[1:] for v in d.values()]
    data=[('HS',BASE,sum(panels,[])),('S',BASE[3:],sum(panels,[]))]
    for n in (1,2):
        data.extend(('+'.join(list(d)[j:j+n]),['THE']*5,sum(panels[j:j+n],[])) for j in range(10-n))
    out=[]
    for name,w,v in data:
        for p in (1,2):
            a,x=direct(w,v,p)
            b,y=replay(w,v,p)
            assert a==b
            out.append([name,p,a,x,y])
            print(out[-1],time.monotonic()-start,flush=True)
    (OUT/'stems.json').write_text(json.dumps(dict(rows=out,seconds=time.monotonic()-start))+'\n')
if __name__=='__main__':main()
