"""Recount aligned matches by adding shifted equality bit grids, no indexing by letter."""
from source import *
from replay import read,pairs,csv_rows,flag
from itertools import permutations,combinations
from functools import lru_cache

def clique(t,w):
    # Maximum subset avoiding every unequal-status position pair.
    conflicts=[0]*len(t)
    for i,c in enumerate(t):
        for j in range(i):
            if (t[j]==c)!=(w[j]==w[i]):
                conflicts[i]|=1<<j
                conflicts[j]|=1<<i
    @lru_cache(None)
    def branch(active):
        c=max(((bin(v&active).count('1'),i) for i,v in enumerate(conflicts) if active>>i&1),default=(0,0))
        if not c[0]:return bin(active).count('1')
        rem=active^(1<<c[1])
        return max(branch(rem),1+branch(rem&~conflicts[c[1]]))
    return branch((1<<len(t))-1)

def tests():
    for k in range(1,151):
        r=rng('link',k)
        t=r.choices('ABCD',k=9)
        w=r.choices(range(5),k=9)
        expected=next(n for n in range(9,-1,-1) if any(code([t[i] for i in sub])==code([w[i] for i in sub]) for sub in combinations(range(9),n)))
        assert clique(t,w)==expected
    for k in range(1,25):
        r=rng('links+',k)
        t='AABCDEFGAHIJK'
        w=[ord(c) for c in t]
        assert clique(t,w)==len(t)
        w[r.choice([0,1,8])]=82
        assert clique(t,w)==len(t)-1

def coordinates(a,b):
    j=0;z=0
    for v,w in zip(a,b):
        if v==w:
            yield from ((j+k,z+k) for k in range(len(v)))
        j+=len(v);z+=len(w)

def run():
    t0=time.perf_counter()
    tests()
    table=json.loads((OUT/'links.json').read_text())
    X=csv_rows()
    rec=read()
    arms=pairs(rec)
    stride=160
    E={(p,q):sum(1<<(stride*s+t) for s,c in enumerate(X[p]) for t,d in enumerate(X[q]) if c==d) for p,q in permutations(range(9),2)}
    @lru_cache(None)
    def mask(s,t):return ((1<<t)-1)*(((1<<(stride*s))-1)//((1<<stride)-1))
    out={}
    for arm,ps in arms.items():
        h=Counter();align=Counter();qual=[]
        for i,j in ps:
            _,_,a,c=rec[i];_,_,b,d=rec[j]
            u,v=flag(a),flag(b)
            L=len(u)+len(flag(c));R=len(v)+len(flag(d))
            e=[(m,r) for m,r in coordinates(a,b) if u[m]==v[r]]
            for (p,q),field in E.items():
                legal=mask(len(X[p])-L+1,len(X[q])-R+1)
                bits=[0]*5
                for m,r in e:
                    carry=(field>>(m*stride+r))&legal
                    z=0
                    while carry:
                        carry,bits[z]=carry&bits[z],carry^bits[z]
                        z+=1
                parts={0:legal}
                for z,plane in enumerate(bits):
                    if plane:
                        update={}
                        for n,m in parts.items():
                            yes=m&plane
                            if yes:update[n+(1<<z)]=yes
                            if m!=yes:update[n]=m^yes
                        parts=update
                for k,sub in parts.items():
                    align[k]+=bin(sub).count('1')
                    if k<8:continue
                    while sub:
                        pos=sub.bit_length()-1;sub^=1<<pos
                        s,t=divmod(pos,stride)
                        hits=[m for m,r in e if X[p][s+m]==X[q][t+r]]
                        assert len(hits)==k
                        n=clique([u[m] for m in hits],[X[p][s+m] for m in hits])
                        h[n]+=1
                        if n>=12:qual.append([i,j,p,s,q,t,n])
        expected=table[arm]
        assert {str(k):v for k,v in align.items()}==expected['align']
        assert {str(k):v for k,v in h.items()}==expected['hist']
        assert sorted(qual)==sorted(expected['qual'])
        out[arm]=dict(align=align,hist=h,qual=len(qual))
        print(arm,h,len(qual),flush=True)
    out['seconds']=time.perf_counter()-t0
    save('linkcheck',out)
if __name__=='__main__':run()
