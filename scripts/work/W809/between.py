"""Refine only cells already proved to require more than 63 groups."""
from domain import C,L,packets,tape,trace,save,OUT
from extend import Reader,checks
import time,sys,json

def previous(r):
    d={}
    for A,name,rows in json.loads((OUT/f'digits{r}.json').read_text())['packets']:
        for i,f,s,l,z in rows:
            if z['status']=='NO':d[name,i,f,s,l]=A
    return d

def main(route):
    p=Reader(route,'between')
    start=time.monotonic()
    stats=checks(p)
    prior=[previous(r) for r in range(2)]
    out=[]
    for name,ws,D in packets():
        tag='eye' if name=='eye' else 'control'
        for i,f,s in C.SETTINGS:
            ev=trace(ws,D[L.NAMED[i][0]],f)
            if ev is None:continue
            for l in range(5,9):
                k=name,i,f,s,l
                if min(q.get(k,0) for q in prior)!=63 or prior[route][k]>63:continue
                cap=min(4.7 if tag=='eye' else .04,(26.9 if tag=='eye' else 17.9)-p.cpu[tag])
                if cap<.02:continue
                z=p.trial(ev,tape(i),s,l,(64,69),cap=cap,tag=tag)
                z['terminal_calls']=z.pop('digest')
                if tag=='eye':print(k,z['status'],z['terminal_calls'],p.cpu,flush=True)
                else:z.pop('levels')
                out.append([*k,z])
    p.close()
    print(p.cpu,flush=True)
    save('between'+str(route),dict(rows=out,practice=stats,cpu=p.cpu,elapsed=time.monotonic()-start))

if __name__=='__main__':main(int(sys.argv[1]))
