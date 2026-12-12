"""Check W2 packet feasibility after E1, without constructing a key."""
from collections import Counter
import json
import time
from test_screen import LANG, OUT, eye
from screen import book

T,N = 1027,101


def possible(word):
    # At sign k>=2 the pooled count must exceed 3081*(k-1)/101.
    # All other bodies already contribute this same prefix.
    freq = Counter(word)
    free = {x:1+int(x+x in word) for x in freq}
    need = 61-sum(free.values())
    if need>33:
        return False
    rem = T-N-16
    freq.update(word[:2]*8)
    costs = [0]+[T]*need
    for x,f in Counter(word).items():
        extra = []
        for s in range(free[x]+1,min(5,f)+1):
            extra.append(max(0,(s-1)*3*T//N+1-freq[x]))
        for j in range(need,0,-1):
            for i,y in enumerate(extra[:j],1):
                costs[j] = min(costs[j],y+costs[j-i])
    return costs[need]<=rem


def scan(text):
    prefixes = sorted({text[i:i+2] for i in range(len(text)-97)})
    n = len(text)-100
    saved = []
    examined = 0
    high = 0
    for i in range(n):
        suffix = text[i+2:i+101]
        m = len(set(suffix))
        h = sum(x+x in suffix for x in set(suffix))
        high = max(high,m+h)
        if m+h<26:
            continue
        for p in prefixes:
            examined += 1
            if possible(p+suffix):
                saved.append([p,i])
    return dict(pairs=n*len(prefixes),suffix_max=high,examined=examined,
                survivors=len(saved),first=saved[:2])


def main():
    start = time.perf_counter()
    out = {}
    assert len(set(eye()[3]))==61
    for lang in LANG:
        rows = out[lang] = list(map(scan,book(lang)[0]))
        for block in (rows[:30],rows[30:]):
            print(lang,max(r['suffix_max'] for r in block),
                  [sum(r[k] for r in block) for k in ('pairs','examined','survivors')],flush=True)
    out['seconds'] = time.perf_counter()-start
    (OUT/'short.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
