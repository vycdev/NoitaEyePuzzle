from draws import *
import time
start=time.process_time()
books,counts,replay=sources()
dev=read(OUT/'development.json')['cases']
rows=[]
for i,c in enumerate(generate(books,'development',False)):
    rng=rng_for('W646','residue',i)
    for proposal in range(1,257):
        text=[b[:] for b in c['plain']]
        for body in text:
            for j in range(13):
                where=[t for t in range(25,len(body)) if body[t]%13==j]
                letters=[body[t] for t in where]
                rng.shuffle(letters)
                for t,v in zip(where,letters):body[t]=v
        wire=emit(text,c['key'])
        d=hamming(text,c['plain'])
        w=hamming(wire,c['wire'])
        if min(d,w)>=199 and samples.full(wire):break
    else:raise RuntimeError('No qualifying control')
    packet_shape(wire)
    assert audit.forward(text,c['key'])==wire and audit.invert(wire,c['key'])==text
    for b,p,v,u in zip(text,c['plain'],wire,c['wire']):
        assert sorted(b)==sorted(p) and v[:25]==u[:25]
        assert all((x-y)%13==0 for x,y in zip(b,p))
    out=running.solve(wire,running.tables_for(counts))
    audit.verify(wire,out,replay)
    scores=[r['best'] for r in dev[i]['results']]+[out['best']]
    rows.append(dict(scores=scores,proposal=proposal,plain=d,wire=w,result=out))
    print(i,scores,d,w,out['winners'])
    if out['offer']:
        for b in out['offer']['text']:print(''.join(running.ABC[x] for x in b))
write(OUT/'residue.json',dict(cpu=time.process_time()-start,rows=rows))
