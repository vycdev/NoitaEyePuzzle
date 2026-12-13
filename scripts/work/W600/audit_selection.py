"""Rescore E via full text minus invariant interiors and audit movement."""
import hashlib
import json
import math
import time
import recount as r


def scorer(book):
    models = r.subtract(book,'FI',29)
    def term(q):
        a,b = [d.get(q,e.get(q[:3],-math.log(29))) for d,e in models]
        return a-b
    table = {q:term(q) for d,e in models for q in d}
    back = {s:term(s+'!') for d,e in models for s in e}
    native = r.model(book,29)
    def total(s):
        terms = []
        for i in range(len(s)-3):
            q = s[i:i+4]
            x = table.get(q)
            terms.append(x if x is not None else back.get(q[:3],0))
        return math.fsum(terms),native(s)
    return total


def trial(i,src,total,record):
    take = r.choose('choose',i)
    bags = [r.parts(src,take(len(src[0])-k+1),k) for k in r.L]
    words = [x for l,w,u in bags for x in l+w+u]
    size = 1000-sum(max(0,len(x)-3) for x in words)
    internal = list(map(sum,zip(*(total(x) for x in words))))
    def measure(orders):
        scores = [total(''.join(l)+''.join(w[k] for k in indices)+''.join(u))
                  for (l,w,u),indices in zip(bags,orders)]
        a,b = map(sum,zip(*scores))
        return (a-internal[0])/size,b-internal[1]
    normal = [list(range(len(w))) for l,w,u in bags]
    g,d = measure(normal)
    slots = sum(map(len,normal))
    edges = slots-len(normal)
    gap = 1
    for arm,(first,digest,weak) in enumerate(record):
        signature = hashlib.sha256()
        results = []
        for _ in range(199):
            orders = []
            for seq in normal:
                if arm:
                    pairs = list(zip(seq[::2],seq[1::2]))
                    idx = [j for z in r.reorder(pairs,take) for j in z]+seq[2*len(pairs):]
                else:
                    idx = r.reorder(seq,take)
                orders.append(idx)
            x,y = measure(orders)
            diff = x-g
            gap = min(gap,abs(diff),abs(x-r.FIX['cutoffs'][2]))
            wins = diff>0 and y>d
            heavy = False
            if wins:
                same = kept = 0
                for (_,w,_),seq in zip(bags,orders):
                    same += sum(a==w[j] for a,j in zip(w,seq))
                    old = set(zip(range(len(w)),range(1,len(w))))
                    kept += len(old.intersection(zip(seq,seq[1:])))
                heavy = same<=slots/5 and kept<=edges*(65 if arm else 20)/100
            code = int(heavy)*16+int(wins)*8+int(x>=r.FIX['cutoffs'][2])*4+int(y>=d)*2+int(x>=g)
            signature.update(('%d,%d;'%(y,code)).encode())
            results.append(code)
        assert [next((u for u,c in enumerate(results,1) if c&(1<<k)),200) for k in range(5)]==first
        assert signature.hexdigest()==digest
        assert weak==[sum(c&mask==mask for c in results) for mask in (1,2,3)]
    return gap


if __name__=='__main__':
    t = time.monotonic()
    src = r.load()
    score = scorer(r.ref.parse('FI'))
    gap = 1
    rows = []
    for k in range(4):
        data = json.loads((r.OUT/('choose%d.json'%k)).read_text())
        for record in data:
            gap = min(gap,trial(len(rows),src,score,record))
            rows.append(record)
        print(k,gap,time.monotonic()-t,flush=True)
    stats = json.loads((r.OUT/'selection.json').read_text())
    assert len(rows)==1024 and gap>1e-10
    for arm in (0,1):
        for m,expected in zip((1,4,16,64,199),stats['counts'][arm]):
            for h in range(5):
                assert expected[h]==sum((row[arm][0][h]>m)==(h<2) for row in rows)
            assert abs(expected[5]-expected[3]/1024+math.sqrt(math.log(1000)/2048))<1e-12
    result = dict(scores=1024*399,min_margin=gap,seconds=time.monotonic()-t)
    (r.OUT/'audit_selection.json').write_text(json.dumps(result)+'\n')
