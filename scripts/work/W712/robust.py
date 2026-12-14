"""Possible locations for two calls with the PM/CRT choice allowed per swap.
No starting-state search. Each layer has nodes indexed by total raw draws.
"""
import collections
import itertools
import random
import time

from history import R,save
from streams import PM,CRT
from recording import args
from deal import eyes,ref,S,more,swap


def steps(n,asc,single):
    return (list(range(1,n)) if asc else list(range(n-1,0,-1)))+([0] if single else [])


def graph(family,start,schedule):
    # All allowed transitions, including rejection. Edges (raw_count,j) -> next raw count.
    nodes={0:start}
    layers=[]
    ways={0:1}
    for i in schedule:
        edges=set()
        after={}
        for d,x in nodes.items():
            for opt in (False,True):
                if family=='PM':
                    s=PM(x)
                    j=s.integer(0,i,'R' if opt else 'T')
                else:
                    s=CRT(x)
                    j=s.index(i+1,opt)
                assert after.setdefault(d+s.n,s.s)==s.s
                edges.add((d,d+s.n,j))
        counts=collections.Counter()
        for d,e,_ in edges:
            counts[e]+=ways[d]
        layers.append((i,edges))
        nodes=after
        ways=counts
    return layers,nodes,sum(ways.values())


def mirror_graph(family,start,schedule):
    # Different generation by absolute draw number, precomputed value stream.
    support={0}
    layers=[]
    state=[start]
    while len(state)<len(schedule)+32:
        if family=='PM':
            state.append(ref.advance(state[-1]))
        else:
            state.append((214013*state[-1]+2531011)%(1<<32))
    for i in schedule:
        edges=set()
        for d in support:
            if family=='PM':
                for law in 'RT':
                    edges.add((d,d+1,ref.pick(state[d+1],i,law)))
            else:
                e=d
                while True:
                    e+=1
                    if e>=len(state):
                        state.append((214013*state[-1]+2531011)%(1<<32))
                    x=(state[e]>>16)&32767
                    q,j=divmod(x,i+1)
                    ok=(q+1)*(i+1)<=32768
                    if e==d+1 or ok:
                        edges.add((d,e,j))
                    if ok:
                        break
        support={e for _,e,_ in edges}
        layers.append((i,edges))
    return layers,{e:state[e] for e in support}


def forward(n,layers,history=None):
    # Exact reachable labels for one slot at a time represented by bit masks.
    states={0:[1<<i for i in range(n)]}
    for i,edges in layers:
        if history is not None:
            history.append(states)
        result={}
        for d,e,j in edges:
            row=states[d].copy()
            row[j],row[i]=row[i],row[j]
            prev=result.setdefault(e,[0]*n)
            for k,x in enumerate(row):
                prev[k]|=x
        states=result
    return states


def backward(slot,end,layers):
    states={(end,slot)}
    for i,edges in reversed(layers):
        states={(d,j if k==i else i if k==j else k)
                for t,k in states for d,e,j in edges if e==t}
    return sorted(k for d,k in states if d==0)


def simultaneous(targets,layers,ends,n):
    # Track all final slots back to initial positions.
    states={(d,tuple(pos for pos,_ in targets)) for d in ends}
    peak=len(states)
    history=[]
    forward(n,layers,history)
    values=[v for _,v in targets]
    for (i,edges),support in zip(reversed(layers),reversed(history)):
        states={(d,tuple(i if x==j else j if x==i else x for x in coords))
                for t,coords in states for d,e,j in edges if e==t}
        states={(d,coords) for d,coords in states if
                all((support[d][pos]>>v)&1 for pos,v in zip(coords,values))}
        if not states:
            return [False,peak]
        peak=max(peak,len(states))
        if peak>200000:
            return ['UNKNOWN',peak]
    return [(0,tuple(v for _,v in targets)) in states,peak]


def candidate(n,cards,options,layers,ends):
    targets=list(zip(range(n-len(cards),n),cards))
    absent=[p for p,v in targets if v not in options[p]]
    if absent:
        return dict(possible=False,absent=absent)
    ok,peak=simultaneous(targets,layers,ends,n)
    return dict(possible=ok,absent=[],peak=peak)


