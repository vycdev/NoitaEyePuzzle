"""Complete the last 69-group proof without drawing on partial trees."""
from domain import packets,trace,tape,save,OUT
from between import previous
from extend import Reader
import json,time,sys

def main(r):
    start=time.monotonic()
    name,ws,D=next(packets())
    cells=[previous(k) for k in range(2)]
    assert min(a[name,1,1,'R',8] for a in cells)>=63
    used=json.loads((OUT/f'between{r}.json').read_text())['cpu']['eye']
    limit=min(8,28.95-used)
    if limit<=0:return
    p=Reader(r,'between')
    z=p.trial(trace(ws,D['D'],1),tape(1),'R',8,(64,69),cap=limit,tag='eye')
    z['terminal_calls']=z.pop('digest')
    p.close()
    print(r,z,p.cpu)
    save('between_last'+str(r),dict(rows=[[name,1,1,'R',8,z]],cpu=p.cpu,elapsed=time.monotonic()-start))

if __name__=='__main__':main(int(sys.argv[1]))
