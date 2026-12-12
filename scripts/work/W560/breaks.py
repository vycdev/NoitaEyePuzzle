"""Release word breaks. Count entire pruned subtrees by stars and bars."""
import itertools as it
import json
import math
from collections import Counter
from time import monotonic
from screen import OUT, data, WORDS, forms, spans, code, legal, rng, LENGTHS


def search(b,ps,end,d,t,depth,hits):
    def go(x,cuts):
        left = 6-len(cuts)
        if not left:
            hits.append((ps,end,d,cuts))
            return
        a = b[ps[-left]]
        k = len(x)
        available = len(t)-k
        for n in (range(1,available-left+2) if left>1 else [available]):
            s = len(a)-d-n if end else d+1
            y = x+a[s:s+n]
            if code(y)==code(t[:k+n]):
                go(y,cuts+(n,))
            else:
                depth[7-left]+=math.comb(available-n-1,left-2) if left>1 else 1
    go((),())


def validate(observer=None):
    for case in range(24):
        r = rng('cuts',case)
        t = ''.join(list(forms(WORDS))[case%2])
        ps = list(spans())[case%16]
        end,d = (case//2)%2,12*((case//4)%2)
        # Force a break after the first E, keep TT apart and choose three more.
        cuts = sorted([0,len(t),3,10]+r.sample([i for i in range(1,len(t)) if i not in (3,10)],3))
        lengths = tuple(y-x for x,y in zip(cuts,cuts[1:]))
        values = r.sample([i for i in range(1,80) if i!=66],len(set(t)))
        chart = dict(zip(sorted(set(t)),values))
        b = [[66]+[80+j%2 for j in range(n-1)] for n in LENGTHS]
        for p,i,n in zip(ps,cuts,lengths):
            s = len(b[p])-d-n if end else d+1
            b[p][s:s+n] = [chart[c] for c in t[i:i+n]]
        for bad in (False,True):
            if bad:
                b[p][s+n-1] = 82
            assert all(map(legal,b))
            hits = []
            search(list(map(tuple,b)),ps,end,d,t,Counter(),hits)
            assert ((ps,end,d,lengths) in hits)!=bad
            if observer:
                observer(b,ps,end,d,t,lengths,bad)


if __name__=='__main__':
    start = monotonic()
    validate()
    b = data()
    result = {}
    for words in forms(WORDS):
        t = ''.join(words)
        depths = Counter()
        hits = []
        for ps,end,d in it.product(spans(),[False,True],range(13)):
            search(b,ps,end,d,t,depths,hits)
        full = math.comb(len(t)-1,5)*416
        assert sum(depths.values())+len(hits)==full
        result[words[4]] = dict(total=full,failed_at=depths,hits=hits)
        print(words[4],full,depths,len(hits))
    result['elapsed'] = monotonic()-start
    print(result['elapsed'])
    (OUT/'breaks.json').write_text(json.dumps(result,indent=2)+'\n')