def compute(family,start,schedule,n,cards):
    layers,ends,paths=graph(family,start,schedule)
    assert (layers,ends)==mirror_graph(family,start,schedule)
    f=forward(n,layers)
    options={}
    for pos in range(n-len(cards),n):
        candidates=set()
        for e,row in f.items():
            loc=backward(pos,e,layers)
            assert sum(1<<j for j in loc)==row[pos]
            candidates.update(loc)
        options[pos]=sorted(candidates)
    return dict(paths=paths,ends=ends,options=options,
                slots=candidate(n,cards,options,layers,ends),
                pop=candidate(n,cards[::-1],options,layers,ends))


def checks():
    rng=random.Random(712)
    tiny=plants=traces=excluded=0
    # Include starts deliberately forcing a CRT rejection at the first down width.
    for n in range(2,7):
        for family in ['CRT','PM']:
            for flags in itertools.product((0,1),repeat=4):
                sch=steps(n,*flags[:2])+steps(n,*flags[2:])
                start=rng.randrange(1,2147483647)
                if family=='CRT' and flags[0]==0:
                    start=((32767*65536-2531011)*pow(214013,-1,1<<32))%(1<<32)
                layers,ends,paths=graph(family,start,sch)
                assert (layers,ends)==mirror_graph(family,start,sch)
                f=forward(n,layers)
                # Full physical decks, no merging.
                work=[(list(range(n)),0)]
                for i,edges in layers:
                    work=[(swap(pack.copy(),[(i,j)]),e) for pack,h in work for d,e,j in edges if d==h]
                assert len(work)==paths
                traces+=paths
                for d in ends:
                    for k in range(n):
                        support=sorted({a[k] for a,e in work if d==e})
                        assert support==backward(k,d,layers)
                        assert f[d][k]==sum(1<<v for v in support)
                possible={tuple(a) for a,_ in work}
                for p in itertools.permutations(range(n)):
                    result,_=simultaneous(list(enumerate(p)),layers,ends,n)
                    assert result==(p in possible)
                    excluded+=int(not result)
                    tiny+=1
    for family in ('CRT','PM'):
        for flags in itertools.product((0,1),repeat=4):
            sch=steps(83,*flags[:2])+steps(83,*flags[2:])
            start=rng.randrange(1,2147483647)
            g=PM(start) if family=='PM' else CRT(start)
            pack=list(range(83))
            for i in sch:
                j=g.integer(0,i,rng.choice('RT')) if family=='PM' else g.index(i+1,rng.choice([True,False]))
                pack[i],pack[j]=pack[j],pack[i]
            out=compute(family,start,sch,83,pack[-9:])
            assert out['slots']['possible'] is True,(start,family,flags,out)
            plants+=1
    return dict(tiny=tiny,impossible=excluded,traces=traces,plants=plants)


def main():
    ctrl=checks()
    c0,_=eyes()
    pos=compute('PM',S,steps(83,0,0),83,c0)
    assert pos['slots']['possible'] is True
    rows=[]
    for family,n in itertools.product(('CRT','PM'),(0,2)):
        for arg in args(n)[:2 if family=='CRT' else 1]:
            start=(arg%(1<<32)) if family=='CRT' else more(arg,2)[-1]
            for flags in itertools.product((0,1),repeat=4):
                sch=steps(83,*flags[:2])+steps(83,*flags[2:])
                data=compute(family,start,sch,83,c0)
                rows.append(dict(family=family,setup=n,start=start,flags=flags,**data))
    print(ctrl)
    for family in ('PM','CRT'):
        sub=[r for r in rows if r['family']==family]
        print(family,len(sub),min(r['paths'] for r in sub),max(r['paths'] for r in sub))
        for mode in ('slots','pop'):
            print(mode,collections.Counter(len(r[mode]['absent']) for r in sub),
                  collections.Counter(r[mode]['possible'] for r in sub))
    save(R/'robust.json',dict(controls=ctrl,positive=pos,flags='ascending1,singleton1,ascending2,singleton2',rows=rows))


if __name__=='__main__':
    start=time.monotonic()
    main()
    print('elapsed',time.monotonic()-start)
