"""Sharpen the two relaxations only on G survivors. No traceback."""
import itertools
import json
import time
from collections import Counter
from fractions import Fraction

from mass import frequency, groups
from powers import laws
from screen import GOOD, LENGTHS, MENU, OUT, book, decode, encode, physical

Q=range(83)
bad=[int(x not in GOOD) for x in Q]
big=10000


def forward(w,key,k):
    a,b,c,d,mode=key
    assert mode=='P'
    n=len(w)
    inv=[0]*83
    for z in Q:
        inv[(a+b*z**d)%83]=z
    start=[big]*83
    start[66]=0
    layer={(0,0):start}
    def merge(ix,cost):
        if ix in layer:
            cost=list(map(min,cost,layer[ix]))
        layer[ix]=cost
    ends={}
    for i in range(n+1):
        nextrow={}
        for e in range(k+1):
            for h in range(-e,e+1):
                if (e,h) not in layer:
                    continue
                prev=layer[e,h]
                if i==n:
                    ends[h]=min(ends.get(h,big),min(prev))
                if e<k:
                    val=min(prev)
                    free=[val+u for u in bad]
                    merge((e+1,h+1),free)
                if i==n:
                    continue
                diff=inv[(w[i]-c*(i+h))%83]
                exact=[prev[(x-diff)%83]+bad[x] for x in Q]
                for ix,cost in [((e,h),exact)]+([((e+1,h-1),prev),((e+1,h),free)] if e<k else []):
                    nextrow[ix]=list(map(min,nextrow[ix],cost)) if ix in nextrow else cost
        layer=nextrow
    return ends


def backward(w,key,k,h):
    a,b,c,d,_=key
    n,m=len(w),len(w)+h
    # Suffix cost indexed by observed and corrected positions and
    # remaining edits, with each possible previous plaintext.
    nextrow={}
    for i in range(n,-1,-1):
        row={}
        for t in range(min(m,i+k),max(-1,i-k-1),-1):
            for left in range(abs((n-i)-(m-t)),k-abs(i-t)+1):
                if i==n and t==m:
                    row[t,left]=[0]*83
                    continue
                best=[big]*83
                if i<n and (t,left-1) in nextrow:
                    best=nextrow[t,left-1][:]
                if t<m:
                    for follow in (row,nextrow):
                        if (t+1,left-1) in follow:
                            free=min(v+bad[x] for x,v in enumerate(follow[t+1,left-1]))
                            best=[min(v,free) for v in best]
                    if (t+1,left) in nextrow:
                        diff=pow((w[i]-a-c*t)*pow(b,-1,83),pow(d,-1,82),83)
                        for x,v in enumerate(nextrow[t+1,left]):
                            best[x-diff]=min(best[x-diff],v+bad[x])
                row[t,left]=best
        nextrow=row
    return nextrow[0,k][66]


def checked(w,key,k):
    ans=forward(w,key,k)
    assert ans=={h:backward(w,key,k,h) for h in range(-k,k+1)}
    return ans


def gap_checks(eyes):
    rows=json.loads((OUT/'gaps.json').read_text())['exact_budget_outsiders']
    out=[]
    for j,key in enumerate(MENU):
        valid=[i for i,w in enumerate(eyes) if
               any(rows[9*j+i][e*e+e+h]*97<=(len(w)+h)*17
                   for e in range(4) for h in range(-e,e+1))]
        for triple in itertools.combinations(valid,3):
            assert key[-1]=='P'
            tiny=eyes[0][:7]
            def score(v):
                return sum(y not in GOOD for y in decode(v,key))
            brute={-1:min(score(tiny[:i]+tiny[i+1:]) for i in range(7))}
            for consume in [0,1]:
                brute[1-consume]=min(score(tiny[:i]+bytes([y])+tiny[i+consume:])
                                     for i in range(8-consume) for y in Q)
            assert checked(tiny,key,1)==brute
            for lang in ('EN','FI'):
                src=next(book(lang))[:55]
                clean=encode(src,key)
                changed=clean[:2]+bytes([(clean[2]+3)%83])+clean[3:9]+clean[10:]+bytes([1])
                assert checked(changed,key,3)[0]==0
            costs=[checked(eyes[i],key,3) for i in triple]
            margin=[min(v-17*(len(eyes[i])+h)//97 for h,v in r.items()) for i,r in zip(triple,costs)]
            out.append([j,triple,costs,margin])
    assert len(out)==3
    return out


def pooled(eyes):
    windows=json.loads((OUT/'mass.json').read_text())['windows']
    lim=[[max(v[str(len(w))][2] for v in windows.values()) for w in eyes],
         [17*len(w)//97 for w in eyes]]
    out=[]
    for law in laws:
        for f in 'PC':
            key=(*law,f)
            hist=[frequency(list(row),key) for row in eyes]
            for triple in groups[:-1]:
                vectors=list(zip(*(hist[i] for i in triple)))
                loss=sum(sorted(map(sum,vectors))[:38])
                for arm,limits in enumerate(lim):
                    bound=[limits[i] for i in triple]
                    if loss>sum(bound):
                        continue
                    strongest=None
                    for weight in itertools.product(range(11),repeat=3):
                        if not any(weight):
                            continue
                        def dot(v):
                            return sum(a*b for a,b in zip(weight,v))
                        rankcounts=list(map(dot,vectors))
                        left=sum(sorted(rankcounts)[:38])
                        right=dot(bound)
                        if left>right:
                            assert sum(max(0,sum(x>=h for x in rankcounts)-45)
                                       for h in range(1,max(rankcounts)+1))==left
                        record=(Fraction(left-right,sum(weight)),weight,left,right)
                        strongest=max(strongest,record) if strongest else record
                    out.append([arm,key,triple,*strongest[1:]])
    assert len(out)==6
    return out


if __name__=='__main__':
    start=time.monotonic()
    eyes=physical()[0]
    result=dict(gaps=gap_checks(eyes),mass=pooled(eyes))
    result['seconds']=time.monotonic()-start
    print(result)
    (OUT/'resolve.json').write_text(json.dumps(result)+'\n')
