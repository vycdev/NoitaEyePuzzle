import heads
from routes import *
from front import Native

def group(ids,r):
    if not ids:
        if not r:yield []
        return
    if r>size(ids) or not r:return
    top=ids&-ids
    rest=ids^top
    free=rest
    while True:
        for tail in group(rest^free,r-1):
            yield [free|top]+tail
        if not free:break
        free=(free-1)&rest

def run():
    base=json.loads((out/'heads.json').read_text())
    masks=sorted((m for m in range(512) if any(m&t==m for t in base['maximal'])),key=lambda m:(-size(m),m))
    d=dict(rejected=[])
    for r in range(1,10):
        for m in masks:
            for blocks in group(511^m,r):
                mode=[66 if m>>p&1 else 83+next(j for j,b in enumerate(blocks) if b>>p&1) for p in range(9)]
                z=heads.evaluate(511,mode)
                rec=dict(ordinary=m,blocks=blocks,mode=mode,decision=z)
                print(m,blocks,z['status'],flush=True)
                if z['status']=='SAT':
                    choices=[z['route'][v] for v in mode]
                    assert len(set(choices)-{z['route'][66]})==r
                    d.update(solution=rec,choices=choices,extra=r)
                    return d
                z['audit']=heads.evaluate(511,mode,True)
                assert z['audit']['status']=='UNSAT'
                d['rejected'].append(rec)
    raise AssertionError

if __name__=='__main__':
    heads.data=frames()['body']
    heads.first=Native('typed')
    heads.second=Native('partition')
    start=time.perf_counter()
    d=run()
    d['wall']=time.perf_counter()-start
    (out/'extra.json').write_text(json.dumps(d,indent=1)+'\n')
    heads.first.close()
    heads.second.close()
