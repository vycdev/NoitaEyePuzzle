"""Recheck sparse comparison caps and unknown sharing decisions within prior budgets."""
from model834 import Packet, cell, compare, prepare, save, OUT
from slots import process
from sparse import menu
from books import test
from four import observations
from sharing import test as shared
import json
from time import process_time,monotonic
import sys


def sparse():
    start=process_time()
    w,_=prepare(True)
    previous=json.loads((OUT/'sparse_compare.json').read_text())
    packets={t:(v,perm) for t,v,perm in compare(w)}
    rows=[]
    with process('book') as p:
        for tag,cid,l,z in previous['rows']:
            if z['status']!='cap':
                continue
            v,perm=packets[tag]
            d=Packet(cell(cid,perm),v,perm)
            choices,_=menu(d.c.A,l,True)
            data=b''.join(sorted(choices))
            a=test(p,d,l,data,25,2000000-z['splits'])
            assert a['splits']+z['splits']<=2000000
            rows.append([tag,cid,l,a])
            print(rows[-1],flush=True)
    return dict(rows=rows,cpu=process_time()-start+sum(r[-1]['cpu'] for r in rows))


def sharing(arm):
    start=process_time()
    prev=json.loads((OUT/('sharing_'+arm+'.json')).read_text())
    w,_=prepare(True)
    packets={t:(v,perm) for t,v,perm in compare(w)}
    todo=[]
    work={}
    for tag,cid,l,z in prev['rows']:
        work[tag,cid,l]=z.get('splits',0)
        for i,k in enumerate(['word','tables']):
            if z['status'][i] in ('cap','skipped'):
                todo.append((i,tag,cid,l,k))
    output=[]
    cost=0
    limit=436-prev['cpu'] if arm=='eyes' else 40
    with process('weighted') as p:
        for j,(_,tag,cid,l,mode) in enumerate(sorted(todo)):
            v,perm=packets[tag]
            d=Packet(cell(cid,perm),v,perm)
            first,second=observations(d,l)
            rem=limit-cost-(process_time()-start)
            if rem<=1:
                break
            cap=min(rem-.8,max(1,rem/(len(todo)-j)))
            key=tag,cid,l
            z=shared(p,d,l,range(9),mode,first,second,cap,2000000-work[key])
            cost+=z.get('cpu',0)
            work[key]+=z.get('splits',0)
            assert work[key]<=2000000
            output.append([tag,cid,l,mode,z])
            print(tag,cid,l,mode,z['status'],round(cost,3),flush=True)
    return dict(rows=output,cpu=cost+process_time()-start)


if __name__=='__main__':
    mode=sys.argv[1]
    wall=monotonic()
    out=sparse() if mode=='sparse' else sharing(mode)
    save('finish_'+mode,dict(wall=monotonic()-wall,**out))
