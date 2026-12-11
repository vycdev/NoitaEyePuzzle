"""Rebuild both calibration runs from draws, with rolling distinct counts."""
from collections import Counter
from itertools import product,combinations
from random import Random
from math import lcm
from time import perf_counter
from audit import read
from replay import physical

def sample(base,rng):
    for k,t in base.items():
        tail=list(t[25:])
        while True:
            for n in reversed(range(2,len(tail)+1)):
                j=n
                while j>=n:j=rng.getrandbits(n.bit_length())
                tail[n-1],tail[j]=tail[j],tail[n-1]
            v=bytes([t[24]]+tail)
            if not any(x==y for x,y in zip(v,v[1:])):break
        assert sorted(v)==sorted(t[24:])
        yield k,v

def rolling(tails,words,f):
    row=[]
    for w in words:
        n=len(w)
        unit=lcm(*range(1,n+1))
        K=len(set(w))
        F=sum(f[x] for x in set(w))*(unit//K)
        num=off=ds=fs=0
        for k,t in tails.items():
            pos=t.find(w)
            off+=int(pos>=0 and k in ('W2','W3'))
            while pos>=0:
                num+=1
                pos=t.find(w,pos+1)
            freq=[0]*83
            a=b=0
            for i,x in enumerate(t):
                if i>=n:
                    y=t[i-n]
                    freq[y]-=1
                    if not freq[y]:a-=1;b-=f[y]
                if not freq[x]:a+=1;b+=f[x]
                freq[x]+=1
                if i+1>=n:
                    ds+=a-K
                    fs+=b*(unit//a)-F
        row.extend([num,off,abs(ds),abs(fs)])
    return row

def verify(base,words,seed,goal,reference=None):
    rng=Random(seed)
    observed={k:bytes(t[24:]) for k,t in base.items()}
    f=Counter(x for t in observed.values() for x in t)
    rows=[rolling(observed,words,f)]
    for i in range(999):
        rows.append(rolling(dict(sample(base,rng)),words,f))
    if reference is not None:assert rows==reference
    ranks=[]
    for col in zip(*rows):
        # Descending count at each distinct threshold.
        freq=Counter(col)
        tail={v:sum(cnt for x,cnt in freq.items() if x>=v) for v in freq}
        ranks.append([tail[x] for x in col])
    minima=list(map(min,zip(*ranks)))
    assert [[v[0],sum(m<=v[0] for m in minima)] for v in ranks]==goal

def triple(b,m):
    # Cost one for any surviving conflict, two if all three survive unequal.
    pairs=[sum((x[t]!=y[t])<<t for t in range(m)) for x,y in combinations(b,2)]
    live=[(1<<m)-1 ^ (255<<p) for p in range(m-7)]
    a,c,d=pairs
    return min(bin((a&i&j)|(c&i&k)|(d&j&k)).count('1')+bin(a&c&d&i&j&k).count('1')
               for i,j,k in product(live,repeat=3))

def main():
    start=perf_counter()
    b=physical()
    for r in read('joint'):
        members=[b[k] for k in r['group']]
        m=r['m']
        if len(members)==3:
            assert triple(members,m)==r['cost']
        else:
            unmasked=[Counter(t[i] for t in members) for i in range(m)]
            assert sum(9-max(c.values()) for c in unmasked)-72==r['cost']
            assert all(max(unmasked[i].values())==max(Counter(t[i] for t,p in zip(members,r['starts'])
                    if i<p or i>=p+8).values()) for i in range(m))
    print('joint costs verified',perf_counter()-start,flush=True)
    s=read('screen')
    words=[bytes(r['word']) for r in s['words']]
    verify(b,words,457,[p for r in s['words'] for p in r['ranks']],read('scores'))
    print('all primary scores verified',perf_counter()-start,flush=True)
    spike=read('spike')
    b.update(spike['packets'])
    verify(b,words,45707,spike['ranks'])
    print('all spike ranks verified',perf_counter()-start)
if __name__=='__main__':main()
