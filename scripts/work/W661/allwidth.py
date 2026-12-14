from time import perf_counter
import json
from linear import run, OUT, load

if __name__=='__main__':
    start = perf_counter()
    _,rows = load()
    out = {}
    for w in [7,8,9]:
        a = run([t[1:] for t in rows],7,w,1,None,True)
        out[str(w)] = a
        print(w,len(a['tested']),len(a['hits']),perf_counter()-start,flush=True)
    out['seconds'] = perf_counter()-start
    (OUT/'allwidth.json').write_text(json.dumps(out,indent=2)+'\n')
