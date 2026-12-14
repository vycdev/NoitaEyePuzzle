"""Cross-sampler pre-deal state identifiability and exact deck/tail ambiguity."""
import itertools
from collections import Counter
import time
import random

from replay import A,P,S,ii,pick,checked,save
from census import cut,other_cut

GROUPS=[['exact','R','F','Math','Rndm'],['floor','T','MathFloor']]
ALL=sum(GROUPS,[])


def limits():
    rows=[]
    for i in range(82,73,-1):
        widths=[]
        for j in range(i+1):
            lo=min(cut(i,j,m) for m in ALL)
            hi=max(cut(i,j+1,m) for m in ALL)-1
            assert lo==min(other_cut(i,j,m) for m in ALL)
            assert hi==max(other_cut(i,j+1,m) for m in ALL)-1
            widths.append(hi-lo)
        b=max(widths)
        assert 0<b<P//2
        rows.append(dict(i=i,spread=b,max_at=widths.index(b)))
    return rows


def bands(p,a,m,n):
    # Positive d <= m with a*d in [-n,n] mod p, split at nearest multiples.
    for q in range((a*m+n)//p+1):
        yield from range(max(1,(p*q-n+a-1)//a),min(m,(p*q+n)//a)+1)


def candidates(p,a,cap):
    out=[]
    for d in bands(p,a,*cap[:2]):
        v=(a*d)%p
        for n in cap[2:]:
            v=(a*v)%p
            if n<v<p-n:
                break
        else:
            out.append(d)
    return out


def backwards(p,a,cap):
    # Iterate last state differences by their predecessor, in both signs.
    # Work with closed endpoints and use independent arithmetic to recover d1.
    inv=pow(a,-1,p)
    low,high=cap[-2:]
    found=[]
    for r in range((a*low)//p+1):
        for start,end in ((1,high),(p-high,p-1)):
            lo=max(1,(r*p+start-1)//a+1)
            hi=min(low,(r*p+end)//a)
            for x in range(lo,hi+1):
                u=x
                for m in reversed(cap[:-2]):
                    u=(u*inv)%p
                    if min(u,p-u)>m:
                        break
                else:
                    found.append(min(u,p-u))
    return sorted(found)


def uniqueness():
    rng=random.Random(688)
    for k in range(160):
        cap=[rng.randint(1,50) for _ in range(rng.randint(2,9))]
        a=rng.randrange(1,101)
        expected=[x for x in range(1,51) if all(min(x*pow(a,i,101)%101,-x*pow(a,i,101)%101)<=m
                                                 for i,m in enumerate(cap))]
        assert candidates(101,a,cap)==expected==backwards(101,a,cap)
    rows=limits()
    cap=[x['spread'] for x in rows]
    values=list(bands(P,A,*cap[:2]))
    sizes=[cap[0],len(values)]
    for k in range(3,10):
        mult=pow(A,k-1,P)
        lim=cap[k-1]
        values=[x for x in values if not lim<x*mult%P<P-lim]
        sizes.append(len(values))
        # Confirm both the final empty set and the last surviving positive set.
        if len(values)<100:
            assert values==backwards(P,A,cap[:k])
        if not values:
            sizes.extend([0]*(9-k))
            break
    assert len(sizes)==9
    return dict(max_spreads=rows,possible_differences=sizes,survivors=values,tiny=160)


def ambiguity(group):
    # Each cut partitions a small interval into up to len(group)-1 segments
    # on which the set of laws above the cut is constant. Each bit stands for
    # an unordered pair of laws, separate low/full and high/tail bits.
    pairs=list(itertools.combinations(group,2))
    names=['/'.join(p) for p in pairs]
    L=len(pairs)
    mask=(1<<L)-1
    bits={}
    events=0
    for i in range(1,83):
        factor=pow(A,-(83-i),P)
        for j in range(1,i+1):
            edges={m:cut(i,j,m) for m in group}
            assert all(x==other_cut(i,j,m) for m,x in edges.items())
            cuts=sorted(set(edges.values()))
            for lo,hi in zip(cuts,cuts[1:]):
                flags=sum(1<<k for k,(a,b) in enumerate(pairs) if (lo>=edges[a])!=(lo>=edges[b]))
                assert flags
                if i>=74:
                    flags|=flags<<L
                for x in range(lo,hi):
                    s=x*factor%P
                    assert (s*pow(A,83-i,P))%P==x
                    bits[s]=bits.get(s,0)|flags
                    events+=1
    summary=Counter(bits.values())
    results={}
    # Independent route using pairs separately. Disjoint laws cannot have
    # offsetting differences in a permutation with descending frozen slots.
    for k,(a,b) in enumerate(pairs):
        full=sum(v for m,v in summary.items() if m&(1<<k))
        nine=sum(v for m,v in summary.items() if m&(1<<(k+L)))
        all_decks=set()
        tails=set()
        inverse=ii.reverse(1)
        for i in range(82,0,-1):
            for j in range(1,i+1):
                lo,hi=sorted([other_cut(i,j,a),other_cut(i,j,b)])
                seed=lo*inverse%P
                for post in range(lo,hi):
                    assert ii.pick(post,i,a)!=ii.pick(post,i,b)
                    all_decks.add(seed)
                    if i>=74:
                        tails.add(seed)
                    seed+=inverse
                    if seed>=P:
                        seed-=P
            inverse=ii.reverse(inverse)
        assert (len(all_decks),len(tails))==(full,nine)
        witness=min(all_decks-tails)
        for z in [witness,min(tails)]:
            d,e=[checked(z,83,82,rule)['deck'] for rule in (a,b)]
            assert d!=e and (d[74:]==e[74:])==(z==witness)
        results[names[k]]=dict(distinct_full=full,distinct_nine=nine,same_nine_different_full=full-nine,
                               only_head_example=witness,tail_example=min(tails))
    same_nine=sum(v for x,v in summary.items() if x>>L==0)
    some_pair=sum(v for x,v in summary.items() if (x&mask)&~(x>>L))
    assert S not in bits
    return dict(laws=group,changed_draws=events,states_with_any_full_difference=len(bits),
                all_tails_equal_but_decks_differ=same_nine,any_pair_equal_tail_different_deck=some_pair,
                pairs=results)


if __name__=='__main__':
    a=time.monotonic()
    proof=uniqueness()
    print(proof,flush=True)
    stats=[]
    for group in GROUPS:
        stats.append(ambiguity(group))
        print(stats[-1],flush=True)
    save('ambiguity.json',dict(proof=proof,groups=stats,elapsed_s=time.monotonic()-a))
