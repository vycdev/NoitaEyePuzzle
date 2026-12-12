"""Contradictions independent of the ciphertext chart, without choosing one."""
from collections import Counter, defaultdict
from itertools import permutations
import time
from trial import ABC, OUT, MENU, M, data, encode, verses, json
from verify import KEY, rng


def build(packet,tag):
    """Literal directed differences, independent of matrix construction."""
    bins=defaultdict(list)
    for i,r in enumerate(packet):
        for j in range(0,len(r)-2,3):
            a,b,c=r[j:j+3]
            edges={'F':[(a,c,0),(c,b,2)],'R':[(b,c,0),(b,a,1)],
                   'I':[(a,None,0),(b,None,1),(c,None,2)]}[tag[-1]]
            for u,v,l in edges:
                word=KEY[tag[l]]
                shift=ord(word[(j//3)%len(word)])-65
                sign=1
                if v is not None and u>v:
                    u,v,sign=v,u,-1
                bins[u,v].append((i,j+l,sign,shift))
    return bins


def vote(bins,lo,hi):
    loss=0
    first=None
    for (u,v),group in bins.items():
        if len(group)==1 and u!=v:
            # At least two ranks are offered in the three explicit profile tests.
            assert hi-lo>1
            continue
        residues=range(83) if v is None else ([0] if u==v else range(1,83))
        cost=min(sum((s*x-k-lo)%83>=hi-lo for _,_,s,k in group) for x in residues)
        loss+=cost
        if cost and first is None:
            first=[u,v,group,cost]
    if v is None:
        allowed={(k+x)%83 for group in bins.values() for _,_,_,k in group for x in range(lo,hi)}
        loss=max(loss,sum(sorted(map(len,bins.values()))[:max(0,len(bins)-len(allowed))]))
    return loss,first


def masks(packet,order,mode):
    groups=defaultdict(list)
    for x in packet:
        for i in range(len(x)//3):
            for word,row in zip(order,M[3,mode][1]):
                if sum(t>0 for t in row)>2:
                    continue
                coeff=Counter()
                for v,a in zip(x[3*i:3*i+3],row):
                    if a:
                        coeff[v]+=1 if a==1 else -1
                # Preserve loops even if both coefficients cancel.
                symbols=tuple(sorted(coeff))
                sign=coeff[symbols[0]]
                groups[symbols].append((sign,ABC.index(word[i%len(word)])))
    return groups


def depth(groups,lo,hi,zero_only=False):
    cost=allrank=0
    allbits=(1<<83)-1
    for symbols,g in groups.items():
        common=allbits if len(symbols)==1 else allbits-1
        sets=[]
        for sign,k in g:
            if sign:
                allowed=sum(1<<((sign*(p+k))%83) for p in range(lo,hi))
            else:
                allowed=allbits if (-k-lo)%83<hi-lo else 0
            allrank|=allowed
            sets.append(allowed)
            common&=allowed
        if not common:
            if zero_only:
                return 1
            freq=max(sum(m>>x&1 for m in sets) for x in range(int(len(symbols)==2),83))
            cost+=len(g)-freq
    if all(len(x)==1 and g[0][0]==1 for x,g in groups.items()):
        cost=max(cost,sum(sorted(map(len,groups.values()))[:max(0,len(groups)-bin(allrank).count('1'))]))
    return cost


def threshold(bins,groups):
    # Independent first feasible width from direct distances to the interval origin.
    val=1
    shifts=set()
    for (a,b),g in bins.items():
        residues=range(83) if b is None else ([0] if a==b else range(1,83))
        val=max(val,1+min(max((s*x-k)%83 for _,_,s,k in g) for x in residues))
        shifts.update(k for _,_,_,k in g)
    if b is None:
        while len({(x+k)%83 for k in shifts for x in range(val)})<len(bins):
            val+=1
    left,right=0,83
    while right>left+1:
        mid=(left+right)//2
        if depth(groups,0,mid,True):
            left=mid
        else:
            right=mid
    assert val==right
    return val


def controls():
    for tag,order,mode in MENU:
        for j,s in enumerate(verses()):
            perm=list(range(83))
            rng('shuffle'+tag,j).shuffle(perm)
            pkt=[[perm[x] for x in encode(s[i:i+135],order,mode)] for i in range(0,900,100)]
            assert vote(build(pkt,tag),0,30)[0]==depth(masks(pkt,order,mode),0,30)==0
    for tag,order,mode in MENU:
        if mode=='I':
            continue
        for pkt in ([[2,2,2]],[[2,3,4],[4,3,2]],[[2,3,4],[3,2,4]]):
            loss=vote(build(pkt,tag),0,30)[0]
            assert depth(masks(pkt,order,mode),0,30)==loss
            if pkt==[[2,2,2]]:
                assert loss==2
    # Finite three-label chart census checks that independent local costs never overstate.
    total=0
    for tag,order,mode in MENU:
        pkt=[[2,3,4],[4,2,3],[2,4,3]]
        local=vote(build(pkt,tag),0,30)[0]
        for chart in permutations([0,5,39,44,82],3):
            bad=0
            for r in pkt:
                for row,w in zip(M[3,mode][1],order):
                    if sum(x>0 for x in row)<=2:
                        bad+=(sum(a*chart[b-2] for a,b in zip(row,r))-ABC.index(w[0]))%83>=30
            assert bad>=local
            total+=1
    return total


def main():
    start=time.perf_counter()
    checks=controls()
    _,_,packet=data()
    details={}
    for tag,order,mode in MENU:
        bins=build(packet,tag)
        groups=masks(packet,order,mode)
        assert sum(map(len,bins.values()))==sum(map(len,groups.values()))
        results=[]
        for lo,hi in [(0,30),(0,36),(-15,30)]:
            cost,witness=vote(bins,lo,hi)
            assert cost==depth(groups,lo,hi)
            results.append([cost,witness])
        cut=threshold(bins,groups)
        details[tag]=dict(profiles=results,first_width=cut)
        print(tag,[x[0] for x in results],cut)
    (OUT/'chart.json').write_text(json.dumps(dict(details=details,finite=checks,
        seconds=time.perf_counter()-start),indent=1)+'\n')


if __name__=='__main__':
    main()
