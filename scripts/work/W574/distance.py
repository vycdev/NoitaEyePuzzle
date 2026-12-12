"""Validate all nearest alternative wires and compare bad-pair lower bounds."""
import subprocess,time,resource
from draws import *

start = time.process_time()
books,_,_ = sources()
cases = generate(books,'development',False)
data = '\n'.join(' '.join(map(str,[len(row),*row])) for c in cases for row in c['wire'])
lines = iter(subprocess.check_output([BULK/'distance'],input=data,text=True).splitlines())
results = []
for case in cases:
    wire = case['wire']
    true = tuple(case['key'][:2])
    cases_by_pair = {p:[] for p in running.PAIRS}
    for row in wire:
        for p in running.PAIRS:
            a,b,cost,*w = map(int,next(lines).split())
            assert (a,b)==p and cost==hamming([row],[w])
            cases_by_pair[p].append(w)
    rows = []
    for p,w in cases_by_pair.items():
        key = [*p,case['key'][-1]]
        plain = audit.invert(w,key)
        assert max(map(max,plain))<29 and audit.forward(plain,key)==emit(plain,key)==w
        packet_shape(w,full=False)
        lower = 0
        for body in audit.invert(wire,key):
            # A wire substitution can touch only adjacent pairs. Greedily
            # select disjoint two-pair neighborhoods starting at first bad.
            skip = False
            for i in range(1,len(body),2):
                bad = max(body[i:i+2])>=29
                if bad and not skip:
                    lower+=1
                    skip=True
                else:
                    skip=False
        value = hamming(wire,w)
        assert lower<=value
        if p==true:
            assert value==0
        else:
            rows.append(dict(pair=p,distance=value,lower=lower,full=samples.full(w),
                             panel=[hamming([x],[y]) for x,y in zip(wire,w)]))
    rows.sort(key=lambda r:(r['distance'],not r['full'],r['pair']))
    winner = rows[0]
    print(true,winner,min(r['lower'] for r in rows),sum(r['full'] for r in rows))
    results.append(dict(true=true,alternatives=rows,witness=cases_by_pair[winner['pair']]))
assert next(lines,None) is None
r = resource.getrusage(resource.RUSAGE_CHILDREN)
write(OUT/'distance.json',dict(cases=results,cpu=time.process_time()-start+r.ru_utime+r.ru_stime))
