"""Enumerate edits that may perturb the clock on their own position."""
from collections import Counter
from itertools import combinations, product, permutations
from time import perf_counter
import json
from price import OUT, atlas, GEAR, shape
from wheelcheck import TEETH

STEPS=((1,1),(0,1),(2,1),(1,0),(1,2))
NAMES=['normal','hold_left','double_left','hold_right','double_right','flexible']


def menus(w):
    for k in range(3):
        for edited in combinations(range(w),k):
            for rules in product(range(5),repeat=k):
                yield dict(zip(edited,rules))


def travel(n,p,w):
    return [sum(GEAR[t%17] for t in range(p,p+i))%n for i in range(w+2)]


def forward(n,p,q,w,edits):
    # Physical simulation advancing by one tooth at a time
    disks=[list(range(n)),list(range(n))]
    ptr=[p,q]
    for i in range(w):
        yield tuple(disks)
        for leg,clocks in enumerate(STEPS[edits.get(i,0)]):
            for _ in range(clocks):
                h=TEETH[ptr[leg]%17]%n
                disks[leg]=disks[leg][h:]+disks[leg][:h]
                ptr[leg]+=1


def fit(s,n,U,V,edits):
    # Express constraints as per-class allowed difference masks.
    masks=[(1<<n)-1]*(max(s)+1)
    l=r=0
    for i,c in enumerate(s):
        bit=1<<((V[r]-U[l])%n)
        if i in edits:
            masks[c]&=~bit
            a,b=STEPS[edits[i]]
            l+=a
            r+=b
        else:
            masks[c]&=bit
            l+=1
            r+=1
        if not masks[c]:
            return
    return masks


def audit(edits,groups):
    # Independently integrate clock events, only visiting repeated
    # classes (a singleton permits either retained or paid status).
    e=sorted(edits)
    d=[]
    for i in groups:
        a=i+sum(STEPS[edits[t]][0]-1 for t in e if t<i)
        b=i+sum(STEPS[edits[t]][1]-1 for t in e if t<i)
        d.append((a,b))
    return d


def chart(s,p,q,n,edits,masks):
    X,Y=[],[]
    for mask in masks:
        d=(mask&-mask).bit_length()-1
        x=next(x for x in range(n) if x not in X and (x+d)%n not in Y)
        X.append(x)
        Y.append((x+d)%n)
    for i,(l,r) in enumerate(forward(n,p,q,len(s),edits)):
        a=l.index(X[s[i]])
        b=r.index(Y[s[i]])
        assert (a!=b)==(i in edits) and l[a]==X[s[i]] and r[b]==Y[s[i]]
    return [X,Y]


def tiny():
    stats=Counter()
    # Enumerate both injections modulo class reordering. All ordered
    # differences are reachable at k<=4, which permits a bitset oracle.
    lookup={}
    for k in range(1,5):
        allowed=set()
        for x in combinations(range(7),k):
            for y in permutations(range(7),k):
                vals=tuple((b-a)%7 for a,b in zip(x,y))
                if vals not in allowed:
                    allowed.update(permutations(vals))
        assert len(allowed)==7**k
        bits=[[0]*7 for _ in range(k)]
        for t,z in enumerate(sorted(allowed)):
            for c,v in enumerate(z):
                bits[c][v]|=1<<t
        lookup[k]=((1<<len(allowed))-1,bits)
    shapes=sorted(set(shape(t) for t in product(range(4),repeat=4)))
    for p,q in product(range(17),repeat=2):
        U,V=travel(7,p,4),travel(7,q,4)
        for edits in menus(4):
            sep=[r[l.index(0)] for l,r in forward(7,p,q,4,edits)]
            for s in shapes:
                ok,bits=lookup[max(s)+1]
                for i,c in enumerate(s):
                    block=bits[c][sep[i]]
                    ok &= ~block if i in edits else block
                assert bool(ok)==bool(fit(s,7,U,V,edits))
                stats['tiny']+=1
                stats['tiny_pass']+=bool(ok)
    return stats


def cell(s,p,q,stats,checks):
    w=len(s)
    U,V=travel(83,p,w),travel(83,q,w)
    # Independent distances from actual single-step wheels.
    physical=[r[l.index(0)] for l,r in forward(83,p,q,w+2,{})]
    left,right=zip(*forward(83,p,q,w+2,{}))
    assert physical==[(v-u)%83 for u,v in zip(U,V)]
    report={}
    for edits,comparisons in checks:
        stats['cells']+=1
        masks=fit(s,83,U,V,edits)
        # Compare any retained occurrence to the other occurrences
        # of its class. At most two edits cannot ban all 83 differences.
        valid=True
        for a,b,c,d,equal in comparisons:
            if (right[b][left[a].index(0)]==right[d][left[c].index(0)])!=equal:
                valid=False
                break
        assert valid==bool(masks)
        if not valid:
            continue
        stats['pass']+=1
        policies=[5]+[j for j in range(5) if all(t==j for t in edits.values())]
        for j in policies:
            if NAMES[j] not in report:
                report[NAMES[j]]=dict(edits=edits,sites=chart(s,p,q,83,edits,masks))
    return report


def cases(s):
    groups=[[i for i,x in enumerate(s) if x==v] for v in set(s) if s.count(v)>1]
    ids=[i for g in groups for i in g]
    checks=[]
    for edits in menus(len(s)):
        at=dict(zip(ids,audit(edits,ids)))
        comp=[]
        for g in groups:
            keep=[i for i in g if i not in edits]
            if keep:
                i=keep[0]
                comp.extend((*at[i],*at[j],j not in edits) for j in g if j!=i)
        checks.append((edits,comp))
    return checks


def main():
    start=perf_counter()
    stats=tiny()
    print(stats,perf_counter()-start,flush=True)
    data={}
    rows=json.loads((OUT/'prices.json').read_text())
    legs=iter(atlas())
    for row in rows:
        pid,m,a,x=next(legs)
        _,n,b,y=next(legs)
        assert pid==row['id']
        s=shape(x)
        checks=cases(s)
        answers=[cell(s,p,(p+b-a)%17,stats,checks) for p in range(17)]
        for r,z in zip(row['cells'],answers):
            assert (r['cost']<=2)==('normal' in z)
            if 'normal' in z:
                assert len(z['normal']['edits'])==r['cost']
        data[pid]=answers
        print(pid,[sum(name in z for z in answers) for name in NAMES],perf_counter()-start,flush=True)
    common={name:[sum(name in data[r['id']][(r['starts'][0]+h)%17] for r in rows) for h in range(17)] for name in NAMES}
    data.update(common=common,stats=stats,seconds=perf_counter()-start)
    print(common,stats,data['seconds'])
    (OUT/'timing.json').write_text(json.dumps(data,separators=(',',':'))+'\n')


if __name__=='__main__':
    main()
