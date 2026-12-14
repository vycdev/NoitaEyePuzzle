"""Count-preserving planted controls and a combinatorial bound under N."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import permutations
import json
from math import comb, perm, factorial, prod
from time import monotonic
from weave import (OUT, ARMS, WORDS, panels, rng, windows, draw, scramble,
                   pattern, templates, route, check_hit)
from words import BANK, layout, possible, independent_filter


def acceptance(v):
    # Glue selected consecutive occurrences of a rank into blocks, signed
    # inclusion-exclusion. The head's first block stays outside the shuffle.
    counts=Counter(v[1:])
    h=v[0]
    dp=Counter({0:1})
    for x,c in counts.items():
        new=Counter()
        for b in range(int(x!=h),c+1):
            coefficient=(-1)**(c-b)*comb(c-int(x!=h),c-b)
            for k,value in dp.items():
                new[k+b]+=value*coefficient*comb(k+b,b)
        dp=new
    ways=factorial(len(v)-1)//prod(factorial(c) for c in counts.values())
    return Fraction(sum(dp.values()),ways)


def injection(v,q):
    # Distinguish token classes of equal multiplicity, treating the
    # payload positions as a sample without replacement.
    demand=Counter(Counter(q).values())
    sizes=tuple(demand)
    goal=tuple(demand[x] for x in sizes)
    dp={tuple(0 for _ in goal):1}
    for c in Counter(v[1:]).values():
        new=defaultdict(int,dp)
        for k,r in enumerate(sizes):
            if r>c:
                continue
            for state,mass in dp.items():
                if state[k]==goal[k]:
                    continue
                add=state[:k]+(state[k]+1,)+state[k+1:]
                new[add]+=mass*(goal[k]-state[k])*perm(c,r)
        dp=new
    return Fraction(dp.get(goal,0),perm(len(v)-1,len(q)))


def bound(p):
    for i in range(40):
        rand=rng('bound',i)
        v=tuple(rand.randrange(4) for j in range(8))
        q=tuple(rand.randrange(4) for j in range(4))
        h=list(permutations(v[1:]))
        good=sum(all(a!=b for a,b in zip((v[0],)+z,z)) for z in h)
        match=sum(pattern(z[:len(q)])==pattern(q) for z in h)
        assert acceptance(v)==Fraction(good,len(h))
        assert injection(v,q)==Fraction(match,len(h))
    rows={}
    total=0
    for n,v in p.items():
        rate=acceptance(v)
        assert rate>0
        per=[injection(v,q) for t,q,f in templates(WORDS)]
        val=sum(per)*(len(v)-31)/rate
        rows[n]=dict(rate=float(rate),unconditional=list(map(float,per)),union=float(val))
        total+=val
    return dict(panels=rows,total=float(total),exact=str(total))


def make(p,a):
    r=rng('plant7-'+str(a),0)
    t,q,f=templates(WORDS)[a]
    assert possible(BANK,layout(ARMS[a]),a%2,q)=='possible'
    assert independent_filter(BANK,layout(ARMS[a]),a%2,q)
    packet,_=draw(p,r)
    for n,v in p.items():
        start=[1,(len(v)-30)//2,len(v)-31][a%3]
        count=Counter(v[1:])
        names={}
        for x,k in Counter(q).most_common():
            feasible=[j for j in count if j not in names.values() and count[j]>=k]
            if not feasible:
                break
            y=r.choice(feasible)
            names[x]=y
            count[y]-=k
        else:
            rem=list(count.elements())
            wire=tuple(names[x] for x in q)
            for i in range(10000):
                r.shuffle(rem)
                z=(66,*rem[:start-1],*wire,*rem[start-1:])
                if all(x!=y for x,y in zip(z,z[1:])):
                    packet[n]=z
                    assert Counter(z)==Counter(v) and z[start:start+31]==wire
                    check_hit(wire,t,route(*ARMS[a][:2]),WORDS)
                    return packet,n,start
    raise RuntimeError('No legal placement')


def indices(packet):
    direct=defaultdict(list)
    # Independent route using distances to immediately preceding copies.
    backward=defaultdict(list)
    for n,s,w in windows(packet):
        direct[pattern(w)].append((n,s))
        last={}
        signature=[]
        for j,c in enumerate(w):
            signature.append(j-last.get(c,j))
            last[c]=j
        backward[tuple(signature)].append((n,s))
    return direct,backward


def query(ix,ts,words):
    scores=[]
    for arm,(t,q,f) in zip(ARMS,ts):
        key=[0]*31
        for j,i in sorted(f):
            key[j]=j-i
        hit=ix[0].get(q,[])
        assert hit==ix[1].get(tuple(key),[])
        for n,s in hit:
            # First indices represent an injective relabelling.
            check_hit(q,t,route(*arm[:2]),words)
        scores.append(hit)
    return scores


def test(p,a):
    packet,n,s=make(p,a)
    ts=templates(WORDS)
    ix=indices(packet)
    obs=query(ix,ts,WORDS)
    assert (n,s) in obs[a]
    scores=[sum(map(len,obs[k::2])) for k in range(2)]
    tails=[]
    null={}
    for arm in ('N7','text7'):
        h=Counter()
        for i in range(1,1000):
            r=rng(arm+'-'+str(a),i)
            if arm=='N7':
                hits=query(indices(draw(packet,r)[0]),ts,WORDS)
            else:
                words=scramble(r)
                hits=query(ix,templates(words),words)
            h[tuple(map(len,hits))]+=1
        null[arm]=[[list(x),v] for x,v in h.items()]
        for k in range(2):
            tails.append((1+sum(v for x,v in h.items() if sum(x[k::2])>=scores[k]))/1000)
    adj=[0]*4
    for j,k in enumerate(sorted(range(4),key=tails.__getitem__)):
        adj[k]=min(1,max(max(adj),tails[k]*(4-j)))
    passed=all(tails[k]==.001 and adj[k]<=.05 for k in (a%2,2+a%2))
    print(a,n,s,scores,tails,passed,flush=True)
    return dict(site=[n,s],hits=obs,controls=null,raw=tails,holm=adj,passed=passed)


if __name__=='__main__':
    start=monotonic()
    p=panels()
    out=dict(bound=bound(p))
    print(out['bound']['total'],flush=True)
    out['tests']=[test(p,a) for a in range(8)]
    out['seconds']=monotonic()-start
    print(out['seconds'])
    (OUT/'sensitivity.json').write_text(json.dumps(out,indent=2)+'\n')
