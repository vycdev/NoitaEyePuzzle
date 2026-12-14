"""Enumerate alphabetic Euler trails of the wire from vertex at index 24."""
from collections import Counter
import itertools
import time
from draws import *

KEYS=[(a,b) for b in range(1,9) for a in range(1,min(8,b+1)+1)]


class Cap(Exception):
    pass


def visit(row,pair,physical,start=24):
    a,b=pair
    edges=[Counter() for _ in range(83)]
    for x,y in zip(row[start:],row[start+1:]):
        edges[x][y]+=1
    control=[]
    audit.scan(running.ranks([row])[0],a,b,True,control)
    nodes=0
    data=[Counter(),Counter()]
    best=[None,None]
    rejoin=[None,None]
    path=[row[0]]

    def dfs(state,peak,dist,last):
        nonlocal nodes
        nodes+=1
        if nodes>2_000_000:
            raise Cap
        t=len(path)
        v=path[-1]
        if t==len(row):
            assert v==row[-1]
            for i,n in enumerate((26,29)):
                if peak>=n:
                    continue
                data[i][dist]+=1
                choice=(dist,bytes(path))
                if not best[i] or best[i]<choice:
                    best[i]=choice
                if dist and last is not None and last<len(row)-1:
                    candidate=(len(row)-last-1,bytes(path))
                    if not rejoin[i] or rejoin[i]<candidate:
                        rejoin[i]=candidate
            return
        if physical:
            # Propose each decoded letter and test the resulting wire edge.
            for x in range(29):
                y=audit.CHART[v][(state.index(x)+17*t)%82]
                if (y!=row[t]) if t<=start else not edges[v][y]:
                    continue
                deck=list(state)
                for d,whole,left in audit.PATHS[x]:
                    if not (x+t+a*d)%(1+b):
                        i=next(i for i,c in enumerate(deck) if c in whole)
                        j=i+len(whole)
                        m=i+(len(left) if deck[i] in left else len(whole)-len(left))
                        deck[i:j]=deck[m:j]+deck[i:m]
                step(bytes(deck),x,y)
        else:
            # Propose each available edge and descend by current branch sizes.
            for y in [row[t]] if t<=start else edges[v]:
                if t>start and not edges[v][y]:
                    continue
                z=(y-(y>v)-17*t)%82
                low,high=0,82
                chain=[]
                while high-low>1:
                    m=(high+low)//2
                    chain.append(m)
                    rev=state>>m&1
                    size=high-m if rev else m-low
                    second=z>=size
                    if second:
                        z-=size
                    if rev^second:
                        low=m
                    else:
                        high=m
                if low>=29:
                    continue
                new=state
                for d,m in enumerate(chain):
                    if (low+t+a*d)%(b+1)==0:
                        new^=1<<m
                step(new,low,y)

    def step(state,x,y):
        t=len(path)
        v=path[-1]
        path.append(y)
        if t>start:
            edges[v][y]-=1
        oldpeak,dist,last=stack[-1]
        if y!=row[t]:
            dist+=1
            last=None
        elif dist and last is None and (state if physical else running.order(state))==control[t-1]:
            last=t
        stack.append((max(oldpeak,x),dist,last))
        dfs(state,*stack[-1])
        stack.pop()
        if t>start:
            edges[v][y]+=1
        path.pop()

    stack=[(0,0,None)]
    dfs(bytes(range(82)) if physical else 0,*stack[-1])
    return nodes,data,best,rejoin


def tiny():
    trials=paths=0
    for p in KEYS:
        for i in range(4):
            # small cycles whose wire vertices occur at least twice
            r=rng_for('W655','cycles',*p,i)
            v=[66]
            for _ in range(8):
                v.append(r.choice([u for u in (66,10,20,30) if u!=v[-1]]))
            u=visit(v,p,False,0)
            assert u==visit(v,p,True,0)
            expected=[Counter(),Counter()]
            for mid in set(itertools.permutations(v[1:-1])):
                w=[66,*mid,v[-1]]
                if Counter(zip(w,w[1:]))!=Counter(zip(v,v[1:])):
                    continue
                paths+=1
                x=audit.invert([w],(*p,0))[0]
                for j,n in enumerate((26,29)):
                    if max(x)<n:
                        expected[j][hamming([v],[w])]+=1
            assert expected==u[1]
            trials+=1
    return trials,paths


def combine(c,d):
    result=Counter()
    for x,r in c.items():
        for y,s in d.items():
            result[x+y]+=r*s
    return result


def main():
    before=time.process_time()
    books,counts,replay=sources()
    result=dict(tiny=tiny(),sources=[])
    for case in generate(books,'development',False):
        h=case['key'][2]
        strongest=None
        info=dict(full=0,pairs=0,nodes=0,peak=0,caps=[],survivors=[],rejoins=[None,None])
        for p in KEYS:
            w=emit(case['plain'],(*p,h))
            if not samples.full(w):
                continue
            assert w==audit.forward(case['plain'],(*p,h))
            info['full']+=1
            for q in KEYS:
                info['pairs']+=1
                totals=[Counter({0:1}),Counter({0:1})]
                options=[[],[]]
                joins=[[],[]]
                for i,row in enumerate(w):
                    try:
                        stats=visit(row,q,False)
                        assert stats==visit(row,q,True)
                    except Cap:
                        info['caps'].append((p,q,i))
                        break
                    nodes,data,best,rejoin=stats
                    info['nodes']+=nodes
                    info['peak']=max(info['peak'],nodes)
                    for j in (0,1):
                        totals[j]=combine(totals[j],data[j])
                        if best[j]:
                            options[j].append(list(best[j][1]))
                        if rejoin[j]:
                            joins[j].append((rejoin[j][0],i,list(rejoin[j][1])))
                    if not totals[1]:
                        break
                else:
                    for j,n in enumerate((26,29)):
                        if not totals[j]:
                            continue
                        far=options[j]
                        assert hamming(far,w)==max(totals[j])
                        tail=audit.invert(far,(*q,h))
                        assert max(max(b[1:]) for b in tail)<n
                        assert emit(tail,(*q,h))==far
                        info['survivors'].append([p,q,n,dict(totals[j])])
                        if joins[j] and p==q:
                            gain,i,body=max(joins[j])
                            if not info['rejoins'][j] or info['rejoins'][j][0]<gain:
                                assert audit.invert([body],(*p,h))[0][-gain:]==case['plain'][i][-gain:]
                                info['rejoins'][j]=[gain,p,i,body]
                        if j and max(totals[j])>=199 and (not strongest or max(totals[j])>strongest[0]):
                            samples.check_null(w,far)
                            strongest=(max(totals[j]),p,q,far)
        if strongest:
            o=running.solve(strongest[-1],running.tables_for(counts))
            audit.verify(strongest[-1],o,replay)
            info['selected']=[strongest,o]
        result['sources'].append(info)
        print(info['full'],info['nodes'],len(info['survivors']),len(info['caps']),flush=True)
    result['cpu']=time.process_time()-before
    write(OUT/'trails.json',result)


if __name__=='__main__':
    main()
