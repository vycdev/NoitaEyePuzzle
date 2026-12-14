"""Follow-up 11. One symmetric sampler for the initial 30 rows, another for row 31."""
from collections import Counter
from fractions import Fraction as F
import subprocess
from model import S, P, M, Budget, base, save, pm, sha, holds, POLICIES, pop_shuffle
from symmetric import sections,direct
from geometry import gap
from census import BIN

END=S*pow(M,-29,P)%P


def first():
    choices={}
    other=set()
    # Enumerate final-row possibilities at each open cell and single threshold.
    for a,seq,_ in sections(END,83):
        stop=seq.index(seq[0],1)
        used=set()
        for d in range(1,stop+1):
            used.add(seq[d-1])
            if len(used)<81:
                continue
            for h in range(83):
                if h==seq[0]:
                    continue
                f=82-len(used-{h})
                if f in (0,1):
                    choices.setdefault((0,f,d+29),(a,h))
                    for pol,v in enumerate([None,0,82,30,52]):
                        if h==v:
                            choices.setdefault((pol,f,d+29),(a,h))
    for a,seq,_ in direct(END,83,82,gap(END,83),P,M):
        n=seq.index(seq[0],1)
        for pol,hs in enumerate([range(83),[0],[82],[30],[52]]):
            for h in hs:
                if h==seq[0]:
                    continue
                loc={}
                for j in range(1,n):
                    if seq[j]!=h:
                        loc.setdefault(seq[j],j)
                t=[0]+list(loc.values())+[n]
                for f in (0,1):
                    if len(loc)<81-f:
                        continue
                    for length in range(t[81-f]+1,t[82-f]+1):
                        other.add((pol,f,length+29))
    assert set(choices)==other
    return choices


def free_holds(a,f,start,d):
    last=[-1]*83
    reach={start:1}
    edges={}
    for pos in range(start+1,d+1):
        x=S*pow(M,1-pos,P)%P
        v=int((82+a)*x/P+(1-a)/2)
        last[v]=pos-1
        ranked=sorted(range(83),key=last.__getitem__)
        edges[pos]=[]
        bits=0
        for z,h in [(f+1,ranked[0]),(f,ranked[2])]:
            u=last[ranked[z]]
            if u>=start:
                bits|=reach[u]<<1
                edges[pos].append((u,h))
        reach[pos]=bits
    result=[]
    for j in range(30,0,-1):
        assert reach[d]>>j&1
        d,h=next((u,h) for u,h in edges[d] if reach[u]>>(j-1)&1)
        result.append(h)
    assert d==start
    return result


def verify(key,choice,u,v,d,stop):
    pol,f,start=key
    a=F(u,v)
    last,h=choice
    hs=holds(30,POLICIES[pol]) if pol else free_holds(a,f,start,d)
    hs.append(h)
    seed=S*pow(M,-d,P)%P
    x=seed
    orders=[]
    lengths=[]
    for i,held in enumerate(hs):
        pt=a if i<30 else last
        if i==30:
            assert x==S*pow(M,-start,P)%P
        y,l,row=base.forward(x,83,(pt,(1-pt)/2),f,held)
        read=base.sampler(83,(pt,(1-pt)/2))
        firsts={}
        for _ in range(l):
            assert len(firsts)<82-f
            x=pm(x)
            j=read(x)
            if j!=held:
                firsts[j]=None
        if f:
            j,=set(range(83))-firsts.keys()-{held}
            firsts[j]=None
        assert list(firsts)==row and y==x
        lengths.append(l)
        orders.append(bytes(j-(j>held) for j in row))
    end,perm=pop_shuffle(x,30,0)
    assert x==END and end==S and sum(lengths)+29==d and base.deal(S)[2][74:]==base.check_deal()['c0']
    return dict(key=key,a=str(a),start_a=str(last),seed=seed,first=d,stop=stop,
                holds=hs,lengths=lengths,rank_sha256=sha(b''.join(orders)),shuffle_sha256=sha(perm))


def run():
    b=Budget()
    choices=first()
    print('final row',len(choices),Counter(k[:2] for k in choices),flush=True)
    data=''.join('%d %d %d\n'%k for k in sorted(choices))
    run=subprocess.run([BIN/'split'],input=data,text=True,capture_output=True,check=True)
    stats=[]
    hits=[]
    peaks=[]
    for line in run.stdout.splitlines():
        typ,*row=line.split()
        if typ=='stats':
            stats=row
            continue
        p,f,g,*args=map(int,row)
        if typ=='hit':
            key=p,f,g
            hits.append(verify(key,choices[key],*args))
        else:
            peaks.append([p,f,g,*args])
    assert len(peaks)==len(choices)
    save('split',dict(peaks=peaks,hits=hits,native=stats,time=b.report()))
    print(stats,len(hits),Counter(tuple(v['key'][:2]) for v in hits),b.report())


if __name__=='__main__':
    run()
