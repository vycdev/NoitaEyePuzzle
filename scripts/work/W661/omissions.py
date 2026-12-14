"""Audit projected hits for actual coordinate omissions and replay the direct minima."""
import json
from time import perf_counter
from packet import load,menu
from replay import step_bits
from binary import clock
from run import OUT
from price import dimension

start = perf_counter()
proj = json.loads((OUT/'project.json').read_text())
price = json.loads((OUT/'price.json').read_text())
_,rows = load()
arms = dict(menu(rows))
out = {}
for k in (4,5):
    hits = {(name,h[1]) for name,v in proj.items() if name.startswith('P')
            for h in v[str(k)]['hits']}
    assert all(g<512 for name,g in hits)
    assert hits=={(name,g) for r,name,g,_ in price['small'] if r<=8-k}
    for name,g in sorted(hits):
        for frame in ('B','P'):
            label = frame+name[1:]
            bits = arms[label]
            # Precompute the linear state action, then directly clock every start.
            cols = [[clock(b,g,s) for b in bits] for s in [0]+[1<<i for i in range(8)]]
            cases = []
            best = 0
            for s in range(256):
                ends = cols[0].copy()
                for j in range(8):
                    if s>>j&1:
                        ends = [a^b^c for a,b,c in zip(ends,cols[0],cols[1+j])]
                assert ends==[step_bits(b,g,s) for b in bits]
                fixed = [i for i in range(8) if len({x>>i&1 for x in ends})==1]
                changed = 0
                for x in ends:
                    changed |= x^ends[0]
                assert len(fixed)==8-bin(changed).count('1')
                best = max(best,len(fixed))
                if dimension(ends)<=4:
                    cases.append([s,fixed])
            assert cases
            out[label] = dict(g=g,rank4=cases,max_fixed=best)
out['seconds'] = perf_counter()-start
print(out)
(OUT/'omissions.json').write_text(json.dumps(out,indent=2)+'\n')
