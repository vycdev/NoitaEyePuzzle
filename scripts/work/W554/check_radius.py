"""Generate independent rounded tables and tagged paths and check the boundary."""
import math
import resource
import subprocess
import time
from itertools import product
from draws import *

SCALE = 10**6
BAD = round(math.log(1e-9)*SCALE)


def quantize(q,table):
    size,freq,ctx = table
    if max(q)>=size:
        return BAD
    q = bytes(q)
    return round(SCALE*math.log((1+freq[q])/(size+ctx[q[:3]])))


def main():
    start = time.process_time()
    books,_,tables = sources()
    cases = generate(books,'development',False)
    refs = read(OUT/'radius.json')['cases']
    data = [str(BAD)]
    for lang in ['EN','FI']:
        data.append(' '.join(str(quantize(q,tables[lang])) for q in product(range(29),repeat=4)))
    for a,chart in enumerate(audit.CHART):
        data.append(' '.join(str(-1 if a==z else chart.index(z)) for z in range(83)))
    for c,r in zip(cases,refs):
        data.append(' '.join(map(str,r['reference'])))
        for b in c['wire']:
            data.append(' '.join(map(str,[len(b)]+b)))
            for s in range(1,33):
                ring = audit.linked(len(b)-1,s)
                next(ring)
                data.append(' '.join(str(ring.send(x)) for x in b[:-1]))
    raw = subprocess.check_output([BULK/'check_radius'],input='\n'.join(data),text=True)
    records = []
    assert len(raw.splitlines())==4
    for line,c,r in zip(raw.splitlines(),cases,refs):
        n,*values = map(int,line.split())
        assert n==r['n'] and len(values)==6 and values[5]<-2000
        err = max(abs(v/SCALE-b['gap']) for v,b in zip(values,r['bounds']))
        assert err<.002
        w = [b[:] for b in c['wire']]
        for i,t,z in r['bounds'][6]['edits']:
            w[i][t] = z
        packet_shape(w)
        scores = {}
        for s in running.ORDERS:
            rows = audit.invert(w,(s,0))
            for lang,table in tables.items():
                suffix = sum(quantize(b[j:j+4],table) for b in rows for j in range(1,len(b)-3))
                for h in range(29):
                    scores[s,h,lang] = suffix+sum(quantize([h]+b[1:4],table) for b in rows)
        winner = max(scores,key=scores.get)
        advantage = scores[winner]-max(v for k,v in scores.items() if k[0]==c['key'][0])
        assert advantage>2000 and list(winner[:2]) in r['bounds'][6]['winners']
        records.append(dict(n=n,micro=values,error=err,flip=winner,advantage=advantage))
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    write(OUT/'check_radius.json',dict(cpu=time.process_time()-start,
        child_cpu=usage.ru_utime+usage.ru_stime,records=records))


if __name__=='__main__':
    main()
