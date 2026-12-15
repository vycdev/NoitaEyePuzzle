"""One case split following mandatory cycles in a partial map."""
from itertools import permutations
from collections import Counter
import json
from data815 import L,CORE,CELLS,OUT,model,packet
from search import cap,extract
from charts import materialize,endpoints
from bound import allowed
from obstruction import cycles,rank,prove,hypothesize
from run import save,Timer


def case_split(state,steps):
    charts,ineq,size=state
    banned=set(ineq)
    for r,x,y in steps:
        charts,banned=hypothesize(charts,banned,x,y)
    panels=[]
    for r,(a,b) in enumerate(zip(charts[::2],charts[1::2])):
        paths=list(endpoints(a,b))
        need=len(paths)+rank(a,b)-2
        if need<=0:
            continue
        edges={(i,j) for i,(x,_) in enumerate(paths) for j,(_,y) in enumerate(paths)
               if hypothesize(charts,banned,x,y)}
        on_cycle=set()
        for k in (1,2,3):
            for v in permutations(range(len(paths)),k):
                parts={(v[i-1],v[i]) for i in range(k)}
                if parts<=edges:
                    on_cycle.update(parts)
        assert on_cycle
        options=sorted((paths[i][0],paths[j][1]) for i,j in on_cycle)
        panels.append((len(options),r,options))
    if not panels:
        return None
    _,panel,options=min(panels)
    branches=[]
    for x,y in options:
        trial=hypothesize(charts,banned,x,y)
        failed,forced,last=prove((*trial,size),cycles)
        if not failed:
            return None
        branches.append(dict(pair=[x,y],forced=forced,last=last))
    return dict(panel=panel,branches=branches)


def run():
    t=Timer()
    pending=[]
    positive=0
    def accept(rows,cuts):
        nonlocal positive
        status,state=materialize(rows,cuts)
        assert status==4
        failed,steps,_=prove(state,cycles)
        assert not failed and not case_split(state,steps)
        positive+=1
    for starts,cuts,_ in json.loads((OUT/'boundary.json').read_text())['cases']['39']['examples']:
        accept(extract(L.EYES,list(zip([p for p,c in CORE],starts)),39),tuple(cuts))
    for cell in CELLS:
        for i in range(30):
            texts,loc,cuts,k,_=packet(*cell,i)
            accept(extract(model.encode(texts['long'],k),loc,35),cuts)
    for left in range(13):
        rows=tuple(tuple(L.EYES[p][c-left:c-left+40]) for p,c in CORE)
        for cuts in allowed(rows):
            status,state=materialize(rows,cuts)
            if status!=4:
                continue
            failed,steps,_=prove(state,cycles)
            if failed:
                continue
            pending.append(dict(left=left,cuts=cuts,steps=steps,proof=case_split(state,steps)))
    assert len(pending)==27
    closed=[r['proof'] for r in pending if r['proof']]
    sizes=Counter(len(p['branches']) for p in closed)
    print(positive,len(closed),sizes,flush=True)
    save('probe',dict(positive=positive,certified=len(closed),sizes=sizes,records=pending,timing=t.end()))


if __name__=='__main__':
    cap()
    run()
