"""Produce and directly replay all practice arms before evaluating the target."""
from concurrent.futures import ProcessPoolExecutor
import json
import time
from base import CELLS,ROLES,practice,model,check_case,alignment,TMP,save
from detector import detect,summary


def run(arg):
    lang,act,role=arg
    path=TMP/f'{lang}{act}_{role}.jsonl'
    start=time.monotonic()
    n=1999 if role=='ref' else 300
    counts=[0,0,0]
    with path.open('w') as f:
        for i in range(n):
            check=i<20
            tx,org,key,count=practice(lang,act,role,i)
            counts=[a+b for a,b in zip(counts,count)]
            ct=model.encode(tx,key)
            if check:
                check_case(lang,act,role,i,tx,org,key,ct)
            hits,g,j=detect(ct,check)
            s=summary(j,alignment(org))
            s.update(intervals=len(hits),groups=sum(len(gs) for v in g.values() for gs in v.values()),
                     offsets=len([d for v in g.values() for d in v]),origins=list(org.items()))
            print(json.dumps(s,separators=(',',':')),file=f)
    elapsed=round(time.monotonic()-start,3)
    print(path.name,n,elapsed,flush=True)
    return path.name,dict(n=n,seconds=elapsed,checked=20,panel_retries=counts[0],
                          packet_retries=counts[1],placement_retries=counts[2],**model.receipt(path))


if __name__=='__main__':
    start=time.monotonic()
    with ProcessPoolExecutor(max_workers=2) as pool:
        result=dict(pool.map(run,[(l,a,r) for l,a in CELLS for r in ROLES]))
    save('practice',dict(seconds=round(time.monotonic()-start,3),files=result))
