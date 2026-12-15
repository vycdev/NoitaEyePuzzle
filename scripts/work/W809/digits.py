"""Larger ceilings on the exact same all-size search."""
from domain import C,L,packets,tape,trace,save
from alphabet import Full
from collections import Counter
import time,sys

def main(route):
    p=Full(route,'alphabet')
    start=time.monotonic()
    records=[]
    for A in (63,69):
        for name,ws,D in packets():
            tag='eye' if name=='eye' else 'control'
            rows=[];hist=Counter()
            events={(i,f):trace(ws,D[L.NAMED[i][0]],f) for i in range(3) for f in (1,3)}
            for l in range(5,9):
                for i,f,s in C.SETTINGS:
                    ev=events[i,f]
                    cap=min(1.45 if tag=='eye' else .026,(26.9 if tag=='eye' else 22.9)-p.cpu[tag])
                    if cap<.01 or ev is None:continue
                    z=p.trial(ev,tape(i),s,l,(1,A),cap=cap,tag=tag)
                    hist[z['status']]+=1
                    if tag!='eye':z={'status':z['status'],'nodes':z['nodes']}
                    rows.append([i,f,s,l,z])
            if name in ('eye','d7'):print(A,name,hist,p.cpu,flush=True)
            records.append([A,name,rows])
        save(f'digits{route}',dict(packets=records,elapsed=time.monotonic()-start,cpu=p.cpu))
    p.close()

if __name__=='__main__':main(int(sys.argv[1]))
