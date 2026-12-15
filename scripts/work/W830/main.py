"""Run controls, matched reference, and all word starts, in that order."""
from base import *

def summary(res,stats):
    x,y,j,n=res
    local=[]
    for best,h in (x,y):
        dist=Counter(best)
        local.append([max(best),dist[max(best)],[[t,len({u for u,_ in arr}),len(arr)] for t,arr in sorted(h.items())],
                      [dist[i] for i in range(max(best)+1)]])
    return [local,[[split,ok,tests,len(h)] for split,ok,tests,h in j],n,stats]

def run():
    assert (OUT/'practice.json').exists()
    rows,models=inputs()
    cached={}
    data={}
    budgets={'eye':[1800.,1800.],'comp':[600.,600.]}
    for tag,rr,head in packets(rows):
        comparison=tag not in ('matched','full')
        rem=budgets['comp' if comparison else 'eye']
        before=rem[:]
        cells={}
        for a,(book,starts,_) in books().items():
            mask=(a,tag=='full')
            subset=starts if mask[1] else starts[:1000]
            if mask not in cached:
                ix=[]
                for r in range(2):
                    tic=time.process_time()
                    ix.append([Index(book,subset,a,r)]*2)
                    rem[r]-=time.process_time()-tic
                cached[mask]=ix
            for m in models:
                if head is not None:
                    m=m._replace(b=bytes(m.b[j] for j in head)+m.b[74:])
                for f in (1,3):
                    name=f'{a}/{m.name}/c{f}'
                    ws=[rr[i][f:f+64] for i in (0,6)]
                    res,stats=paired(m,cached[mask],ws,rem)
                    cells[name]=summary(res,stats)
        assert len(cells)==48
        data[tag]=dict(cpu=[u-v for u,v in zip(before,rem)],cells=cells)
        print(tag,data[tag]['cpu'],[max(c[0][j][0] for c in cells.values()) for j in (0,1)],
              sum(c[2] for c in cells.values()),flush=True)
        save('screen',data)
    print(budgets)

if __name__=='__main__':
    run()
