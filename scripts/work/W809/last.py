"""Final complete passes for the remaining noisy sampler gaps."""
from domain import C,L,packets,tape,trace,save,OUT
from extend import Reader
import time,sys,json

def main(route):
    name,ws,D=next(packets())
    p=Reader(route,'partner')
    start=time.monotonic()
    rows=[]
    for i,f,limit in ((1,3,32),(2,1,34),(2,3,50)):
        ev=trace(ws,D[L.NAMED[i][0]],f)
        z=p.trial(ev,tape(i),'',8,cap=limit,tag='eye',eps=3)
        z['terminal_calls']=z.pop('digest')
        print(i,f,z['status'],z['terminal_calls'],p.cpu,flush=True)
        rows.append([3,i,f,8,z])
        save(f'last{route}',dict(packets=[[name,rows]],elapsed=time.monotonic()-start,cpu=p.cpu))
    p.close()

if __name__=='__main__':main(int(sys.argv[1]))
