"""Marked deletions distinguish an insertion of the same anonymous ID."""
from collections import Counter, defaultdict
from hashlib import sha256
from common654 import data, cpu, allmoves, solve, save
from orbits654 import names, shape, remove
from distance654 import normalize, witness
from global654 import solve_one, grid
from audit654 import read, literal

def project(words,i,old,rev):
    out=defaultdict(set)
    for w in words:
        for j in range(6*i,6*i+6):
            short=remove(w,j)
            k=w[j]
            if rev:
                a=shape(short,old)
                marker=k if k in old else 27+sum(1<<l for l,u in enumerate(short) if u==k)
                code=(a,marker)
            else:
                code=normalize(short+bytes([k]),old)
            out[code].add(j%6)
    return out

def inverse(mark,old):
    short=mark[:-1]
    k=mark[-1]
    return (shape(short,old),k if k in old else 27+sum(1<<l for l,t in enumerate(short) if t==k))

def analyze(p,moves,inputs,old,i):
    index=defaultdict(dict)
    times={}
    for x,words in inputs.items():
        a,t=solve.timed(project,words,i,old,False,limit=30)
        b,u=solve.timed(project,words,i,old,True,limit=30)
        assert len(a)==len(b)
        for key,gaps in a.items():
            assert b.pop(inverse(key,old))==gaps
            index[key][x]=gaps
        assert not b
        times[x]=[t,u]
    counts=Counter()
    examples={}
    for mark,d in index.items():
        weight=names(mark,old)
        counts['pooled']+=weight
        counts['patterns']+=1
        gaps=set.union(*d.values())
        if len(d)>1: counts['moves']+=weight
        if len(gaps)==1: continue
        counts['gaps']+=weight
        seen={}
        for rank,js in d.items():
            for j in js:
                z=6*i+j
                w=mark[:z]+mark[-1:]+mark[z:-1]
                seen[w]=rank
        if len(seen)==1: continue
        counts['texts']+=weight
        kind='moves' if len(d)>1 else 'texts'
        if kind in examples: continue
        witnesses=[]
        for w,rank in sorted(seen.items()):
            key=witness(p,moves[rank-1],w)
            literal(grid(p,w),moves[rank-1],key)
            witnesses.append((rank,list(w),key))
        examples[kind]=dict(panel=i,token=mark[-1],positions={x:sorted(js) for x,js in d.items()},keys=witnesses)
    return counts,examples,times

def run():
    start=cpu()
    obj={}
    for i,(p,r) in enumerate(data(),1):
        active=[row for row in read('global')['grids'][i-1]['runs'] if row[1]]
        if len(active)<2: continue
        moves,_=allmoves(i,r)
        inputs={}
        old={t for row in p['crib'] for t in row[:30]}
        for x,n,_,dig,_ in active:
            a,b,t=solve_one(p,moves[x-1])
            assert len(a)==n and sha256(b''.join(sorted(a))).hexdigest()==dig
            inputs[x]=a
        total=Counter()
        examples={}
        times=Counter()
        for z in range(9):
            counts,ex,clock=analyze(p,moves,inputs,old,z)
            total.update(counts)
            for tag,w in ex.items(): examples.setdefault(tag,w)
            for x,t in clock.items():
                for j,u in enumerate(t): times[x,j]+=u
        print(i,total,max(times.values()),cpu()-start,flush=True)
        assert max(times.values())<30
        obj[i]=dict(counts=total,examples=examples,times=sorted([*k,v] for k,v in times.items()))
        save('marked.json',dict(cpu=cpu()-start,rows=obj))
if __name__=='__main__': run()
