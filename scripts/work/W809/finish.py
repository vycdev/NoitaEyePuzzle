"""Resolve the outstanding length-27 EN and FI cases and prioritize shortest gaps."""
from extend import Reader,checks,allcells
from domain import C,GEN,OUT,save,tape
from collections import Counter
import json,time,sys
from deep import prior

def read(route):
    best=prior(route,'eye')
    for A,cap,l,i,f,s,z in json.loads((OUT/f'deep{route}_eye.json').read_text())['rows']:
        if z['status']=='NO':best[l,i,f,s]=max(A,best[l,i,f,s])
    return best

def main(route):
    p=Reader(route,'deep')
    start=time.monotonic()
    name,events=next(allcells())
    best=read(route)
    rows=[]
    for A,limit in ((30,100),(27,5),(37,45)):
        startcpu=p.cpu['eye']
        for k,value in best.items():
            l,i,f,s=k
            if value>=A:continue
            if A==37:
                cap=min(limit,339.9-p.cpu['eye']+startcpu)
                # Constant work slices on both routes, never aggregate two partial searches.
                if cap<5:break
            else:
                cap=limit
            assert p.cpu['eye']+cap<550
            z=p.trial(events[i,f,s],tape(i),s,l,(27,A),cap=cap,tag='eye')
            if z['status']=='NO':best[k]=A
            rows.append([A,cap,*k,z])
            print(A,cap,*k,z['status'],z['cpu'],p.cpu,flush=True)
            save(f'finish{route}',dict(rows=rows,elapsed=time.monotonic()-start,cpu=p.cpu))
    p.close()

if __name__=='__main__':main(int(sys.argv[1]))
