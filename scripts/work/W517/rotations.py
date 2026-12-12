from draws import *
import math
import time
from collections import Counter,defaultdict
from functools import lru_cache

start = time.process_time()
orders = running.ORDERS
books,counts,replay = sources()
cases = generate(books,'development',False)
shift = []
for length in LENGTHS:
    n = length-1
    routes = {bytes(audit.path(length,p)):i for i,p in enumerate(orders)}
    translations = [bytes([0]+[(j-d)%n+1 for j in range(n)]+[0]*(255-n)) for d in range(1,n)]
    values = {}
    for route,i in routes.items():
        for d,tr in enumerate(translations,1):
            rival = route.translate(tr)
            if rival in routes:
                values[i,routes[rival]]=d
    # Compare modulo-n first differences via sliced columns, 0-based.
    signatures = defaultdict(list)
    for i,p in enumerate(orders):
        z = [v for c in p for v in range(c,n,6)]
        signatures[bytes((b-a)%n for a,b in zip(z,z[1:]))].append(i)
    independent = {(a,b):(orders[a][0]-orders[b][0])%n
                   for g in signatures.values() for a in g for b in g if a!=b}
    assert values==independent
    shift.append(values)

@lru_cache(None)
def terms(k,i,d):
    row = bytes(cases[k]['plain'][i][1:])
    row = row[d:]+row[:d]
    results = []
    for size,freq,ctx in replay.values():
        def logp(q):
            return math.log((1+freq[q])/(size+ctx[q[:-1]]) if max(q)<size else 1e-9)
        fixed = math.fsum(logp(row[j:j+4]) for j in range(len(row)-3))
        results.extend(fixed+logp(bytes([h])+row[:3]) for h in range(29))
    return results

full = [{a for a,p in enumerate(orders) if samples.full(emit(c['plain'],(p,c['key'][1])))}
        for c in cases]
data = []
for stem,subsets in [('census',[(i,) for i in range(9)]),
                     ('pairs',[(i,j) for i in range(9) for j in range(i)])]:
    prior = read(OUT/(stem+'.json'))['data']
    for z,bodies in enumerate(subsets):
        both = set.intersection(*(set(shift[b]) for b in bodies))
        hist = Counter(tuple(shift[b][key] for b in bodies) for key in both)
        wins = []
        for k,r in enumerate(prior):
            def high(ds):
                return max(map(sum,zip(*(terms(k,i,d) for i,d in zip(bodies,ds)))))
            base = high([0]*len(bodies))
            beaten = {ds for ds in hist if high(ds)>base+1e-7}
            losers = {a for a,c in both if a in full[k] and tuple(shift[b][a,c] for b in bodies) in beaten}
            total = len(full[k])-r['results'][z]['wins']
            assert len(losers)<=total
            wins.append([len(losers),total])
        data.append(dict(bodies=bodies,shifts=sorted(hist.items()),losses=wins))
        if both:
            print(bodies,len(both),wins)
write(OUT/'rotations.json',dict(data=data,cpu=time.process_time()-start))
