"""Recompute all A arms independently and scan the empirical step functions."""
from collections import Counter
import hashlib
import json
import math
import time
import recount as r


def crossed(packet, tables):
    def terms():
        for words in packet:
            s = ''.join(words)
            ids = [i for i,w in enumerate(words) for _ in w]
            for j in range(len(s)-3):
                if ids[j]!=ids[j+3]:
                    q = s[j:j+4]
                    yield tables[0][0].get(q,tables[0][1].get(q[:3],-math.log(29)))-tables[1][0].get(
                        q,tables[1][1].get(q[:3],-math.log(29)))
    # Fill the shared unknown log explicitly, including unseen contexts.
    vals = list(terms())
    return sum(vals)/len(vals)


def check(src,models,label,quarter):
    rows = json.loads((r.OUT/(label+'.json')).read_text())
    n = 8192 if quarter is None else 4096
    assert len(rows)==n
    data = []
    error = 0
    digest = hashlib.sha256()
    for i,row in enumerate(rows):
        take = r.choose(label,i)
        bags = []
        for length in r.L:
            m = len(src[0])-length+1
            lo,hi = (0,m) if quarter is None else (math.ceil(m*quarter/4), math.ceil(m*(quarter+1)/4))
            bags.append(r.parts(src,lo+take(hi-lo),length))
        x = [crossed(r.rearrange(bags,take,a),models)
             for a in ('original','word','pair','reverse','legacy')]
        error = max(error,max(abs(a-b*1e-12) for a,b in zip(x,row)))
        digest.update(bytes([int(''.join(str(int(z>=r.FIX['cutoffs'][2])) for z in reversed(x)),2)]))
        data.append(x)
    assert error<1e-10
    eps = math.sqrt(math.log(2*25/.01)/(2*n))
    counts = []
    status = []
    for k in range(1,5):
        cx = Counter(v[0] for v in data)
        cy = Counter(v[k] for v in data)
        a,b = 0,0
        best = [n]*3
        for z in sorted(set(cx)|set(cy),reverse=True):
            a += cx[z]
            b += cy[z]
            for j,m in enumerate([eps,0,-eps]):
                if a/n+m>=.8:
                    best[j] = min(best[j],b)
        counts.append(best)
        status.append('exists' if best[2]/n+eps<=.10 else 'excluded' if best[0]/n-eps>.10 else 'unresolved')
    return dict(max_error=error,digest=digest.hexdigest(),min_false=counts,status=status,
                wins=[sum(v[0]>v[k] for v in data) for k in range(1,5)],
                calls=[sum(z>=r.FIX['cutoffs'][2] for z in col) for col in zip(*data)])


if __name__=='__main__':
    t = time.monotonic()
    src = r.load()
    models = r.subtract(r.ref.parse('FI'),'FI',29)
    report = {}
    for q in (None,0,1,2,3):
        label = 'global' if q is None else 'local'+str(q)
        report[label] = check(src,models,label,q)
        print(label,report[label],flush=True)
    primary = json.loads((r.OUT/'frontier.json').read_text())['cells']
    for label,v in report.items():
        cell = primary[label]
        for k in ['calls','digest','wins']:
            assert v[k]==cell[k]
        for k in ['min_false','status']:
            assert v[k]==[z[k] for z in cell['frontier']]
    (r.OUT/'audit_frontier.json').write_text(json.dumps(dict(cells=report,seconds=time.monotonic()-t))+'\n')
