"""Enumerate NC options for the joint test by a second, reversed-start route."""
from limit import *

if __name__=='__main__':
    t=time.perf_counter()
    wire=b''.join(map(bytes,I.E))
    found=[]
    total=0
    for group in json.loads((OUT/'relax.json').read_text())['groups']:
        mode=group['mode']
        stop,start,width,kind=mode
        n=0
        for delay in ([4095] if stop==83 else range(4096)):
            if delay%32==0 and time.perf_counter()-t>1200:raise TimeoutError()
            rows=bodies(decode(wire,mode,delay))
            mask,_,pairs=apply(rows,start,44,0,1)
            if not mask:continue
            opts=[v for v in checked(rows,44,0,start) if v[-1]]
            assert {(p,q) for p,_,q,_,_,_ in opts}=={(p,q) for p,_,q,_,_ in pairs}
            audit(rows,44,opts)
            found.append([mode,delay,[list(v[:5]) for v in opts]])
            n+=len(opts)
        assert n==group['placements'][2]
        total+=n
        print(mode,n,total,len(found),time.perf_counter()-t,flush=True)
    save('candidates.json',dict(total=total,data=found,seconds=time.perf_counter()-t))
