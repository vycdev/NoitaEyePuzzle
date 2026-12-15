"""Follow-ups 1a and 2. Use unchanged decisions on necessary subproblems."""
from concurrent.futures import ThreadPoolExecutor
import json
import math
from inputs import (IDS, L, OUT, HERE, base, cell, eyes, prepare, replay, traces, save, digest)
from controls import fmt, invoke
from last import pair
from run import ROUTES, stamp


def read(name):
    return json.loads((OUT/(name+'.json')).read_text())


def subset(w,omit=-1,end=64):
    return [v[:end+1] if end else v for i,v in enumerate(w) if i!=omit]


def masks():
    yield -1,64
    for i in range(9):
        yield i,0


def check():
    for path,sha in read('run_sources').items():
        assert digest((HERE/path).read_bytes())==sha
    checks=[]
    for cid in IDS:
        c,_,_,pins,tests=pair(cid)
        _,reset=pins[0][1:]
        pre=list(map(int,pins[0][0].splitlines()[-1].split()))
        assert pre[0]==30 and pre[1::2]==list(range(30))
        order=pre[2::2]
        w,changed=[p for data,p in tests]
        js,bad=L.decode_forward(c,w[3],reset,order,c.tape)
        assert bad is None
        row=(order[js[-2]]+c.tape[len(js)-1])%30
        rank=L.trace(c,changed[3])[-1]
        possible=rank in {c.Q[row][col] for col in c.C}
        physical=sum(L.encode_wire(c,w[3][:c.frame],reset,order,c.tape,js[:-1]+[x])==changed[3]
                     for x in range(30))
        assert physical==int(possible)
        for route in ROUTES:
            r=next(r for r in read('last_'+route) if r['tag']=='last'+str(cid))
            assert r['packet_sha']==digest(tests[1][0].encode())
            assert not possible or r['status']!='NO'
        count=0
        for omit,end in masks():
            ws=subset(w,omit,end)
            ys=[L.trace(c,v) for v in ws]
            replay(c,ws,reset,order)
            data=fmt(f'control{cid}_{omit}',c,ys,list(enumerate(order)))
            for route in ROUTES:
                r,wit=invoke(route,[(data,1,reset)])[0]
                assert r['status']=='YES' and wit==[reset]+order
                count+=1
        checks.append(dict(id=cid,original_order=possible,projections=count))
    save('projection_controls',checks)


def problems(w):
    result=[]
    for cid in IDS:
        c=cell(cid)
        full,_=traces(c,w)
        for omit,end in masks():
            ws=subset(w,omit,end)
            ys=subset(full,omit,end-c.frame if end else 0)
            assert all(y==L.trace(c,z) for z,y in zip(ws,ys))
            ok,events=eyes.split_check_table(c,ys)
            assert ok
            branches=math.prod(len(e['rows']) for e in events if e['nvals']>1)
            tag=f"{cid}_"+(base.PANELS[omit] if omit>=0 else f'c{end}')
            data=fmt(tag,c,ys)
            result.append((branches,cid,omit,c,data,ws))
    return ([v for v in result if v[2]==-1],sorted(v for v in result if v[2]>=0))


def decide(route,tasks):
    available=1790-sum(r['sec'] for r in read('eyes_'+route))
    for label,group in zip(('prefix','omit'),tasks):
        cap=min(240,available) if label=='prefix' else available
        records=[]
        cost=0.
        for i,(product,cid,omit,c,data,ws) in enumerate(group):
            allowance=min(cap-cost,3*(cap-cost)/(len(group)-i))
            if allowance<.01:
                r=dict(tag=data.partition(' ')[0],status='SKIP',sec=0)
            else:
                r,wit=invoke(route,[(data,allowance,-1)])[0]
                if wit:
                    replay(c,ws,wit[0],wit[1:])
                    r['regenerated']=True
            r.update(id=cid,omit=omit,forks=product,sha=digest(data.partition(' ')[2].encode()))
            cost+=r['sec']
            records.append(r)
            save(label+'_'+route,records)
            print(stamp(),route,i,r['tag'],r['status'],r['sec'],round(cost,3),flush=True)
        assert cost<=cap
        available-=cost


def main():
    prepare(real=True)
    check()
    tasks=problems(L.eye_wires())
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs=[pool.submit(decide,r,tasks) for r in ROUTES]
        for j in jobs:
            j.result()
    for label in ('prefix','omit'):
        for a,b in zip(*(read(label+'_'+r) for r in ROUTES)):
            assert a['sha']==b['sha'] and {a['status'],b['status']}!={'YES','NO'}


if __name__=='__main__':
    main()
