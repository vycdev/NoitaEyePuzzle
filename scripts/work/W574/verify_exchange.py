"""Independent witness check on the 12 read local controls."""
import time
from itertools import groupby
from draws import *

start=time.process_time()
books,_,replay=sources()
cases=generate(books,'development',False)
rows=[]
for i,case in enumerate(read(OUT/'exchange.json')['cases']):
    p=cases[i]
    for arm,d in case['arms'].items():
        wire=d['wire']
        out=d['result']
        assert samples.check_null(p['wire'],wire)==d['distance']
        audit.verify(wire,out,replay)
        o=out['offer']
        assert o['key'][:2]==p['key'][:2]
        assert audit.invert(wire,o['key'])==o['text']
        assert emit(o['text'],o['key'])==wire==audit.forward(o['text'],o['key'])
        spans=[]
        for old,new,x,y in zip(p['wire'],wire,p['plain'],o['text']):
            assert 4*hamming([old],[new])>=len(old)-26
            pos=0
            intervals=[]
            for same,group in groupby(zip(x,y),lambda g:g[0]==g[1]):
                length=len(list(group))
                if same:
                    intervals.append((length,pos))
                pos+=length
            spans.append(max(intervals))
        print(i,arm,spans)
        rows.append(dict(case=i,arm=arm,spans=spans,key=o['key'],text=digest(dumps(o['text']))))
write(OUT/'verify_exchange.json',dict(rows=rows,cpu=time.process_time()-start))
