"""Exact partitions, with no hash-based equality assumptions."""
import time
from collections import defaultdict, Counter
from draws import *


def classes(views):
    groups=defaultdict(list)
    for k,v in views.items():
        groups[v].append(k)
    return dict(count=len(groups),sizes=dict(Counter(map(len,groups.values()))),
                collisions=[g for g in groups.values() if len(g)>1])


def census(case,decode):
    views,orders={},{}
    panels=[{} for _ in LENGTHS]
    states=[{} for _ in LENGTHS]
    rows=running.ranks(case['wire']) if decode else [b[1:] for b in case['plain']]
    for key in running.PAIRS:
        for i,row in enumerate(rows):
            t,u=[],[]
            z=running.stream(row,key,decode,t)
            assert z==audit.scan(row,*key,decode,u) and t==u
            panels[i][key]=bytes(z)
            states[i][key]=b''.join(t)
        views[key]=tuple(p[key] for p in panels)
        orders[key]=tuple(s[key] for s in states)
        if decode:
            text=[[0]+list(b) for b in views[key]]
            assert audit.forward(text,(*key,0))==case['wire']
        else:
            assert views[key]==tuple(map(bytes,running.ranks(audit.forward(
                case['plain'],(*key,case['key'][2])))))
    def distinct_at(d,w,offset):
        for tick in range(max(LENGTHS)):
            if len({tuple(b[:w*(tick+offset)] for b in v) for v in d.values()})==64:
                return tick
    true=tuple(case['key'][:2])
    return dict(outputs=classes(views),traces=classes(orders),
                first_outputs=distinct_at(views,1,0),first_orders=distinct_at(orders,82,1),
                true_aliases=[k for k in views if views[k]==views[true]],
                panel_outputs=[classes(p) for p in panels],panel_orders=[classes(p) for p in states])


if __name__=='__main__':
    if (OUT/'traces.json').exists():
        raise SystemExit('Trace census already recorded, skipping duplicate development chain')
    start=time.process_time()
    books,counts,replay=sources()
    cases=generate(books,'development',False)
    results=read(OUT/'development.json')['cases']
    data=[]
    for c,r in zip(cases,results):
        row=dict(key=c['key'],language=c['language'],encode=census(c,False),decode=census(c,True))
        o=r['results'][0]['offer']
        row['correct']=1027-hamming(c['plain'],o['text']) if o else None
        row['selected']=o and o['key']
        data.append(row)
        print(row['key'],row['correct'],row['selected'])
        for d in (row['encode'],row['decode']):
            print(d['outputs'],d['traces'],d['first_orders'],d['first_outputs'])
    write(OUT/'traces.json',dict(data=data,cpu=time.process_time()-start))
