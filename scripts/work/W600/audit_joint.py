"""Rebuild B from ID spans, independent counts and complete-string scoring."""
from collections import Counter
import hashlib
import json
import math
import time
import recount as r


def build(book):
    allq,inside,perms = Counter(),Counter(),Counter()
    def update(c,s):
        c.update(s[i:i+4] for i in range(len(s)-3))
    for k in range(1,17):
        s,ids = book[k]
        update(allq,s)
        w = r.words(s,ids)
        for word in w:
            update(inside,word)
        for u in range(32):
            update(perms,r.ref.mix(w,r.choose_for('trainnull-FI',(k-1)*32+u)))
    for q,n in inside.items():
        perms[q] -= n*32
    assert min(perms.values())>=0
    counts = [allq,allq-inside,+perms]
    prefixes = []
    for c in counts:
        d = Counter()
        for q,n in c.items():
            d[q[:3]] += n
        prefixes.append(d)

    def cost(q):
        # Integer ratios, multiply shuffled numerator & denominator by 32.
        a,b,c = [math.log((h[q]+f)/(u[q[:3]]+29*f))
                 for h,u,f in zip(counts,prefixes,(1,1,32))]
        return complex(round(a*1e9),round((b-c)*1e9))

    known = {q:cost(q) for q in set(allq)|set(perms)}
    back = {k:cost(k+'!') for k in set(prefixes[0])|set(prefixes[2])}
    default = cost('!!!!')

    def total(s):
        v = 0j
        for i in range(len(s)-3):
            q = s[i:i+4]
            t = known.get(q)
            v += t if t is not None else back.get(q[:3],default)
        return v
    return total


def replay(src,total,models,i,row):
    saved,digest = row
    take = r.choose('joint',i)
    bags = [r.parts(src,take(len(src[0])-k+1),k) for k in r.L]
    packets = [r.rearrange(bags,take,a) for a in ('original','word','pair')]
    means = [r.evaluate(z,models,29)[2] for z in packets]
    error = max(abs(x-y[0]) for x,y in zip(means,saved))
    assert error<1e-10
    inside = sum(total(w) for panel in packets[0] for w in panel)

    def score(panels):
        v = sum(map(total,panels))-inside
        # Both integers are far below 2**53, so complex addition is exact.
        assert abs(v)<2**52
        return int(v.real),int(v.imag)

    vals = [score(map(''.join,z)) for z in packets]
    refs = []
    for k in [0,0,1]:
        pairs = bool(refs)
        pool = []
        for words,(l,w,u) in zip(packets[k],bags):
            m = words[len(l):len(l)+len(w)]
            extra = ''
            if pairs:
                if len(m)%2:
                    extra = m.pop()
                m = list(map(''.join,zip(m[::2],m[1::2])))
            pool.append((''.join(l),m,extra+''.join(u)))
        refs.append([score(l+r.ref.mix(m,take)+u for l,m,u in pool) for _ in range(199)])
    assert hashlib.sha256(str([vals]+refs).encode()).hexdigest()==digest,i
    calls = []
    for a,target in enumerate(vals):
        ranks = [200-sum(v>q for q in col) for ref in [refs[0],refs[2 if a==1 else 1]]
                 for v,col in zip(target,zip(*ref))]
        assert ranks==saved[a][1:]
        calls.append([means[a]>=r.FIX['cutoffs'][2]]+[v<11 for v in ranks])
    return error,calls


if __name__=='__main__':
    t = time.monotonic()
    src = r.load()
    book = r.ref.parse('FI')
    total = build(book)
    m = r.ref.Model(book,29)
    models = [(m.cost,m.back)]+r.subtract(book,'FI',29)
    errors,calls = [],[]
    for k in range(8):
        chunk = json.loads((r.OUT/('joint%d.json'%k)).read_text())
        assert len(chunk)==256
        for row in chunk:
            e,c = replay(src,total,models,len(errors),row)
            errors.append(e)
            calls.append(c)
        print(k,max(errors),time.monotonic()-t,flush=True)
    counts = [[sum(c[a][k] for c in calls) for a in range(3)] for k in range(5)]
    assert counts==json.loads((r.OUT/'joint.json').read_text())['calls']
    report = dict(calls=counts,max_error=max(errors),score_pairs=len(calls)*600,
                  seconds=time.monotonic()-t)
    (r.OUT/'audit_joint.json').write_text(json.dumps(report)+'\n')
