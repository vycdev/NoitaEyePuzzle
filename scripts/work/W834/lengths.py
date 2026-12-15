"""Remaining one-word budget, with cumulative split accounting."""
import sys
import json
from time import process_time, monotonic
from collections import Counter
from same import process, trial
from slots import synthetic
from model834 import Packet, cell, P, prepare, save, OUT


def run(p):
    start=process_time()
    w,_=prepare(True)
    rows=json.loads((OUT/'same_eyes.json').read_text())['rows']
    todo=[]
    work=Counter()
    for tag,cid,n,e,z in rows:
        work[cid,n]+=z.get('splits',0)
        if z['status']=='cap':
            todo.append((n,not z['replay'],cid,e))
    d={cid:Packet(cell(cid),w) for cid in P.IDS}
    out=[]
    total=0
    for n,_,cid,e in sorted(todo):
        rem=233-total-(process_time()-start)
        if rem<1:
            break
        z=trial(p,d[cid],n,e,min(8,rem-0.8),2000000-work[cid,n])
        work[cid,n]+=z['splits']
        assert work[cid,n]<=2000000
        total+=z['cpu']
        out.append([cid,n,e,z])
        print(n,cid,e,z['status'],round(total,3),flush=True)
    return dict(cpu=total+process_time()-start,rows=out)


def test(p):
    prepare()
    earlier=json.loads((OUT/'same_controls.json').read_text())['plants']
    rows=[]
    for cid,n,old in earlier:
        if old['status']=='cap':
            d=synthetic(cid,n,n,tag='same',single=True)
            z=trial(p,d,n,(-1)**(cid//2),6,2000000-old['splits'])
            assert z['status'] in ('yes','cap')
            rows.append([cid,n,z])
    print(rows,flush=True)
    return dict(rows=rows)


if __name__=='__main__':
    mode=sys.argv[1]
    wall=monotonic()
    with process() as p:
        data=test(p) if mode=='controls' else run(p)
    save('lengths_'+mode,dict(wall=monotonic()-wall,**data))
