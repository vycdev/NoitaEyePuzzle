"""Recompute all pooled text scores using typed tokens and pair sets."""
from collections import Counter,defaultdict
from itertools import groupby,product,combinations
from time import perf_counter
import json
from list_test import OUT,words,NOUNS
from replay import raw
from signs import other,pairs
from unpack import index,indexed


def typed(o,b,w):
    out = []
    for r,prep in enumerate(('IN','IN','ON','UNDER')):
        fields = [('ordinal',r)]
        if o==1:
            fields+=list('ONE')
        if o==2:
            fields.append(('word','ONE'))
        for bit,word in [((0,0,1,2)[r],prep),(3,'THE'),(4+r,w[r])]:
            fields.extend([('word',bit)] if b&(1<<bit) else list(word))
        out.append([(c,i%2) for c,g in groupby(fields) for i,_ in enumerate(g)])
    return out


def evaluate(b,t):
    result = []
    for r,line in enumerate(t):
        k = len(line) if b&(16<<r) else len(line)-len(NOUNS[r])
        rest = line[:k]+sum([v for j,v in enumerate(t) if j!=r],[])
        result.append(sum(c in rest for c in line[k:]))
    return result


def main():
    start = perf_counter()
    p = raw()
    idx = index(p)
    lookup = defaultdict(Counter)
    n = 0
    for o,b in product(range(3),range(256)):
        t,marks = other(o,b,range(4))
        for cells in indexed(p,idx,list(map(len,t)),marks,0):
            x = [p[j][i] for j,a,z in cells for i in range(a,z)]
            lookup[o,b][tuple(pairs(x))]+=1
            n+=1
    assert n==1264
    stats = [Counter(),Counter()]
    for i in range(-1,999):
        w = NOUNS if i<0 else words(i)
        hits,peak = 0,0
        for (o,b),table in lookup.items():
            t = typed(o,b,w)
            count = table[tuple(pairs(sum(t,[])))]
            if count:
                hits+=count
                peak = max(peak,sum(evaluate(b,t)))
        if i<0:
            assert (hits,peak)==(38,0)
        else:
            stats[0][str(hits)]+=1
            stats[1][str(peak)]+=1
    result = json.loads((OUT/'specificity.json').read_text())
    for k in (0,1):
        assert stats[k]==result['null']['text'][k]['hist']
    receipt = dict(seconds=perf_counter()-start,anchors=n,templates=len(lookup),replicates=999)
    print(receipt)
    (OUT/'check_text.json').write_text(json.dumps(receipt)+'\n')

if __name__=='__main__':
    main()
