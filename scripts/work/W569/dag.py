import json
import time
import order
from order import OUT, data, tests, inputs, tags, projection, run

if __name__=='__main__':
    order.EXE='dag'
    start=time.monotonic()
    tests()
    d=[b[1:] for b in data()]
    out={}
    for name in ['full','short']:
        s=tags(inputs()[name])
        out[name]=[]
        for h in range(1,11):
            t=projection(s,h)
            a,=run([(0,t,d)])
            print(name,h,a,flush=True)
            out[name].append([h,a])
            out['seconds']=time.monotonic()-start
            (OUT/'dag.json').write_text(json.dumps(out,indent=2)+'\n')
            if a[0]!=1:
                break
