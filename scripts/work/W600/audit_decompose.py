"""Follow-up D replay. Expose one random predecessor at a time."""
from collections import Counter
import json
import math
import time
import recount as r


def scorer(book):
    vocab,known,freq = set(),set(),Counter()
    for i in range(1,17):
        s,ids = book[i]
        w = r.words(s,ids)
        vocab.update(w)
        known.update(zip(w,w[1:]))
        freq.update(s[k:k+4] for k in range(len(s)-3))
    prefix = Counter()
    for q,n in freq.items():
        prefix[q[:3]] += n
    models = r.subtract(book,'FI',29)
    cache = {}

    def add(v,letters,factor):
        # A character is (letter, original token index, spelling or None if clipped).
        q = ''.join(z[0] for z in letters)
        if q not in cache:
            a,b = [x.get(q,y.get(q[:3],-math.log(29))) for x,y in models]
            d = round(math.log((1+freq[q])/(29+prefix[q[:3]]))*1e9)
            cache[q] = a-b,d/1e9
        tokens = {x[1] for x in letters}
        x,y = letters[0][2],letters[3][2]
        if not x or not y:
            group = 0
        elif len(tokens)>2:
            group = 1
        elif (x,y) in known:
            group = 2
        else:
            group = 3 if x in vocab and y in vocab else 4
        a,b = cache[q]
        v[group] += factor*a
        v[5+group] += factor*b
        v[10+group] += factor
    return add


def integrate(parts,width,add):
    l,words,u = parts
    def tag(i,w,clipped=False):
        return [(c,i,None if clipped else w) for c in w]
    left = tag(-1,''.join(l),True)
    right = tag(-2,''.join(u),True)
    chunks = [tag(i,w) for i,w in enumerate(words)]
    if width==2:
        if len(chunks)%2:
            right = chunks.pop()+right
        chunks = [a+b for a,b in zip(chunks[::2],chunks[1::2])]
    v = [0.0]*15

    def add_terms(previous,target,factor):
        stream = previous+target[:3]
        for j in range(len(stream)-3):
            add(v,stream[j:j+4],factor)

    def prior(pool,target,tail,factor,end):
        if not pool:
            add_terms((left+tail)[-3:],target,factor)
            return
        factor /= len(pool)+int(not end)
        if not end:
            add_terms((left+tail)[-3:],target,factor)
        for i,z in enumerate(pool):
            if len(z)+len(tail)>=3:
                add_terms((z+tail)[-3:],target,factor)
            else:
                prior(pool[:i]+pool[i+1:],target,z+tail,factor,end)

    history = left[-3:]
    for i,z in enumerate(chunks):
        add_terms(history,z,1)
        history = (history+z)[-3:]
        prior(chunks[:i]+chunks[i+1:],z,[],-1,False)
    if right:
        add_terms(history,right,1)
        prior(chunks,right,[],-1,True)
    return v


if __name__=='__main__':
    t = time.monotonic()
    src = r.load()
    add = scorer(r.ref.parse('FI'))
    rows = json.loads((r.OUT/'packets.json').read_text())
    delta = 0
    count = 0
    report = json.loads((r.OUT/'decompose.json').read_text())
    for k in (1,2):
        data = json.loads((r.OUT/('gain%d.json'%k)).read_text())
        rebuilt = []
        for (starts,n,*_),saved in zip(rows,data):
            panels = [integrate(r.parts(src,x,m),k,add) for x,m in zip(starts,r.L)]
            actual = [sum(col)/n for col in zip(*panels)]
            delta = max(delta,max(abs(a-b) for a,b in zip(actual,saved)))
            count += len(panels)
            rebuilt.append(actual)
        for j in (0,1):
            values = [row[5*j:5*j+5] for row in rebuilt]
            stats = report['cells'][k-1][j]
            assert stats['wins']==sum(sum(v)>0 for v in values)
            assert stats['wins_outside']==sum(sum(v)-v[2]>0 for v in values)
            for x,col in zip(stats['means'],zip(*values)):
                assert abs(x-sum(col)/512)<1e-10
    assert delta<1e-10 and count==9216
    result = dict(max_error=delta,panels=count,seconds=time.monotonic()-t)
    print(result)
    (r.OUT/'audit_decompose.json').write_text(json.dumps(result)+'\n')
