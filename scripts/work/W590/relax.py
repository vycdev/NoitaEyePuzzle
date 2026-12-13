"""Profile optimizer validation and exact seam combination."""
import itertools as it
import math, subprocess
from trial import *


def batch(cases):
    data = ''.join(f"{d} {s}\n" for d,s in cases)
    out = subprocess.check_output([ROOT/'relax'],input=data,text=True)
    profiles = []
    for (d,s),line in zip(cases,out.splitlines()):
        layouts,best,*cost = map(int,line.split())
        q,r = divmod(len(s),d)
        assert layouts==math.comb(d,r)*(q+1 if r else 1)*2**d
        assert len(cost)==q+len(s)+1
        profiles.append((best,cost[:q],cost[q:]))
    assert len(profiles)==len(cases)
    return profiles


def tiny(d,s):
    n=len(s)
    best = 0
    windows,pref = [999]*(n//d),[999]*(n+1)
    for r,c in it.product(it.permutations(range(d)),repeat=2):
        for signs in it.product((1,-1),repeat=d):
            plain = ['']*n
            wire = iter(s)
            for j in c:
                for i in r[::signs[j]]:
                    if i*d+j<n:
                        plain[i*d+j]=next(wire)
            p=''.join(plain)
            best=max(best,max(map(len,p.split('1'))))
            for j in range(n+1):
                pref[j]=min(pref[j],p[:j].count('1'))
            for j in range(d,n+1,d):
                k=j//d-1
                windows[k]=min(windows[k],min(p[i:i+j].count('1') for i in range(n-j+1)))
    return best,windows,pref


def full(s):
    # Choose the complete row subset. Each column independently pays for the
    # subset and one of two edge rows. Prefixes use exactly j edge cells.
    cols=[(int(s[i:i+10],2),int(s[i:i+10][::-1],2)) for i in range(0,100,10)]
    pop=[bin(i).count('1') for i in range(1024)]
    best=0
    costs=[999]*9+[s.count('1')]
    pref=[999]*100+[s.count('1')]
    for mask in range(1024):
        k=pop[mask]
        spare=[1<<i for i in range(10) if not mask>>i&1]
        z=[[pop[m&mask] for m in pair] for pair in cols]
        base=sum(map(min,z))
        pref[k*10]=min(pref[k*10],base)
        if base==0:
            best=max(best,k*10)
        for a in spare:
            inc=[min(pop[m&(mask|a)] for m in pair)-min(x) for pair,x in zip(cols,z)]
            for j in range(1,10):
                pref[k*10+j]=min(pref[k*10+j],base+max(0,j-10+sum(inc)))
            if base==0:
                best=max(best,10*k+10-sum(inc))
        for a,b in it.combinations(spare,2):
            v=0
            union=paircount=0
            for col,x in zip(cols,z):
                v+=min(t+int(bool(a&m and b&m)) for m,t in zip(col,x))
                if not base:
                    g=max(int(not a&m)+int(not b&m) for m,t in zip(col,x) if t==0)
                    union+=g>0
                    paircount+=g
            costs[k]=min(costs[k],v)
            if not base:
                best=max(best,k*10+(union if union<10 else paircount))
    return best,costs,pref


def combine(rows,n):
    b,w,p=rows[0]
    costs={k:w[k//10-1] for k in (40,60,80,100) if k<=n}
    if n>100:
        # A complete square permits reflecting both plaintext axes, hence
        # minimum suffix cost equals minimum prefix cost at every length.
        tail,_,t=rows[1]
        b=max(b,tail,p.count(0)+t.count(0)-2)
        for k in costs:
            costs[k]=min([costs[k]]+[p[k-h]+t[h] for h in range(1,len(t))])
    return dict(longest=b,miss=costs)


def main():
    start=time.perf_counter()
    cases=[(d,format(v,f'0{n}b')) for d in (2,3) for n in range(1,d*d+1) for v in range(2**n)]
    cases.extend((4,''.join(rng('tiny',n).choices('01',k=n))) for n in range(1,17))
    for (d,s),p in zip(cases,batch(cases)):
        assert tiny(d,s)==p,(d,s,p,tiny(d,s))
    wires=load()[2]
    items=[(10,''.join('01'[int((x-SHIFT[t%7])%83 not in range(30) and
                                 (x-SHIFT[t%7])%83<68)] for t,x in enumerate(w[i:i+100])))
           for w in wires for i in range(0,len(w),100)]
    all_cases=items+[(10,'0'*len(s)) for d,s in items]
    profiles=batch(all_cases)
    for (_,s),p in zip(all_cases,profiles):
        if '1' not in s: assert p==(len(s),[0]*(len(s)//10),[0]*(len(s)+1))
        elif len(s)==100: assert full(s)==p,(full(s),p)
    panels=[]
    for n in SIZES:
        m=1+(n>100)
        panels.append(combine(profiles[:m],n))
        profiles=profiles[m:]
    result=dict(tiny=len(cases),panels=panels,seconds=time.perf_counter()-start)
    print(result)
    (OUT/'relax.json').write_text(json.dumps(result,indent=1)+'\n')


if __name__=='__main__':
    main()
