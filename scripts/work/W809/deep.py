"""Refine unfinished periods by group threshold. Do not combine incomplete trees."""
from extend import Reader,checks,allcells
from domain import C,GEN,OUT,save,tape
from collections import Counter
import json,time,sys

def prior(route,name):
    f=OUT/f'extend{route}_{name}.json'
    return {(l,i,f,s):37 if z['status']=='NO' else 0 for l,i,f,s,z in json.loads(f.read_text())['rows']}

def main(route):
    p=Reader(route,'deep')
    start=time.monotonic()
    stats=checks(p)
    print(route,stats,p.cpu,flush=True)
    for name,events in allcells():
        tag='eye' if name=='eye' else 'control'
        best=prior(route,name)
        rows=[]
        phases=((30,1.8),(27,1.6),(30,9),(37,6)) if name=='eye' else ((30,0.058),(27,0.054))
        for A,cap in phases:
            for k,value in best.items():
                l,i,f,s=k
                if value>=A:continue
                if p.cpu[tag]+cap>(565 if tag=='eye' else 209):break
                ev=events[i,f,s]
                if ev is None:continue
                z=p.trial(ev,tape(i),s,l,(27,A),cap=cap,tag=tag)
                if z['status']=='NO':best[k]=A
                if name=='eye':
                    rows.append([A,cap,*k,z])
                else:
                    rows.append([A,*k,z['status'],z['nodes'],z['digest']])
                if name=='eye' and z['cpu']>=1:
                    print(A,cap,*k,z['status'],z['cpu'],p.cpu,flush=True)
            print(name,A,cap,Counter(best.values()),p.cpu,flush=True)
            save(f'deep{route}_{name}',dict(packet=name,rows=rows,practice=stats,elapsed=time.monotonic()-start,cumulative=p.cpu))
    p.close()

if __name__=='__main__':main(int(sys.argv[1]))
