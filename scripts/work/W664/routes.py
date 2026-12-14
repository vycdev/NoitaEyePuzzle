"""Driver for routes.cpp and independent class-count dynamic program."""
import math
import subprocess
from collections import defaultdict, Counter
from itertools import combinations
from time import monotonic
import json
from weave import OUT, TEXT, ARMS, panels, windows, rng, edges, separate, route, pattern


def encode(tracks,path,mode):
    q=list(map(iter,tracks))
    line=[]
    for l in path:
        c=next(q[l])
        prev=line[-1] if line else None
        doubled=bool(prev and prev[0]==c and (mode!=2 or prev[1]==l))
        line.append((c,l if mode else None,1-prev[2] if doubled else 0))
    return line


def histogram(tracks,mode):
    # Union of encountered tokens along each path. Combine paths only when
    # their next choices, run states and sets all coincide.
    states={(0,None,0,0):1}
    for j in range(sum(map(len,tracks))):
        new=defaultdict(int)
        for (i,prev,bit,seen),count in states.items():
            for l,k in enumerate((i,j-i)):
                if k==len(tracks[l]):
                    continue
                x=ord(tracks[l][k])-65
                t=x+26*l if mode else x
                name=t if mode==2 else x
                flag=1-bit if prev==name else 0
                new[i+1-l,name,flag,seen | (1<<(2*t+flag))]+=count
        states=new
    hist=Counter()
    for (_,_,_,seen),count in states.items():
        hist[bin(seen).count('1')]+=count
    assert sum(hist.values())==math.comb(sum(map(len,tracks)),len(tracks[0]))
    return hist


def bitpath(p,n):
    return tuple((p>>k)&1 for k in range(n))


def grade(tracks,path,mode,w):
    t=encode(tracks,path,mode)
    assert tuple(''.join(x[0] for x in part) for part in separate(t,path))==tracks
    a,b=edges(t),edges(w)
    return min(a-b,default=(len(w),0))[0],a==b


def batch(jobs):
    cmd=''.join(' '.join(map(str,(m,*tracks,*w)))+'\n' for m,tracks,w in jobs)
    lines=subprocess.check_output(['generated/work_W664/routes'],input=cmd,text=True).splitlines()
    assert len(lines)==len(jobs)
    for (mode,tracks,w),line in zip(jobs,lines):
        k,mask,weak,strong,*hits=map(int,line.split())
        witness=bitpath(mask,len(w))[:k]
        assert grade(tuple(s[:witness.count(i)] for i,s in enumerate(tracks)),
                     witness,mode,w[:k])[0]==k
        assert len(hits)==2*weak and sum(hits[1::2])==strong
        out={}
        for p,exact in zip(hits[::2],hits[1::2]):
            path=bitpath(p,len(w))
            assert grade(tracks,path,mode,w)==(len(w),bool(exact))
            out[''.join(map(str,path))]=exact
        yield k,''.join(map(str,witness)),out


def controls():
    small=[]
    cases=[]
    for i in range(60):
        rand=rng('short',i)
        tracks=tuple(''.join(rand.choices('ABCD',k=rand.randrange(3,7))) for _ in range(2))
        n=sum(map(len,tracks))
        m=i%3
        w=tuple(rand.randrange(5) for _ in range(n))
        paths=[tuple(int(j not in idx) for j in range(n)) for idx in combinations(range(n),len(tracks[0]))]
        if i%2:
            w=pattern(encode(tracks,rand.choice(paths),m))
        assert histogram(tracks,m)==Counter(len(set(encode(tracks,x,m))) for x in paths)
        grades={''.join(map(str,x)):grade(tracks,x,m,w) for x in paths}
        small.append((m,tracks,w))
        cases.append((max(v[0] for v in grades.values()),{x:int(v[1]) for x,v in grades.items() if v[0]==n}))
    for (k,_,hits),ans in zip(batch(small),cases):
        assert (k,hits)==ans
    big=[]
    paths=[]
    for m in range(3):
        for i in range(8):
            r=rng('path',8*m+i)
            path=list(route(*ARMS[2*(i%4)][:2]))
            if i>=4:
                r.shuffle(path)
            names=r.sample(range(83),31)
            w=tuple(names[x] for x in pattern(encode(TEXT,path,m)))
            big.append((m,TEXT,w))
            paths.append(''.join(map(str,path)))
    for (k,_,hits),x in zip(batch(big),paths):
        assert k==31 and hits[x]
    return len(small),len(big)


def main():
    start=monotonic()
    checks=controls()
    rows=list(windows(panels()))
    packet=Counter(len(set(w)) for n,s,w in rows)
    out=dict(controls=checks,window_classes=packet,paths=math.comb(31,13),modes=[])
    for m in range(3):
        sizes=histogram(TEXT,m)
        results=list(batch([(m,TEXT,w) for n,s,w in rows]))
        dist=Counter(k for k,_,_ in results)
        best=[(n,s,x) for (n,s,w),(k,x,h) in zip(rows,results) if k==max(dist)]
        hits=[(n,s,h) for (n,s,w),(k,x,h) in zip(rows,results) if h]
        d=dict(classes=sizes,cardinality_eligible=sum(a*packet[b] for b,a in sizes.items()),
               prefixes=dist,longest=best,hits=hits,weak=sum(len(h) for n,s,h in hits),
               exact=sum(sum(h.values()) for n,s,h in hits))
        print(m,sizes,d['cardinality_eligible'],max(dist),best[:1],d['weak'],d['exact'],flush=True)
        out['modes'].append(d)
    out['seconds']=monotonic()-start
    print(out['seconds'])
    (OUT/'routes.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
