"""Conservative full-support probabilities and independent small-case validation."""
from draws import *
import subprocess,math,time
from fractions import Fraction
from collections import Counter
start=time.process_time()
lines=subprocess.check_output([str(BULK/'support')],text=True).splitlines()
cpu=float(lines.pop())
assert len(lines)==2*64*82
it=iter(lines)
res={}
for n in [26,29]:
    bounds=[]
    for k,pair in enumerate(running.PAIRS):
        total=0
        for v in range(83):
            if v==66:continue
            row=list(map(int,next(it).split()))
            assert len(row)==18
            total+=math.prod(row[1::2])
            if (k,v) in [(0,0),(7,82),(22,34),(63,67)]:
                # Exact missing fractions from individual wire labels and integers.
                states={(0,66):1}
                for t in range(1,136):
                    nxt=Counter()
                    for (p,u),ways in states.items():
                        m=audit.TABLES[(pair[0]*p+pair[1])%40]
                        for x in range(n):
                            y=audit.CHART[u][(m[x]+17*t)%82]
                            if y!=v:nxt[x,y]+=ways
                    states=nxt
                    if t+1 in LENGTHS:
                        j=2*sorted(LENGTHS).index(t+1)
                        exact=sum(states.values())*(1<<52)
                        assert row[j]*n**t<=exact<=row[j+1]*n**t
        bounds.append(total)
    res[str(n)]=bounds
    print(n,float(Fraction(max(bounds),1<<468)),bounds.index(max(bounds)))
write(OUT/'support.json',dict(upper=res,denominator_bits=468,cpu=[cpu,time.process_time()-start]))
