"""Path-coloring null and atlas clock checks."""
from collections import Counter
import itertools
import json
import math
import time
import screen as sc
import geometry


def mass(w,m):
    counts = Counter({1:1})
    for i in range(1,w):
        nc = Counter()
        for k,n in counts.items():
            nc[k] += n*(k-1)
            if k<m:
                nc[k+1] += n
        counts = nc
    total = m*(m-1)**(w-1)
    assert sum(n*math.perm(m,k) for k,n in counts.items())==total
    return {w-k:n*math.perm(m,k)**2 for k,n in counts.items()},total**2


def independent(w):
    r = sc.rng('independent',w)
    def draw():
        y = [r.randrange(83)]
        while len(y)<w:
            v = r.randrange(82)
            y.append(v+(v>=y[-1]))
        return sc.shape(y)
    n = 65536
    hit = rich = 0
    for _ in range(n):
        a,b = draw(),draw()
        if a==b:
            hit += 1
            rich += w-max(a)-1>=4
    h,d = mass(w,83)
    p = sum(h.values())/d
    assert abs(hit-p*n)<=5*math.sqrt(p*(1-p)*n)
    return dict(p=p,rich_p=sum(v for k,v in h.items() if k>=4)/d,draws=n,hits=hit,rich_hits=rich)


def planted(w):
    r = sc.rng('plants',w)
    for p,row in enumerate(sc.offsets(w)):
        desired = [i%11 for i in range(w)]
        plain = [(t-v)%83 for t,v in zip(desired,row)]
        x = sc.gate.encrypt_ranks(plain,(p,1,0))
        assert x==desired
        a,b = r.sample(range(83),83),r.sample(range(83),83)
        y = [a[c] for c in x]
        z = [b[c] for c in desired]
        assert sc.shape(y)==sc.shape(z) and sc.encode(plain,[row])[0]==sc.shape(z)
        z[-1] = b[12]
        assert sc.shape(y)!=sc.shape(z)
    return 17


def reset():
    records = []
    for row in json.loads(sc.ATLAS.read_text())['rows']:
        full = row['core_signature']
        (i,_),(j,_) = row['coordinates']
        for w,whole in ((24,False),(26,False),(len(full),True)):
            off = sc.offsets(w)
            for k in range(len(full)-w+1):
                s = full[k:k+w]
                if not whole and len(set(s))>w-4:
                    continue
                good = 0
                for shift in range(17):
                    a,b = (i+k+shift)%17,(j+k+shift)%17
                    allowed = geometry.compatible(s,off[a],off[b],83)
                    # Directly integrate from each position to every subsequent repeat.
                    ok = True
                    for u in range(w):
                        left = right = 0
                        for v in range(u+1,w):
                            left += sc.GEAR[(a+v-1)%17]
                            right += sc.GEAR[(b+v-1)%17]
                            if s[v]==s[u] and (left-right)%83:
                                ok = False
                    assert allowed==ok
                    good += allowed
                records.append(dict(id=row['id'],w=w,full=whole,offset=k,
                                    phase_gap=(j-i)%17,allowed=good))
    return records


if __name__=='__main__':
    start = time.perf_counter()
    for m in (3,4,5):
        for w in range(2,7):
            h,d = mass(w,m)
            c = Counter(sc.shape(x) for x in itertools.product(range(m),repeat=w)
                        if all(a!=b for a,b in zip(x,x[1:])))
            assert sum(h.values())==sum(n*n for n in c.values()) and sum(c.values())**2==d
    report = dict(controls={w:[planted(w),independent(w)] for w in (24,26)},atlas=reset())
    report['seconds'] = time.perf_counter()-start
    print(report['controls'],Counter((z['full'],z['allowed']) for z in report['atlas']))
    (sc.OUT/'controls.json').write_text(json.dumps(report,indent=1)+'\n')
