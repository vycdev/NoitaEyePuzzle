"""Small certificate for the N/A obstruction, no other letters constrained."""
from itertools import combinations,product
from collections import Counter
import json,time,math
import screen,replay

slots=(1,6,9,11,12,20,22,27)
middle=sorted(set(range(8,21))-set(slots))
assert ''.join((screen.HEAD+screen.MID+screen.END)[i] for i in slots)=='NAANANNA'
assert len(middle)==9

def compressed(drop):
    return [i-sum(k<i for k in drop) for i in slots]

def ordered(w):
    fourths=[]
    for symbol in set(w):
        fourths.extend(combinations([i for i,x in enumerate(w) if x==symbol],4))
    assert len(fourths)==sum(math.comb(n,4) for n in Counter(w).values() if n>=4)
    for (a,b,c,d),(e,f,g,h) in product(fourths,repeat=2):
        yield (a,e,f,b,g,c,d,h)

def spaced(p,s):
    return all(y-x>=v-u for x,y,u,v in zip(p,p[1:],s,s[1:]))

def greedy(w,s):
    labels=[x for x,v in Counter(w).items() if v>=4]
    for n,a in product(labels,repeat=2):
        i=0
        for x,j in zip([n,a,a,n,a,n,n,a],s):
            try:
                i=w.index(x,i+j)
            except ValueError:
                break
            i-=j
        else:
            return True
    return False

def summarize(w):
    valid=[]
    total=0
    for p in ordered(w):
        total+=1
        if sorted(set(p))==list(p):
            valid.append(p)
    # Independent count by subsequence DP, per ordered label pair.
    count=0
    for n,a in product([x for x in set(w) if w.count(x)>=4],repeat=2):
        t=(n,a,a,n,a,n,n,a)
        ways=[1]+[0]*8
        for x in w:
            for j in range(7,-1,-1):
                if x==t[j]:
                    ways[j+1]+=ways[j]
        count+=ways[-1]
    assert count==len(valid)
    separated=[p for p in valid if spaced(p,slots)]
    full=[p for p in separated if p[0]>=1]
    assert bool(separated)==greedy(w,[i-1 for i in slots])
    assert bool(full)==greedy(w,slots)
    cache={}
    hist=Counter()
    for r in range(len(middle)+1):
        for drop in combinations(middle,r):
            s=tuple(compressed(drop))
            if s not in cache:
                ok=any(p[0]>=1 and spaced(p,s) for p in valid)
                assert ok==greedy(w,s)
                cache[s]=ok
            if cache[s]:
                hist[r]+=1
    return dict(pairs=total,order=len(valid),spacing=len(separated),edges=len(full),
                allowed_deletions=hist,profiles=len(cache))

def main():
    start=time.monotonic()
    t=screen.HEAD+screen.MID+screen.END
    w=replay.sig(t)
    assert summarize(w)['edges']==1
    assert not summarize(w[:-1]+[99])['order']
    assert summarize(w[1:])['spacing']==1 and not summarize(w[1:])['edges']
    report={}
    for k,b in replay.read().items():
        report[k]=[summarize(b[1:]),summarize(b[:0:-1])]
        assert report[k][0]['edges']==0
        print(k,report[k])
    report['seconds']=time.monotonic()-start
    (screen.OUT/'certificate.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    main()
