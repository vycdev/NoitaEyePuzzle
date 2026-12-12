from draws import *
import time

start = time.process_time()
books,counts,replay = sources()
tables = running.tables_for(counts)
cases = generate(books,'development',False)
report = []
for arm in (1,3):
    for i,case in enumerate(cases):
        rng = rng_for('W517','heterogeneous',arm,i)
        plain = case['plain']
        for proposal in range(1,257):
            orders = rng.sample(running.ORDERS,10-arm)
            columns = [orders[0]]*(arm-1)+orders
            wire = [emit([b],(p,b[0]))[0] for b,p in zip(plain,columns)]
            if samples.full(wire):
                break
        else:
            raise RuntimeError
        packet_shape(wire)
        assert [audit.forward([b],(p,b[0]))[0] for b,p in zip(plain,columns)]==wire
        out = running.solve(wire,tables)
        assert out['minimum']==0
        audit.verify(wire,out,replay)
        o = out['offer']
        exact = [j for j,b in enumerate(plain) if o and b[1:]==o['text'][j][1:]]
        matches = [j for j,p in enumerate(columns) if o and list(p)==o['key'][0]]
        report.append(dict(arm=arm,case=i,orders=columns,proposal=proposal,
                           exact=exact,matches=matches,output=out))
        print(arm,i,exact,matches,flush=True)
write(OUT/'mixture.json',dict(data=report,cpu=time.process_time()-start))
