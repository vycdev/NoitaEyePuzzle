"""Generate key-free uniform single-exchange controls."""
from exchange import blocks,arcs
from draws import *
import time


def pool(b):
    def eligible(paths):
        return sorted({tuple(y) for y in paths if 4*hamming([y],[b])>=len(b)-26})
    x = eligible(blocks(b))
    assert x==eligible(arcs(b)) and x
    return x


def make_controls(i,wire):
    pools = [pool(b) for b in wire]
    controls = []
    for j in range(2):
        rng = rng_for('W533','local',i,j)
        for _ in range(256):
            twin = [list(rng.choice(p)) for p in pools]
            if twin not in controls:
                samples.check_null(wire,twin)
                controls.append(twin)
                break
        else:
            raise samples.Exhausted
    return pools,controls


def analyze(i,c):
    pools,controls = make_controls(i,c['wire'])
    outputs = []
    for w in controls:
        o = running.solve(w,tables)
        audit.verify(w,o,replay)
        outputs.append(dict(result=o,wire=w,distance=hamming(w,c['wire'])))
    ratios = []
    for xs in pools:
        total = 0
        for b in xs:
            y = audit.invert([b],c['key'])
            assert emit(y,c['key'])==[list(b)]
            total += max(y[0])<running.PALETTES[c['language']]
        ratios.append([total,len(xs)])
    return dict(ratios=ratios,controls=outputs)


if __name__=='__main__':
    start = time.process_time()
    books,counts,replay = sources()
    tables = running.tables_for(counts)
    report = [analyze(i,c) for i,c in enumerate(generate(books,'development',False))]
    write(OUT/'local.json',dict(cpu=time.process_time()-start,cases=report))
