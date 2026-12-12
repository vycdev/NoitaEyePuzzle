import time
from draws import *

start = time.process_time()
walk = [[(66+t)%83 for t in range(n)] for n in LENGTHS]
packet_shape(walk)
for p in running.ORDERS:
    for size in LENGTHS:
        n = size-1
        tags = list(range(n))
        routed = [((t-p[0])%n,(t-p[1])%n) for t in tags]
        for aligned in (list(running.align(routed,p)),audit.scatter(routed,p)):
            assert [(a[0],b[1]) for a,b in aligned]==[(i,i) for i in tags]
    key = [list(p),sum(p)%29]
    text = audit.invert(walk,key)
    assert running.emit(text,key)==walk==audit.forward(text,key)
    assert [[key[1]]+running.restore(b,p) for b in running.ranks(walk)]==text
for a in range(83):
    for r in range(82):
        assert audit.CHART[a][r]==r+(r>=a)
        assert running.ranks([[a,audit.CHART[a][r]]])==[[(r-17)%82]]
for b in ([66,66],[66,83],[65,0]):
    try:
        packet_shape([b],lengths=(2,),full=False)
    except ValueError:
        pass
    else:
        raise AssertionError
books,counts,replay = sources()
tables = running.tables_for(counts)
cases = generate(books,'development',False)
report = []
for case in cases:
    distances = verify_case(case,books)
    results = []
    for wire in [case['wire']]+[t['wire'] for t in case['twins']]:
        o = running.solve(wire,tables)
        audit.verify(wire,o,replay)
        results.append(o)
    plant = results[0]['offer']
    report.append(dict(language=case['language'],key=case['key'],distances=distances,
                       results=results,errors=hamming(case['plain'],plant['text']) if plant else None))
    print(case['language'],report[-1]['errors'],[o['minimum'] for o in results],flush=True)
rows = [[0]*(n-1) for n in LENGTHS]
flat = running.decide(rows,{l:({},0.) for l in tables})
assert flat['offer'] is None and flat['distinct']==29 and len(flat['winners'])==7424
dup = running.decide(rows,{l:({(1,0,0,0):1.},0.) for l in tables})
assert dup['distinct']==1 and len(dup['winners'])==256 and dup['offer']['key']==[[0,0],1]
wire = [b[:] for b in cases[0]['wire']]
wire[0][1] = next(x for x in range(83) if x not in wire[0][:3] and sum(wire,[]).count(wire[0][1])>1)
packet_shape(wire)
x = audit.invert(wire,cases[0]['key'])
assert 1<=hamming(x,cases[0]['plain'])<=4 and running.emit(x,cases[0]['key'])==wire
write(OUT/'development.json',dict(cases=report,paths=256*9,script=pin(__import__('pathlib').Path(__file__)),
    walk_digest=digest(dumps(walk)),flat_texts=flat['distinct'],duplicate_keys=len(dup["winners"]),cpu=time.process_time()-start))
