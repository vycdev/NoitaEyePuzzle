"""Different delays per body, in two paired arms."""
import time
from draws import *

start = time.process_time()
books,counts,replay = sources()
tables = running.tables_for(counts)
report = []
for i,c in enumerate(generate(books,'development',False)):
    rng = rng_for('W533','mixed',i)
    text = c['plain']
    for attempt in range(1,257):
        k = rng.sample(range(16),9)
        designs = [[(j,j) for j in k],[(j,0) for j in k]]
        arms = [[emit([b],[p,b[0]])[0] for p,b in zip(keys,text)] for keys in designs]
        if all(map(samples.full,arms)):
            break
    else:
        raise samples.Exhausted
    for keys,w in zip(designs,arms):
        packet_shape(w)
        o = running.solve(w,tables)
        audit.verify(w,o,replay)
        r = dict(case=i,proposal=attempt,keys=keys,result=o)
        if o['offer']:
            y = o['offer']['text']
            p = tuple(o['offer']['key'][0])
            r.update(used=p in keys,exact=sum(a[1:]==b[1:] for a,b in zip(y,text)),
                     errors=hamming(text,y))
        report.append(r)
write(OUT/'mixed.json',dict(arms=report,cpu=time.process_time()-start))
