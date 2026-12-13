"""Independent J upper envelope via sorted thresholds and binary search."""
from bisect import bisect_left,bisect_right
from fractions import Fraction
import hashlib
import json
import math
import time
from audit_joint import build,r


def upper(data,sign):
    # Evaluate each threshold with d>0 just after it becomes a win.
    fixed = 0
    inc,dec = [],[]
    for k,(d,g),(a,b) in data:
        if d==a:
            fixed += sign*(g-b)>-2*k
        else:
            (inc if d>a else dec).append(Fraction(sign*(b-g)-2*k,d-a))
    inc.sort()
    dec.sort()
    return fixed+len(dec)+max([0]+[bisect_right(inc,z)-bisect_right(dec,z) for z in inc])


if __name__=='__main__':
    t = time.monotonic()
    src = r.load()
    score = build(r.ref.parse('FI'))
    digest = hashlib.sha256()
    data = [[],[]]
    for i in range(16384):
        take = r.choose('angle',i)
        cuts = []
        n = 0
        for m in r.L:
            x = take(len(src[0])-m+1)
            ids = src[1][x:x+m]
            n += sum(a!=b for a,b in zip(ids,ids[3:]))
            cuts.append(r.parts(src,x,m))
        inside = sum(score(w) for l,z,u in cuts for w in l+z+u)
        vals = []
        for label in ('original','word','pair'):
            packet = r.rearrange(cuts,take,label)
            v = sum(score(''.join(body)) for body in packet)-inside
            vals.append((int(v.real),int(v.imag)))
        digest.update(str((n,vals)).encode())
        for a,v in enumerate(vals[1:]):
            data[a].append((n,vals[0],v))
    orig = json.loads((r.OUT/'angle.json').read_text())
    assert digest.hexdigest()==orig['digest']
    for rows,saved in zip(data,orig['arms']):
        maxima = [upper(rows,s) for s in [1,-1]]
        count = sum(x>=d and y-g>2*k for k,(d,g),(x,y) in rows)
        assert count==saved['losses'] and maxima==saved['maxima']
        assert abs(saved['upper']-max(maxima)/16384-math.sqrt(math.log(1600)/8192))<1e-14
        assert abs(saved['lower']-count/16384+math.sqrt(math.log(200)/32768))<1e-14
    result = dict(score_pairs=3*len(rows),seconds=time.monotonic()-t)
    print(result)
    (r.OUT/'audit_angle.json').write_text(json.dumps(result)+'\n')
