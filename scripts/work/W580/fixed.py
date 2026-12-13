import time
from test import (inputs,rng,MODES,shuffle,frame,scan,encode,evaluate,
                  scores,compare,maxima,save,surrogates)

start=time.perf_counter()
bodies,raw,_=inputs()
cases=[]
for i in range(24):
    r=rng('fixed',i)
    mode=MODES[i%8]
    packet=[]
    attempts=[]
    for b,v in zip(bodies,raw):
        for trial in range(1,50001):
            a=shuffle(b,r)
            x=frame(a,mode)
            if v in scan(x,mode[2]):
                s=scan(x,mode[2],True)[v]
                assert encode(s,mode[2])==(x,v)
                packet.append(a)
                attempts.append(trial)
                break
        else: raise RuntimeError(('UNKNOWN',i,len(packet)))
    rows=scores(evaluate(packet,raw),raw)
    assert rows[i%8]==[9,9]
    null=surrogates(packet,raw,f'fixed-{i}')
    cases.append(dict(attempts=attempts,rows=rows,null=null,**compare(maxima(rows),null)))
calls=list(map(sum,zip(*(c['calls'] for c in cases))))
print(calls,max(max(c['attempts']) for c in cases),time.perf_counter()-start)
save('fixed.json',dict(calls=calls,cases=cases,seconds=time.perf_counter()-start))
