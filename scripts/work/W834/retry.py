"""Revisit only the capped length-27 three-table tests."""
from slots import process, tiny, synthetic, PERIODS, L, edges, solve
from model834 import Packet, cell, compare, prepare, save, OUT, P
from time import process_time, monotonic
from collections import Counter
import json
import sys


def run_trial(p,d,seconds,limit):
    k=27
    a,b=edges(d,k,k)
    z,witness=solve(p,d.c.A,(k,k,k),a,b,seconds,limit)
    if witness:
        u,v,w=witness
        h={(g,h):(u[d.B.index(g)%k]+v[d.B.index(h)%k])%d.c.A for _,_,(g,h),_ in d.raw}
        d.physical(min(d.reset),w,h,k)
    return z


def practice(p):
    prepare()
    toy=tiny(p)
    earlier=json.loads((OUT/'slots_controls.json').read_text())
    rows=[]
    for cid,mode,k,z in earlier['plants']:
        if k!=27:
            continue
        d=synthetic(cid,k,k,single=mode=='one')
        result=run_trial(p,d,4,2000000-z['splits'])
        assert result['status'] in ('yes','cap')
        rows.append([cid,mode,result])
    print(toy,rows,flush=True)
    return dict(toy=toy,plants=rows)


def evaluate(p,mode):
    start=process_time()
    w,_=prepare(True)
    packets={t:(s,perm) for t,s,perm in compare(w)}
    earlier=json.loads((OUT/f'slots_{mode}.json').read_text())
    eyes=mode=='eyes'
    todo=[]
    for row in earlier['rows']:
        tag,cid,n,z=row[:4]
        if n!=27 or (z['status'] if eyes else z)!='cap':
            continue
        # The number of visited nodes bounds the number of splits.
        left=2000000-(z['splits'] if eyes else row[4])
        todo.append((not (eyes and z['replay']),tag,cid,left))
    rows=[]
    total=0
    for j,(_,tag,cid,left) in enumerate(sorted(todo)):
        v,perm=packets[tag]
        d=Packet(cell(cid,perm),v,perm)
        remaining=(182 if eyes else 90)-total-(process_time()-start)
        if remaining<1 or left<=0:
            z=dict(status='skipped')
        else:
            seconds=min(remaining-0.8,max(1,remaining/(len(todo)-j)))
            z=run_trial(p,d,seconds,left)
        rows.append([tag,cid,z])
        total+=z.get('cpu',0)
        if eyes:
            print(rows[-1],round(total,3),flush=True)
    print(Counter(r[2]['status'] for r in rows),flush=True)
    return dict(rows=rows,cpu=total+process_time()-start)


if __name__=='__main__':
    mode=sys.argv[1]
    wall=monotonic()
    with process('strong') as p:
        data=practice(p) if mode=='controls' else evaluate(p,mode)
    save('retry_'+mode,dict(wall=monotonic()-wall,**data))
