"""Reproduce the joint search with two compiled closure implementations."""
import joint
from overlap import consistent
from broad import *
from functools import partial

def fast(ctx,opts):
    return consistent(*ctx,opts)

def main():
    wire=b''.join(map(bytes,I.E))
    t=time.perf_counter()
    meta={'settings':[]}
    # Reuse the full pair/triangle traversal, changing only the evaluator.
    groups=partial(joint.groups,make_context=lambda rows,first:(b''.join(rows),first),evaluate=fast)
    meta['controls']=joint.controls(groups)
    cand=json.loads((OUT/'candidates.json').read_text())
    for i,(mode,delay,opts) in enumerate(cand['data']):
        rows=bodies(decode(wire,mode,delay))
        narrow=[v for v in opts if min(v[1],v[3])>=50 and (not v[4] or 11<=v[4]<=34)]
        a=groups(rows,mode[1],opts)
        b=groups(rows,mode[1],narrow)
        meta['settings'].append([mode,delay,a,b])
        if i%16==0:print(i,time.perf_counter()-t,flush=True)
    meta['seconds']=time.perf_counter()-t
    save('compiled.json',meta)
    print(meta['seconds'],flush=True)
if __name__=='__main__':main()
