"""Recount all exact clause embeddings and optima independently."""
from itertools import combinations
from collections import Counter
import json,time
import screen,replay

def counts(w,t):
    # First locate repeated classes, in decreasing multiplicity. Singleton
    # gaps are then expanded from right to left, with no greedy choices.
    groups=[[i for i in range(len(t)) if t[i]==c] for c in set(t)]
    groups.sort(key=lambda g:(-len(g),-g[0]))
    ranges={x:[i for i in range(1,len(w)) if w[i]==x] for x in set(w[1:])}
    points=[0]*len(t)
    used=set()
    best=[999]*3
    total=0
    def visit(z):
        nonlocal total
        if z==len(groups):
            total+=1
            span=points[19]+1-points[0]
            breaks=0
            jump=0
            for i in range(1,20):
                v=points[i]-points[i-1]
                if v>jump:
                    jump=v
                if i not in (5,11,13) and v!=1:
                    breaks+=1
            best[0]=min(span,best[0])
            best[1]=min(breaks,best[1])
            best[2]=min(jump,best[2])
            return
        indices=groups[z]
        if len(indices)==1:
            i=indices[0]
            prior=i-1
            while not points[prior]:
                prior-=1
            for p in range(points[prior]+i-prior,points[i+1]):
                x=w[p]
                if x not in used:
                    points[i]=p
                    used.add(x)
                    visit(z+1)
                    used.remove(x)
            points[i]=0
            return
        for x,where in ranges.items():
            if x in used:
                continue
            for pick in combinations(where,len(indices)):
                for i,j in zip(indices,pick):
                    points[i]=j
                last=0
                for i,p in enumerate(points,1):
                    if p:
                        if p-i<last or p-i>len(w)-21:
                            break
                        last=p-i
                else:
                    used.add(x)
                    visit(z+1)
                    used.remove(x)
                for i in indices:
                    points[i]=0
    visit(0)
    return dict(total=total,best=best)

def main():
    start=time.monotonic()
    report={}
    for k,w in replay.read().items():
        for mode in screen.MODES:
            t=screen.tokens(mode)[8:]
            d=counts(w,t)
            if d['total']:
                report[k+mode]=d
                print(k,mode,d,flush=True)
    links=json.loads((screen.OUT/'retag.json').read_text())
    for name,d in links.items():
        if isinstance(d,dict) and d['hits']:
            q=d['example']
            w=replay.read()[name[:2]][1:][::1-2*int(name[-1])]
            loc=[a for a,b in q['path']]+[q['T']]+q['indices']+[b for a,b in q['path']]
            assert sorted(set(loc))==loc and len(loc)==28
            assert Counter(q['middle'])==Counter(screen.MID)
            assert screen.conflict(screen.tokens('initial',q['middle']),[w[i] for i in loc]) is None
    report['seconds']=time.monotonic()-start
    print(report['seconds'])
    (screen.OUT/'check_clause.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    main()
