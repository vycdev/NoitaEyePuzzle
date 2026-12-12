"""CSV-only direct proof via PLEASE and TAKE. Do not rely on bit masks."""
import itertools as it
import json
from time import monotonic
from replay import read, OUT


def ok(t,x,strict):
    for i,a in enumerate(t):
        for j in range(i):
            if a==t[j] and x[i]!=x[j]:
                return False
            if strict and a!=t[j] and x[i]==x[j]:
                return False
    return True


def candidates(w):
    for p,x in b.items():
        for i in range(len(x)-len(w)+1):
            yield p,i+1,x[i:i+len(w)]


def extend(base,w,strict):
    for p,i,x in candidates(w):
        if p in [r[0] for r in base]:
            continue
        if ok(''.join(r[3] for r in base)+w,sum((r[2] for r in base),[])+x,strict):
            yield base+[(p,i,x,w)]


if __name__=='__main__':
    start = monotonic()
    b = read()
    result = json.loads((OUT/'free.json').read_text())
    for strict in (True,False):
        pairs = [z for r in extend([],'PLEASE',strict) for z in extend(r,'TAKE',strict)]
        print(strict,pairs)
        for form in ('ALl','AL'):
            counts = result[('strict ' if strict else 'equal ')+form]['counts']
            assert len(pairs)==counts['PLEASE TAKE']
            for w in ('JUST','US',form,'HOME'):
                n = sum(1 for z in pairs for _ in extend(z,w,strict))
                key = 'PLEASE JUST TAKE' if w=='JUST' else 'PLEASE TAKE '+w
                print(key,n)
                assert n==counts[key]
            assert not counts['PLEASE JUST TAKE'] or not counts['PLEASE TAKE '+form]
            assert counts['PLEASE JUST TAKE US '+form+' HOME']==0
    print('OK',monotonic()-start)
