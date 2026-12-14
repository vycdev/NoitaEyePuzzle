"""One arbitrary substitution. Prefix monotonicity × suffix exclusion × row replay."""
import subprocess
from collections import Counter,defaultdict
import numpy as np
from bounds import Invert
from census import BIN
from model import S,P,M,MENU,Budget,base,holds,save,pm,pop_shuffle

N=25000


def maps(seq,n):
    # For each possible start, left-to-right chronological first completion.
    last=[-1]*n
    order=list(range(n))
    ids=[]
    for j in seq:
        ids.append(order[:3]+[last[b] for b in order[:3]])
        order.remove(j)
        order.append(j)
        last[j]=len(ids)-1
    return np.array(ids,dtype=np.int32).T


def forward(times,hs,f):
    u=np.arange(N)
    for h in hs:
        index=np.full(N,3+f,dtype=np.int32)
        if h is not None:
            index+=(times[0]==h) | (f & (times[1]==h))
        finish=times[index,np.arange(N)]
        u=np.where(u<0,-1,finish[u])
    assert np.all(np.diff(u)>=0)
    return u


def terminal_bound(seq,e,n):
    # Once all labels appeared twice before the terminal, changing any one
    # value leaves at least one of every eligible label in that earlier prefix.
    seen=[0]*n
    left=n
    for i in range(e+1,e+4096):
        j=seq[i]
        seen[j]+=1
        left-=seen[j]==2
        if not left:
            return i+1
    raise TimeoutError('no double coverage')


def replace(seq,n,h,f,e,d):
    last=seq[e]
    freq=Counter(seq[e+1:d])
    c=sum(j!=h for j in freq)
    pairs=[]
    if c==81-f:
        for j in range(n):
            if j!=h and j!=last and not freq[j]:
                pairs.append((e,j))
    # If terminal is unchanged it must be eligible and completely absent earlier.
    if last!=h and freq[last]<=1 and abs(c-81+f)<=1:
        for i in range(e+1,d):
            old=seq[i]
            if freq[last] and old!=last:
                continue
            after=c-(old!=h and freq[old]==1)
            for j in range(n):
                if j!=old and j!=last and after+(j!=h and not freq[j])==81-f:
                    pairs.append((i,j))
    return sorted(pairs)


def verify(cell,seed_distance,edit,z):
    a,k,h,r,f,m,s=cell
    n=82+(h!='plain')
    d=seed_distance
    x=S*pow(M,-d,P)%P
    used=False
    for skip in holds(k,h):
        seen=set()
        for _ in range(4096):
            x=pm(x)
            d-=1
            j=((n-r)*x+r*(P//2))//P
            if d==edit:
                assert j!=z
                j=z
                used=True
            if j!=skip:
                seen.add(j)
            if len(seen)==82-f:
                if f:
                    assert len(set(range(n))-seen-{skip})==1
                break
        else:
            raise TimeoutError('forward')
    assert used and d==m-1+s and pop_shuffle(x,m,s)[0]==S
    assert base.deal(S)[2][74:]==base.check_deal()['c0']


def run():
    b=Budget()
    inverse=Invert(S)
    source=[]
    lookups={}
    results=[]
    x=S
    seqs={(n,r):[] for n in (82,83) for r in (1,0)}
    for _ in range(N):
        for (n,r),seq in seqs.items():
            seq.append(((n-r)*x+r*(P//2))//P)
        x=x*1407677000%P
    tables={key:maps(seq,key[0]) for key,seq in seqs.items()}
    supports=defaultdict(set)
    peak=0
    bounds={}
    for i,cell in enumerate(MENU):
        a,k,pol,r,f,m,s=cell
        n=82+(pol!='plain')
        hs=holds(k,pol)
        g=m-1+s
        seq=seqs[n,r]
        suffix=inverse.trace(cell)
        assert len(suffix)<=1
        for back in range(1+len(suffix)):
            j=k-1-back
            e0,e1=(g,g) if back==0 else suffix[0]
            key=n,r,f,pol,j
            if key not in lookups:
                lookups[key]=forward(tables[n,r],hs[:j],f)
            times=lookups[key]
            for e in range(e0,e1+1):
                stop=terminal_bound(seq,e,n)
                peak=max(peak,stop-e)
                assert times[-1]>stop
                least=e+82-f
                pos=int(np.searchsorted(times,least))
                stop_pos=int(np.searchsorted(times,stop+1))
                # Both the entire prefix and each nonempty subinterval
                # must have the same inverse as the composed physical map.
                def check(lo,hi):
                    for h in reversed(hs[:j]):
                        u=inverse.step(lo,hi,r,f,h)
                        if not u:
                            return None
                        lo,hi=u
                    return lo,hi
                interval=check(least,stop)
                assert interval==((pos,stop_pos-1) if pos<stop_pos else None)
                while pos<stop_pos:
                    d=int(times[pos])
                    right=int(np.searchsorted(times,d+1))
                    assert check(d,d)==(pos,right-1)
                    h=hs[j] if hs[j] is not None else -1
                    query=n,r,f,h,e,d
                    if query not in bounds:
                        bounds[query]=replace(seq,n,h,f,e,d)
                    pairs=bounds[query]
                    if pairs:
                        supports[i].update(pairs)
                        results.append([i,j,e,d,pos,right-1,len(pairs)])
                        for pair in pairs:
                            verify(cell,pos,*pair)
                    pos=right
        b.report()
    data=''.join(' '.join(map(str,k))+'\n' for k in bounds)
    run=subprocess.run([BIN/'substitutions'],input=data,text=True,capture_output=True,check=True)
    for pairs,line in zip(bounds.values(),run.stdout.splitlines(),strict=True):
        assert sorted(zip(*[map(int,line.split())]*2))==pairs
    tests,hits,cpu=run.stderr.split()
    offsets=Counter()
    for i,v in supports.items():
        offsets.update({d for d,j in v})
    print('queries',len(bounds),'cells',len(supports),'pairs',sum(map(len,supports.values())),
          'offsets',len(offsets),'rows',len(results),'peak',peak,run.stderr,b.report())
    # Compact the replacement sets by offset and interval.
    out={}
    for i,options in supports.items():
        grp=defaultdict(set)
        for t,z in options:
            grp[t].add(z)
        out[i]=[[t,base.ranges(v)] for t,v in sorted(grp.items())]
    save('substitutions',dict(queries=len(bounds),unique_forward_tests=int(tests),correct=int(hits),
        native=float(cpu),maximum=peak,options=out,rows=results,
        offsets=offsets,menu_pairs=sum(map(len,supports.values())),time=b.report()))


if __name__=='__main__':
    run()
