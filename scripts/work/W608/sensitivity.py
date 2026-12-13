"""Re-encoded first-letter change versus first unclocked substitution."""
from draws import *
import sys,time

def process(c,row,i,arm):
    key=row['key']
    p=tuple(key[:2])
    n=26 if c['language']=='EN' else 29
    goal=[b[:] for b in c['plain']]
    base=emit(goal,key)
    if arm==1:
        goal[0][1]=(goal[0][1]+1)%n
        wire=emit(goal,key)
        assert wire==audit.forward(goal,key)
    else:
        z=running.ranks(base)
        z[0][0]=(z[0][0]+1)%n
        wire=[b[:] for b in base]
        b=[66]
        for t,x in enumerate(z[0],1):
            b.append(audit.CHART[b[-1]][(x+17*t)%82])
        wire[0]=b
        assert running.ranks(wire)==z
    distances=[hamming(goal,audit.invert(wire,(*q,key[2]))) for q in running.PAIRS]
    assert distances==row['errors'][arm]
    rec=dict(key=key,distance=hamming(base,wire),supported=samples.full(wire),
             oracle=distances[i%64])
    if rec['supported']:
        out=running.solve(wire,tables)
        audit.verify(wire,out,replay)
        o=out['offer']
        rec.update(winners=out['winners'],offer=o and o['key'],errors=o and hamming(o['text'],goal))
        if o:
            w,a,h=o['key']
            assert rec['errors']==distances[running.PAIRS.index((w,a))]+9*(h!=key[2])
    return rec

if __name__=='__main__':
    start=time.process_time()
    arm=int(sys.argv[1])
    assert arm in (1,2)
    books,counts,replay=sources()
    tables=running.tables_for(counts)
    cases=generate(books,'development',False)
    rows=[]
    for i,r in enumerate(read(OUT/'census.json')['rows']):
        rows.append(process(cases[i//64],r,i,arm))
        if (i+1)%64==0:print(arm,i+1,flush=True)
    write(OUT/f'sensitivity{arm}.json',dict(arm=arm,rows=rows,cpu=time.process_time()-start))
