"""A rival null that does not destroy the exposed parity and zero pattern."""
from draws import *
import time,certificate

def main():
    start=time.process_time()
    books,counts,replay=sources()
    originals=read(OUT/'development.json')['cases']
    records=[]
    for i,c in enumerate(generate(books,'development',False)):
        rng=rng_for('W614','class',i)
        for attempt in range(1,257):
            text=[b[:] for b in c['plain']]
            for b in text:
                for parity in [0,1]:
                    where=[t for t in range(25,len(b)) if b[t] and b[t]%2==parity]
                    vals=[b[t] for t in where]
                    rng.shuffle(vals)
                    for t,v in zip(where,vals):b[t]=v
            wire=emit(text,c['key'])
            pw=hamming(text,c['plain'])
            cw=hamming(wire,c['wire'])
            if samples.full(wire) and min(pw,cw)>=199:break
        else:raise RuntimeError('No qualifying control')
        packet_shape(wire)
        assert audit.forward(text,c['key'])==wire
        assert audit.invert(wire,c['key'])==text
        def signature(w):
            return [[(v%2,v%41==0) for v in b] for b in running.ranks(w)]
        assert signature(wire)==signature(c['wire'])
        for b,p,v,w in zip(text,c['plain'],wire,c['wire']):
            assert sorted(b)==sorted(p) and v[:25]==w[:25]
        out=running.solve(wire,running.tables_for(counts))
        audit.verify(wire,out,replay)
        wires=[c['wire']]+[t['wire'] for t in c['twins']]+[wire]
        results=originals[i]['results']+[out]
        certs=certificate.certify(wires,results,[c,None,None,None],books)
        assert all(q['exact_agreement'] for q in certs)
        records.append(dict(output=out,plain_distance=pw,wire_distance=cw,
                            attempts=attempt,certs=certs,scores=[o['best'] for o in results]))
        print(i,attempt,pw,cw,out['winners'],records[-1]['scores'],flush=True)
    write(OUT/'class.json',dict(records=records,cpu=time.process_time()-start))
if __name__=='__main__':main()
