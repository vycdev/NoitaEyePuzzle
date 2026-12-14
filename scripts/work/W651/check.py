"""Audit only the sealed tie, never call a selector. Run python3 -B."""
import time
from run import OUT,preflight,frame,read,write,pin,utc,gate,dumps,digest
from physical import reconstruct
import replay638 as audit


def verify():
    start = time.process_time()
    counts,tables,before = preflight()
    saved = read(OUT/'before.json')['checks']
    assert {**before,'utc':saved['utc']}==saved
    assert pin(OUT/'sealed.json')==read(OUT/'seal.json')['sealed']
    out = read(OUT/'sealed.json')
    assert out['offer'] is None and out['cpu']<=180 and out['searched']==1856
    assert out['winners']==[[2,3,h] for h in range(29)] and out['distinct']==29
    wire = reconstruct()
    ticket = read(OUT/'ticket.json')
    assert frame()==(wire,ticket['frame'])
    assert digest(dumps(dict(wire=wire,counts=counts)))==ticket['input_sha']
    seen = set()
    scores = []
    for key in out['winners']:
        text = audit.invert(wire,key)
        assert audit.forward(text,key)==wire==gate.running.emit(text,key)
        seen.add(tuple(map(bytes,text)))
        scores.append({lang:audit.score(text,tab) for lang,tab in tables.items()})
        assert max(scores[-1].values())==out['best']
    assert len(seen)==29 and all(v==scores[0] for v in scores)
    stats=[]
    for row,body in zip(wire,text):
        weights = [0]*82
        internal = 0
        for t,x in enumerate(body[1:],1):
            # Compare pairwise instead of sorting. Check direct tick vs running clock.
            def ahead(y):
                return (-weights[y],(y+2)%82)<(-weights[x],(x+2)%82)
            rank = sum(map(ahead,range(82)))
            sent = (rank+17*t)%82
            assert row[t]==sent+int(sent>=row[t-1])
            internal += row[t]==66
            weights[x]+=1+(x+3)%9
        stats.append(dict(length=len(row),internal66=internal,wire_sha=digest(bytes(row)),
            invalid=sum(x>=29 for x in body[1:]),
            opening_suffix=body[1:4],valid_quads={lang:sum(max(body[i:i+4])<n
            for i in range(len(row)-3)) for lang,n in [('EN',26),('FI',29)]}))
    return dict(panels=stats,distinct=len(seen),scores=scores[0],cpu=time.process_time()-start,utc=utc())


if __name__=='__main__':
    report = verify()
    write(OUT/'check.json',report)
    print(report)
