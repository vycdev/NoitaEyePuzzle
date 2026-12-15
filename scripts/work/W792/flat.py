"""Full-coverage EN27 stress test. Hold the book back until both walks finish."""
from collections import Counter
import itertools
from random import Random

from common import (CELLS, EXES, W, frames, controls, order_for, run, label, event_list,
                    physical, verify, write, cpu)
from repeated import impose


def text(rng,skip):
    x=[]
    for i, size in enumerate(frames.LENGTHS):
        row=[rng.randrange(27) for _ in range(size-skip)]
        if i:
            k,base=max((frames.opening(i,h)-skip,h) for h in range(i))
            row[:k]=x[base][:k]
            used={s[k] for s in x if s[:k]==row[:k]}
            while row[k] in used:
                row[k]=rng.randrange(27)
        x.append(row)
    frames.check_openings(x,skip)
    return x


def make(index,bases):
    rng=Random(792980+index)
    name,frame,j,_,stop,fn=CELLS[index]
    deck=frames.initial(bases[name],frame)
    skip=2 if frame=='F2' else 0
    d=W.stream(stop,fn,max(frames.LENGTHS)-skip)
    for redraw in range(100):
        x=text(rng,skip)
        table=list(itertools.product(range(27),range(3)))
        twin=rng.choice(table)
        table.append(twin)
        rng.shuffle(table)
        ranks={pair:[i for i,p in enumerate(table) if p==pair] for pair in set(table)}
        profiles=[(rng.randrange(2),rng.randrange(3),rng.randrange(3)) for _ in range(27)]
        g=[rng.randrange(3) for _ in deck]
        free=[rng.randrange(3) for _ in range(2)]
        y,cards=[],[]
        for row in x:
            tail,held=deck[1:],deck[0]
            z,body,seen=[],[],Counter()
            for t,letter in enumerate(row):
                if t<2:
                    tag=free[t]
                else:
                    b=profiles[row[t-j]][0]
                    tag=(d[t]+g[held]+profiles[row[t-3+j]][1+b])%3
                key=letter,tag
                opts=ranks[key]
                rank=opts[seen[key]%len(opts)]
                seen[key]+=1
                tail[rank],held=held,tail[rank]
                tail=tail[rank+1:]+tail[:rank+1]
                z.append(rank)
                body.append(held)
            assert physical(deck,z)==body
            y.append(z)
            cards.append(body)
        frames.check_openings(y,skip)
        frames.check_openings(cards,skip)
        ev=event_list(y,cards,j)
        if any(len({e[k] for e in ev})!=82 for k in (1,2,3)) or len({e[4] for e in ev})!=83:
            continue
        assert set(g)=={0,1,2}
        packet=deck,y,cards,j
        book=[a for a,t in table],[t for a,t in table],profiles
        controls.roundtrip(bases[name],frame,1,y,table,x)
        verify(book,ev,d,packet,g)
        return packet,ev,d,g,redraw,book
    raise RuntimeError("no packet meeting coverage conditions")


def projection(ev,d,selector,target):
    # Initially allow one arbitrary entry per input pair. At a complete
    # leaf require one common entry for all selectors with the same bit.
    forms=[{i:1} for i in range(165)]
    forms[ev[0][1]]={}
    forms[-1]={}
    refs={}
    for t,a,s,o,g in ev:
        key=(s if selector is None else selector[s],o)
        row=a,g,d[t]
        if key in refs:
            assert impose(forms,row,refs[key])
        else:
            refs[key]=row
    fixed=0
    for g,form in enumerate(forms[82:-1]):
        if not form or set(form)=={-1}:
            if form.get(-1,0)!=(target[g]-target[82])%3:
                return -1
            fixed+=1
    return fixed


def main():
    start=cpu()
    bases=frames.decks()
    cases=[]
    for i,cell in enumerate(CELLS):
        packet,ev,d,g,redraw,_=make(i,bases)
        order=order_for(ev)
        seen=[[],[]]
        outcomes=[run(exe,ev,d,82,order,30,packet,collect=lst) for exe,lst in zip(EXES,seen)]
        a,b=outcomes
        result='UNKNOWN'
        fixed=[]
        if all(r['status']=='FEASIBLE' and r['covered'] for r in outcomes):
            for k in ('nodes','closed','leaves','paths','depth','failed_groupings'):
                assert a.get(k)==b.get(k)
            assert seen[0]==seen[1] and len(seen[0])==a['leaves']>0
            assert a['verified_predecessors']==b['verified_predecessors']==83
            fixed=[projection(ev,d,selector,g) for selector in seen[0]]
            if all(v==82 for v in fixed):
                result='FORCED'
        assert all(r['status']!='EMPTY' for r in outcomes)
        initial=projection(ev,d,None,g)
        repeats=len(ev)-len({(s,o) for t,z,s,o,h in ev})
        cases.append(dict(cell=label(cell),seed=792980+i,redraw=redraw,
                          initial=initial,repeats=repeats,forced_count=Counter(fixed),
                          order=order,walks=outcomes,status=result))
        print(i,initial,result,a['nodes'],a['leaves'],a['total_cpu'],b['total_cpu'],flush=True)
        write('flat.json',dict(cpu=cpu()-start,cases=cases))


if __name__=='__main__':
    main()
