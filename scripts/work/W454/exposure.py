"""Exact conditional nulls via integer generating functions."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
import json
from time import perf_counter
from screen import E, OUT, SPLITS, common, read
from blocks import indicator
from replay import reconstruct


def units(cells,scale):
    blocks=defaultdict(list)
    for (r,c),x in cells.items():
        triangle=(r//2, c//3, c%3>1-r%2)
        key={'cell':(r,c),'triangle':triangle,'band':r//2,'panel':0}[scale]
        blocks[key].append((r,x))
    return list(blocks.values())


def laws(block):
    scores=Counter()
    # collapsed configurations: empty, one with row and hit status,
    # two with co-location and both-hit status. Discard overflow.
    law=Counter()
    for s in SPLITS:
        pairs=[(r,*indicator(x,s)) for r,x in block]
        scores[sum(sum(v) for _,v,_ in pairs)]+=1
        clean=[(r,v) for r,v,ok in pairs if ok]
        k=len(clean)
        if k<=2:
            for i in s:
                where= -1 if not k else clean[0][0] if k==1 else int(clean[0][0]==clean[1][0])
                law[k,where,all(v[i] for _,v in clean)]+=1
    return scores,law


def event_counts(laws):
    state=Counter({(0,-1,True):1})
    for part in laws:
        new=Counter()
        for (k,r,h),w in state.items():
            for (j,t,g),v in part.items():
                if k+j<=2:
                    loc=r if j==0 else t if k==0 else int(r==t)
                    new[k+j,loc,h and g]+=w*v
        state=new
    counts=[state[2,r,h] for r in (0,1) for h in (False,True)]
    # Direct expansion by selecting one double or two singleton units.
    # Cleave the product of constant coefficients out of each term.
    empty=[d[0,-1,True] for d in laws]
    assert min(empty)>0
    z=1
    for v in empty:
        z*=v
    check=[0]*4
    singles=[[(r,h,w) for (k,r,h),w in d.items() if k==1] for d in laws]
    for i,d in enumerate(laws):
        factor=z//empty[i]
        for j in range(4):
            check[j]+=d[2,j//2,bool(j%2)]*factor
        for l in range(i):
            factor2=factor//empty[l]
            for r,h,a in singles[i]:
                for t,g,b in singles[l]:
                    check[2*(r==t)+(h and g)]+=a*b*factor2
    assert check==counts
    return counts


def poly(laws):
    # Kronecker substitution with enough bits to avoid all carries.
    bits=(126**len(laws)).bit_length()
    product=1
    offset=0
    dist=Counter({0:1})
    for scores in laws:
        low=min(scores)
        product*=sum(w<<((s-low)*bits) for s,w in scores.items())
        offset+=low
        new=Counter()
        for j,v in scores.items():
            for i,w in dist.items():
                new[i+j]+=v*w
        dist=new
    assert sum(dist.values())==126**len(laws)
    assert product==sum(w<<((i-offset)*bits) for i,w in dist.items())
    return dist


def replay_global(cells):
    result=Counter()
    score=Counter()
    for west in combinations(range(9),4):
        east=set(range(9))-set(west)
        ts=0
        for h in range(9):
            ok=[]
            for (r,c),x in cells.items():
                a={x[i] for i in east if i!=h}
                b={x[i] for i in west if i!=h}
                if not a&b:
                    own,opp=(a,b) if h in east else (b,a)
                    ts+=int(x[h] in own)-int(x[h] in opp)
                    if h in east and x[h] not in opp:
                        ok.append((r,x[h] in own))
            if h in east and len(ok)<=2:
                where=-1 if not ok else ok[0][0] if len(ok)==1 else int(ok[0][0]==ok[1][0])
                result[len(ok),where,all(v for r,v in ok)]+=1
        score[ts]+=1
    return score,result


def frac(a,b):
    if b==0:
        return None
    return {'fraction':str(Fraction(a,b)),'probability':a/b}


def main():
    start=perf_counter()
    cells=common(read())
    via=common(reconstruct())
    out={}
    for scale in ['cell','triangle','band','panel']:
        groups=units(cells,scale)
        if scale=='triangle':
            assert all(len(g)==3 for g in groups) and len(groups)==99
        scores,events=zip(*(laws(g) for g in groups))
        if scale=='panel':
            assert replay_global(via)==(scores[0],events[0])
        counts=event_counts(events)
        dist=poly(scores)
        n=sum(counts)
        obs=sum(sum(indicator(x,E)[0]) for x in cells.values())
        tail=sum(w for s,w in dist.items() if s>=obs)
        out[scale]=dict(units=len(groups),observed=obs,score_tail=frac(tail,sum(dist.values())),
                        two=frac(n,630**len(groups)),both_given_two=frac(counts[1]+counts[3],n),
                        same_and_both_given_two=frac(counts[3],n),
                        both_given_two_same=frac(counts[3],sum(counts[2:])),
                        two_counts=counts)
        print(scale,{k:v['probability'] if isinstance(v,dict) else v for k,v in out[scale].items() if k!='two_counts'})
    by={s:[sum(sum(indicator(x,s)[0]) for (r,c),x in cells.items() if (r<2)==first)
           for first in (True,False)] for s in SPLITS}
    top=max(by,key=lambda s:sum(by[s]))
    out['breakdown']=dict(physical=by[E],winner=by[top],ranks=[sum(a[i]>=by[E][i] for a in by.values()) for i in range(2)])
    print(out['breakdown'])
    out['elapsed']=perf_counter()-start
    print(out['elapsed'])
    (OUT/'exposure.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
