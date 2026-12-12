import json
import time
import order
from order import OUT, data, inputs, tags, projection, run

if __name__=='__main__':
    order.EXE='dag'
    start=time.monotonic()
    d=[b[1:] for b in data()]
    out={}
    s=tags(inputs()['short'])
    for h in (15,19):
        t=projection(s,h)
        out[h]=[]
        for rev in range(2):
            q=t.copy()
            if rev:
                # Rearrange equal-frequency branches only.
                for count in set(map(t.count,range(h))):
                    slots=[i for i in range(h) if t.count(i)==count]
                    for i,x in enumerate(t):
                        if x in slots:
                            q[i]=slots[::-1][slots.index(x)]
            a,=run([(rev,q,d)])
            print(h,rev,a,flush=True)
            out[h].append(a)
            out['seconds']=time.monotonic()-start
            (OUT/'deep.json').write_text(json.dumps(out,indent=2)+'\n')
        if any(z[0]!=1 for z in out[h]):
            break
