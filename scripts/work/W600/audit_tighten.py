"""Follow-up I replay. Complex integer pair scoring from the B audit."""
import hashlib
import json
import math
import time
from audit_joint import build,r


def trial(i,src,total):
    take = r.choose('tighten',i)
    bags = []
    interior = 0j
    crossings = 0
    for n in r.L:
        x = take(len(src[0])-n+1)
        l,w,u = r.parts(src,x,n)
        interior += sum(total(word) for word in l+w+u)
        ids = src[1][x:x+n]
        crossings += sum(a!=b for a,b in zip(ids,ids[3:]))
        bags.append((''.join(l),w,''.join(u)))
    pairs = []
    for k in range(65):
        value = sum(total(l+(r.ref.mix(w,take) if k else ''.join(w))+u)
                    for l,w,u in bags)-interior
        pairs.append((int(value.real),int(value.imag)))
    hits = sum(x>=pairs[0][0] and (y-pairs[0][1])/crossings>2 for x,y in pairs[1:])
    return hits,str(pairs)


if __name__=='__main__':
    t = time.monotonic()
    src = r.load()
    total = build(r.ref.parse('FI'))
    numerator = 0
    for k in range(16):
        digest,counts = json.loads((r.OUT/('tight%d.json'%k)).read_text())
        assert len(counts)==1024
        h = hashlib.sha256()
        for j,c in enumerate(counts):
            observed,vals = trial(1024*k+j,src,total)
            assert c==observed
            numerator += min(50*c,21*64)
            h.update(vals.encode())
        assert h.hexdigest()==digest
        print(k,time.monotonic()-t,flush=True)
    lower = numerator/(50*64*16384)-21/250-21/50*math.sqrt(math.log(100)/32768)
    assert abs(lower-json.loads((r.OUT/'tighten.json').read_text())['bound'])<1e-14
    report = dict(bound=lower,score_pairs=65*16384,seconds=time.monotonic()-t)
    print(report)
    (r.OUT/'audit_tighten.json').write_text(json.dumps(report)+'\n')
