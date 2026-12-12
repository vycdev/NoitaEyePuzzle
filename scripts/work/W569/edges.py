import time
import json
from collections import Counter, defaultdict
from panelcheck import OUT, data, tests, inputs, run, count


def verify(ws,d,row):
    best,ties,_,start,mask=row
    t=ws[0]+''.join(('?' if mask>>i&1 else '')+w for i,w in enumerate(ws[1:]))
    v=[(j,x) for j,b in enumerate(d) for x in b][start:start+len(t)]
    assert len(v)==len(t) and ties>0
    z=defaultdict(Counter)
    for x,c in zip(v,t):
        if c!='?':
            z[x][c]+=1
    assert sum(sum(c.values())-max(c.values()) for c in z.values())==best
    return [start,start+len(t)]


if __name__=='__main__':
    tests('edges')
    out={}
    d=[b[1:] for b in data()]
    for name,ws in inputs().items():
        start=time.monotonic()
        row,=run([(sum(map(len,ws)),ws,d)],'edges')
        span=verify(ws,d,row)
        out[name]=dict(best=row[0],ties=row[1],nodes=row[2],span=span,mask=row[4],
                       menu=count(d,ws),seconds=time.monotonic()-start)
        print(name,out[name],flush=True)
        (OUT/'edges.json').write_text(json.dumps(out,indent=2)+'\n')
