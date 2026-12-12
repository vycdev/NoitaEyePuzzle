"""Mixtures of two per-panel steps, sharing one head. Gray-code census."""
from collections import Counter
import resource
import subprocess
import time
from draws import *
from check_radius import quantize


def mixtures(c,tables,replay):
    h = c['key'][1]
    bank = [emit(c['plain'],(s,h)) for s in running.ORDERS]
    assert all(w==audit.forward(c['plain'],(s,h)) for s,w in enumerate(bank,1))
    # For every assignment to contain every symbol, each symbol needs at least
    # one body where it occurs for both choices. Otherwise explicitly filter.
    support = [[set(b) for b in w] for w in bank]
    bad = []
    for a in range(32):
        for b in range(a+1,32):
            for x in set(range(83))-set.union(*(u&v for u,v in zip(support[a],support[b]))):
                for m in range(1,511):
                    if all(x not in support[b if m>>j&1 else a][j] for j in range(9)):
                        bad.append((a,b,m))
    rows = []
    for w in bank:
        for b in w:
            scores = []
            for s in running.ORDERS:
                p = audit.invert([b],(s,0))[0]
                fixed = [sum(quantize(p[i:i+4],replay[lang]) for i in range(1,len(p)-3))
                         for lang in ('EN','FI')]
                for x in range(29):
                    for i,lang in enumerate(('EN','FI')):
                        scores.append(fixed[i]+quantize([x]+p[1:4],replay[lang]))
            rows.append(' '.join(map(str,scores)))
    rows.append(str(len(set(bad))))
    for item in sorted(set(bad)):
        rows.append(' '.join(map(str,item)))
    result = subprocess.check_output([BULK/'mixed'],input='\n'.join(rows),text=True)
    records = []
    for i,line in enumerate(result.splitlines()):
        values = list(map(int,line.split()))
        gap,a,b,m,win = values[-5:]
        steps = [b if m>>j&1 else a for j in range(9)]
        wire = [bank[s-1][j] for j,s in enumerate(steps)]
        out = running.solve(wire,tables)
        audit.verify(wire,out,replay)
        assert win==out['winners'][0][0]
        if i<4 or gap>=0:
            assert abs(1000*(out['best']-out['runner_order'])-gap/1e6)<.002
        else:
            minority = min((a,b),key=steps.count)
            partial = audit.invert(wire,(minority,0))
            value = max(audit.score([[x]+p[1:] for p in partial],t)
                        for x in range(29) for t in replay.values())
            assert abs(1000*(value-out['best'])-gap/1e6)<.002
        o = out['offer']
        row = dict(hist=values[:-5],gap=gap,steps=steps,winners=out['winners'],
                   exact_suffixes=o and sum(p[1:]==q[1:] for p,q in zip(o['text'],c['plain'])))
        if i==4:
            row['offer'] = o
        records.append(row)
    assert sum(sum(r['hist'][:4]) for r in records)+len(set(bad))==496*510
    return dict(records=records,rejected=len(set(bad)))


if __name__=='__main__':
    start = time.process_time()
    books,counts,replay = sources()
    tables = running.tables_for(counts)
    report = []
    for c in generate(books,'development',False):
        report.append(mixtures(c,tables,replay))
        print(c['key'],report[-1]['rejected'],round(time.process_time()-start,1),flush=True)
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    write(OUT/'mixed.json',dict(cpu=time.process_time()-start,
        child_cpu=usage.ru_utime+usage.ru_stime,cases=report))
