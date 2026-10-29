#!/usr/bin/env python3
"""Independent relative-permutation census and binary transfer fixture."""
import itertools, json, time
from collections import defaultdict
from pathlib import Path
HERE=Path(__file__).resolve().parent

def census():
    count=bad=created=erased=0
    for n in (5,6,7):
        # Relabel faces by inverse left deck: D=identity loses no equality cases.
        for perm in itertools.permutations(range(n)):
            for q,r in itertools.product(range(2),repeat=2):
                for vl,vr in itertools.product(range(-1,n),repeat=2):
                    l=2 if q==vl else q
                    j=perm[2] if perm[r]==vr else perm[r]
                    # Matrix row selectors: (guarded one-hot row) times permutation matrix.
                    left=[int(i==(2 if q==vl else q)) for i in range(n)]
                    row=2 if perm[r]==vr else r
                    right=[sum(int(i==row)*int(perm[i]==f) for i in range(n)) for f in range(n)]
                    physical=sum(x*y for x,y in zip(left,right))==1
                    pred=l==j
                    bad+=pred!=physical
                    raw=q==perm[r]
                    created+=pred and not raw
                    erased+=raw and not pred
                    count+=1
    return dict(cases=count,mismatches=bad,created=created,erased=erased,quantifiers='N=5,6,7; all N! relative permutations; qL,qR in bank {0,1}; independently lastL,lastR in {-1,0,...,N-1}; spare 2; common left-deck face relabeling')

def tick(deck,h,last,a):
    q=(sum(h)-a)%2
    face=deck[q]
    if face==last: face=deck[2]
    d=list(deck)
    x,y=((3,4) if a==0 else (4,5))
    d[x],d[y]=d[y],d[x]
    return tuple(d), (h[1],h[2],a), face

def fixture():
    ident=tuple(range(6)); h=(0,0,0)
    states={(ident,ident,h,h,-1,-1):1}
    sizes=[]
    for t in range(1,50):
        nxt=defaultdict(int)
        want=not (25<=t<=28 or 33<=t<=36)
        for (d,e,hl,hr,fl,fr),mass in states.items():
            for a in (0,1):
                b=1-a if t in (25,33) else a
                dl,hln,cl=tick(d,hl,fl,a); er,hrn,cr=tick(e,hr,fr,b)
                if (cl==cr)==want: nxt[(dl,er,hln,hrn,cl,cr)]+=mass
        states=nxt;sizes.append(len(states))
    total=sum(states.values()); nonid=sum(v for (d,e,*_),v in states.items() if d!=e)
    return dict(numerator=total,denominator=2**49,nonidentity=nonid,peak_states=max(sizes),final_states=len(states))
if __name__=='__main__':
    start=time.monotonic(); c=census(); f=fixture()
    result={'census':c,'fixture':f,'seconds':round(time.monotonic()-start,3)}
    (HERE/'FINITE.json').write_text(json.dumps(result,indent=2)+'\n')
    assert c['mismatches']==0
    assert (f['numerator'],f['denominator'],f['nonidentity'])==(916259635200,562949953421312,458129817600)
    print(json.dumps(result))
