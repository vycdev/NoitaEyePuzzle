"""Noisy decisions requiring the full endpoint intersection after integer cuts."""
from domain import C,W,L,rng,old,packets,tape,trace,save,GEN,OUT
from extend import Reader
from bands import checks
from whole import tiny
from collections import Counter
import itertools,time,sys,json

def main(route):
    p=Reader(route,'partner')
    start=time.monotonic()
    stats=checks(p)
    stats['profiles']=tiny()
    print(route,stats,p.cpu,flush=True)
    todo=dict(json.loads((OUT/f'bands{route}.json').read_text())['packets'])
    records=[]
    for name,ws,D in packets():
        tag='eye' if name=='eye' else 'control'
        rows=[];hist=Counter()
        for e,i,f,l,r in todo[name]:
            if r['status']=='NO':continue
            ev=trace(ws,D[L.NAMED[i][0]],f)
            if ev is None or p.cpu[tag]>100:continue
            z=p.trial(ev,tape(i),'',l,cap=(12 if tag=='eye' else .43),tag=tag,eps=e)
            hist[z['status']]+=1
            z['terminal_calls']=z.pop('digest')
            if tag!='eye':z.pop('levels')
            rows.append([e,i,f,l,z])
        print(name,hist,p.cpu,flush=True)
        records.append([name,rows])
        save(f'noisy{route}',dict(packets=records,practice=stats,elapsed=time.monotonic()-start,cpu=p.cpu))
    p.close()

if __name__=='__main__':main(int(sys.argv[1]))
