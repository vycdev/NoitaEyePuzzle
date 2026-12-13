"""Follow-up G. Enumerate length-matched exchanges in the independent prose."""
from collections import defaultdict
import itertools
import time
import prose as p
from switch578 import edge_fn,add,totals


def metric(rows):
    assert all(v[0]>0 for v in rows)
    return [[sum((v[k]+v[k+1]/2)/v[0] for v in rows)/len(rows),
             sum(v[k+2]/v[0] for v in rows)/len(rows)/6e9] for k in (1,4)]


def scan(v,book,tables):
    edge = edge_fn('FI',tables)
    vocab = set()
    known = set()
    for i in range(1,17):
        w = book[i].words
        known.update(zip(w,w[1:]))
        vocab.update(w)
    out = {k:[totals() for _ in range(4)] for k in ('all','restricted','same','different','local')}
    groups = defaultdict(list)
    for i,(a,b) in enumerate(zip(v.words,v.words[1:])):
        if min(len(a),len(b))>=3:
            q = 4*(v.ends[i]-len(a))//len(v.text)
            groups[q,len(a),len(b)].append((i,a,b,edge(a[-3:]+b[:3])))
    for (q,la,lb),group in groups.items():
        for (i,a,b,x),(j,c,d,y) in itertools.combinations(group,2):
            if a==c or b==d or i+1==j:
                continue
            z,w = edge(a[-3:]+d[:3]),edge(c[-3:]+b[:3])
            u = x[0]+y[0]-z[0]-w[0]
            t = x[1]+y[1]-z[1]-w[1]
            add(out['all'][q],u,t)
            if ((a in vocab)!=(c in vocab) or (b in vocab)!=(d in vocab) or
                (a,b) in known or (a,d) in known or (c,b) in known or (c,d) in known):
                continue
            add(out['restricted'][q],u,t)
            add(out['same' if b[0]==d[0] else 'different'][q],u,t)
            if v.ends[j+1]-v.ends[i]+la<=136:
                add(out['local'][q],u,t)
    metrics = {}
    for k,rows in out.items():
        full = list(map(sum,zip(*rows)))
        metrics[k] = dict(count=full[0],pooled=metric([full]),quarters=metric(rows))
    return out,metrics


if __name__=='__main__':
    t = time.monotonic()
    cells,stats = scan(p.source(),*p.train())
    print(stats)
    p.save('switches',dict(cells=cells,metrics=stats,seconds=time.monotonic()-t))
