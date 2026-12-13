from draws import *
from collections import Counter
import time

def draw(c,i,unit):
    rng=rng_for('W608','letters',i,unit)
    parent=c['wire']
    orig=running.ranks(parent)
    for count in range(1,257):
        wire=[]
        for row in orig:
            lo=((24+unit-1)//unit)*unit
            hi=len(row)//unit*unit
            pieces=[row[j:j+unit] for j in range(lo,hi,unit)]
            rng.shuffle(pieces)
            b=[66]
            for t,x in enumerate(row[:lo]+sum(pieces,[])+row[hi:],1):
                b.append(audit.CHART[b[-1]][(x+17*t)%82])
            wire.append(b)
        if samples.full(wire) and hamming(parent,wire)>=199:
            packet_shape(wire)
            for x,y,a,b in zip(parent,wire,orig,running.ranks(wire)):
                assert x[:25]==y[:25] and Counter(a)==Counter(b)
                assert Counter(tuple(a[j:j+unit]) for j in range(0,len(a),unit))==Counter(
                    tuple(b[j:j+unit]) for j in range(0,len(b),unit))
            o=running.solve(wire,tables)
            audit.verify(wire,o,replay)
            return dict(unit=unit,case=i,wire=wire,draw=count,output=o,distance=hamming(parent,wire))
    return dict(unit=unit,case=i,exhausted=True)

if __name__=='__main__':
    start=time.process_time()
    books,counts,replay=sources()
    tables=running.tables_for(counts)
    records=[draw(c,i,u) for i,c in enumerate(generate(books,'development',False)) for u in (1,c['key'][0])]
    write(OUT/'letters.json',dict(records=records,cpu=time.process_time()-start))
