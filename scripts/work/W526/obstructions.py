"""Which equality classes alone make the ordered template impossible?"""
from itertools import combinations,product
from collections import Counter
import json,time
import screen, replay, skips

def support(w,t):
    # Relaxed subsequence: choose the earliest available occurrence for a
    # letter already fixed by a previous constraint. Skip free slots in bulk.
    nexts=[{} for _ in range(len(w)+1)]
    for i in reversed(range(len(w))):
        nexts[i]=nexts[i+1].copy()
        nexts[i][w[i]]=i
    def test(active):
        positions=[i for i,c in enumerate(t) if c in active]
        seen={}
        # Filter candidate first occurrences by the last required position.
        def visit(j,delay):
            if j==len(positions):
                return True
            i=positions[j]
            c=t[i]
            if c in seen:
                k=nexts[i+delay].get(seen[c],len(w))
                return k-i<=len(w)-len(t) and visit(j+1,k-i)
            for x,k in nexts[i+delay].items():
                if k-i>len(w)-len(t):
                    continue
                # Every previously bound future occurrence must fit,
                # in order, even with the remaining letters free.
                seen[c]=x
                p=k
                for h in range(i+1,len(t)):
                    if t[h] in seen:
                        p=nexts[p+1].get(seen[t[h]],len(w))
                    else:
                        p+=1
                    if p-h>len(w)-len(t):
                        del seen[c]
                        break
                else:
                    ok=visit(j+1,k-i)
                    del seen[c]
                    if ok:
                        return True
            return False
        return visit(0,0)
    return test

def repeat(t):
    return ''.join(x for x in dict.fromkeys(t) if t.count(x)>1)

def slow(w,t,active):
    z=[c if c in active else i for i,c in enumerate(t)]
    return skips.tuples(w,z,True) is not None

def brute(w,t,active):
    return any(all(len({w[p] for p,c in zip(pick,t) if c==a})==1 for a in active)
               for pick in combinations(range(len(w)),len(t)))

def tiny():
    n=0
    for t in ['ABAB','ABBA','AAAB','AABB','ABAAB','ABABC']:
        for w in product(range(2),repeat=7):
            for a in subsets(repeat(t)):
                assert support(w,t)(a)==slow(w,t,a)==brute(w,t,a)
                n+=1
    return n

def subsets(alpha):
    return [''.join(p) for i in range(len(alpha)+1) for p in combinations(alpha,i)]

def boundary(masks,ok):
    return [s for s in masks if s not in ok and all(s.replace(c,'') in ok for c in s)]

def allsets(w,t):
    groups=repeat(t)
    masks=subsets(groups)
    test=support(w,t)
    # First method: test until a smaller impossible set is found.
    feasible=set()
    for a in masks:
        if all(a.replace(c,'') in feasible for c in a) and slow(w,t,a):
            feasible.add(a)
    # Second method: check every minimal failure and maximal success.
    # Monotonicity then gives both answers for the entire lattice.
    fail=boundary(masks,feasible)
    success=sorted(a for a in feasible if all(not set(a)<set(b) for b in feasible))
    assert all(not test(a) for a in fail)
    assert all(test(a) for a in success)
    hist=Counter(map(len,feasible))
    return feasible,dict(hist=hist,maximal=success,minimal_fail=fail)

def main():
    start=time.monotonic()
    report={'tiny':tiny()}
    b=screen.load()[0]
    for mode,t in zip(screen.MODES,replay.phrases(screen.MID)):
        anypanel=set()
        d=report[mode]={}
        for k,row in b.items():
            w=row[1:]
            ok,stats=allsets(w,t)
            anypanel|=ok
            stats['five']=[]
            for drop in combinations(range(7),2):
                z=''.join(c if i-21 not in drop else str(i-21) for i,c in enumerate(t))
                a=repeat(z)
                possible=slow(w,z,a)
                assert possible==support(w,z)(a)
                if possible:
                    stats['five'].append(drop)
            d[k]=stats
            print(mode,k,stats['hist'],len(stats['five']),flush=True)
        d['universal']=boundary(subsets(repeat(t)),anypanel)
        d['any_panel_hist']=Counter(map(len,anypanel))
        print(d['universal'])
    report['seconds']=time.monotonic()-start
    print(report['seconds'])
    (screen.OUT/'obstructions.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    main()
