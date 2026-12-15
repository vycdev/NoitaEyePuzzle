"""Independent Python replay of all restricted joint outcomes and unrestricted witnesses."""
from joint import *

if __name__=='__main__':
    t=time.perf_counter()
    wire=b''.join(map(bytes,I.E))
    cand=json.loads((OUT/'candidates.json').read_text())
    complete=json.loads((OUT/'compiled.json').read_text())['settings']
    packets=pairs=triples=examples=0
    for (mode,delay,opts),(m,d,a,b) in zip(cand['data'],complete):
        assert mode==m and d==delay
        rows=bodies(decode(wire,mode,delay))
        for key in ('pair_example','triple_example'):
            if a[key]:
                assert valid(prepare(rows,mode[1]),a[key])
                examples+=1
        narrow=[v for v in opts if min(v[1],v[3])>=50 and (not v[4] or 11<=v[4]<=34)]
        if narrow:
            assert groups(rows,mode[1],narrow)==b
            packets+=1
            pairs+=b['tried']
            triples+=b['triangles']
            print(packets,pairs,triples,time.perf_counter()-t,flush=True)
    save('review.json',dict(packets=packets,pairs=pairs,triples=triples,
                           unrestricted_examples=examples,seconds=time.perf_counter()-t))
