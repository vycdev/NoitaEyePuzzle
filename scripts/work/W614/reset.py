"""Verify shortest synchronization witnesses by literal playback."""
from draws import *
import subprocess,time
from collections import Counter
start=time.process_time()
lines=subprocess.check_output([str(BULK/'reset')],text=True).splitlines()
native=float(lines.pop())
assert len(lines)==128
stats=Counter()
records=[]
for k,(a,b) in enumerate(running.PAIRS):
    examples=[]
    for line in lines[2*k:2*k+2]:
        d,n,*word=map(int,line.split())
        allowed=[]
        if d>0:
            assert len(word)==d and not {0,41}.intersection(word)
            letters=[]
            for p in range(82):
                xs=audit.scan([audit.TABLES[b][p]]+word,a,b,True)
                assert audit.scan(xs,a,b,False)[1:]==word
                if max(xs)<29:allowed.append(p)
                letters.append(xs)
            for t in range(d+1):
                indices={(a*xs[t]+b)%40 for xs in letters}
                assert (len(indices)==1)==(t==d)
        examples.append([d,n,word,allowed])
    assert examples[0][0]==examples[1][0] or -1 in [e[0] for e in examples]
    stats[str((examples[0][0],examples[1][0]))]+=1
    records.append(examples)
print(stats,max(e[1] for v in records for e in v),sum(any(e[3] for e in v) for v in records),native)
write(OUT/'reset.json',dict(records=records,stats=stats,cpu=[time.process_time()-start,native]))
