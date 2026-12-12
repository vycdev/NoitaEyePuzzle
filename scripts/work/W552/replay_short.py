"""Sliding double counts and a max-plus polynomial via packed integers."""
import json
import time
from test_screen import LANG, OUT
from screen import book


def check(word):
    # Polynomial in cost. Each coefficient is a bitset of achievable
    # numbers of signs (transposed here, cost strides separate sign counts).
    costs = []
    for x in set(word):
        f = word.count(x)
        low = 1+(x+x in word)
        got = f+8*word[:2].count(x)
        costs.append((low,[max(0,p-got) for p in (0,31,62,92,123)[low:min(f,5)]]))
    need = 61-sum(k for k,_ in costs)
    if need>33:
        return False
    # Even splitting bundles optimistically into independent increments
    # must leave 910 units for the cheapest required subset.
    steps = sorted(b-a for k,c in costs for a,b in zip([0]+c,c))
    if len(steps)<need or sum(steps[:need])>910:
        return False
    poly = 1
    for _,c in costs:
        prev = poly
        for j,cost in enumerate(c,1):
            poly |= prev<<(j*4096+cost)
    return bool((poly>>(4096*need))&((1<<911)-1))


def replay(text,visit=None):
    prefixes = set(zip(text[:-97],text[1:-96]))
    pairs = len(prefixes)*(len(text)-100)
    indexes = {}
    high = seen = passed = 0
    first = []
    for i in range(2,len(text)):
        indexes[text[i]] = i
        if text[i]==text[i-1]:
            indexes[text[i]*2] = i-1
        if i<100:
            continue
        n = sum(t>=i-98 for t in indexes.values())
        high = max(high,n)
        if n<26:
            continue
        suffix = text[i-98:i+1]
        seen += len(prefixes)
        for x,y in sorted(prefixes):
            gain_y = y not in suffix or (y==suffix[0] and y*2 not in suffix)
            gain_x = (x!=y and x not in suffix) or (x==y and y*2 not in suffix and y!=suffix[0])
            if n+gain_y+gain_x>=28 and check(x+y+suffix):
                if visit is not None:
                    visit(x+y+suffix)
                passed += 1
                if passed<=2:
                    first.append([x+y,i-100])
    return dict(pairs=pairs,suffix_max=high,examined=seen,survivors=passed,first=first)


def main():
    start = time.perf_counter()
    out = {}
    for lang in LANG:
        out[lang] = []
        for i,t in enumerate(book(lang)[0],1):
            row = replay(t)
            out[lang].append(row)
            if row['survivors']:
                print(lang,i,row['survivors'],flush=True)
    out['seconds'] = time.perf_counter()-start
    print(out["seconds"])
    (OUT/'short_replay.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
