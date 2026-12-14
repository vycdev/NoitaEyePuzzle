from draws import *
import time

start=time.process_time()
books,counts,replay=sources()
results=[]
for i,c in enumerate(generate(books,'development',False)):
    rng=rng_for('W655','plain-null',i)
    plain=c['plain']
    generators=[samples.EulerSampler(b[24:]) for b in plain]
    for attempt in range(1,257):
        twin=[b[:24]+g.draw(rng) for b,g in zip(plain,generators)]
        w=emit(twin,c['key'])
        dx,dw=hamming(plain,twin),hamming(w,c['wire'])
        if dx>=199 and dw>=199 and samples.full(w):
            break
    else:
        results.append(None)
        continue
    for x,y in zip(plain,twin):
        assert x[:25]==y[:25] and x[-1]==y[-1]
        assert sorted(zip(x,x[1:]))==sorted(zip(y,y[1:]))
    assert audit.forward(twin,c['key'])==w and audit.invert(w,c['key'])==twin
    o=running.solve(w,running.tables_for(counts))
    audit.verify(w,o,replay)
    chosen=o['offer']
    errors=hamming(twin,chosen['text']) if chosen else None
    results.append(dict(out=o,source_key=c['key'],attempt=attempt,dx=dx,dw=dw,errors=errors))
    print(i,c['key'],attempt,dx,dw,o['winners'],errors)
    if chosen:
        for b in chosen['text']:
            print(''.join(running.ABC[x] for x in b))
write(OUT/'plain_null.json',dict(records=results,cpu=time.process_time()-start))
