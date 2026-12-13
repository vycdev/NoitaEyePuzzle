"""Recompute all three scalar minima and ties from alternate encodings."""
from common import *
from time import perf_counter
t=perf_counter()
LIB=c.CDLL(str(BULK/'distance_replay.dylib'))
LIB.replay_cost.restype=c.c_uint64
data=json.loads((OUT/'distance.json').read_text())['results']
packet,_=eyes()
verified=solves=0
for lang in LANGS:
    runs=book(lang)
    abc=alphabet(runs)
    for rule in RULES:
        codes={w:independent(w,rule,abc) for w in set(w for r in runs for w in r)}
        xs=[b''.join(codes[w] for w in run) for run in runs]
        for y,record in zip(packet,data[lang+'-'+rule]):
            targets=(c.c_int*3)(*(v[0] for v in record['best']))
            result=(c.c_int*9)()
            for r,x in enumerate(xs,1):
                solves+=LIB.replay_cost(x,len(x),y,len(y),r,targets,result)
                verified+=len(x)-len(y)+1
            assert list(result)==sum((row[1:] for row in record['best']),[])
        print(lang,rule,verified,solves,perf_counter()-t,flush=True)
dump('distance_replay.json',dict(verified=verified,dense=solves,seconds=perf_counter()-t))
