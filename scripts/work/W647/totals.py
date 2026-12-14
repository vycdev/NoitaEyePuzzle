"""Count all legal panel shuffles by a left-to-right recurrence.
Only labels at fixed joins need individual identities.
"""
from collections import Counter
import json
import time
from trial import old, OUT, save


def count(m,h):
    free = sorted(set(range(len(m)))-h)
    values = Counter(m[i] for i in free)
    special = sorted({m[j] for i in free for j in (i-1,i+1)
                      if j in h and m[j] in values})
    keep = tuple(values.pop(v) for v in special)
    bins = Counter(values.values())
    shape = tuple(bins[i] for i in range(1,max(bins)+1))
    # Negative previous = individually tracked, positive = remaining multiplicity.
    states = {(shape,keep,0):1}
    peak = 1
    for i in free:
        left = -(special.index(m[i-1])+1) if i-1 in h and m[i-1] in special else 0
        right = -(special.index(m[i+1])+1) if i+1 in h and m[i+1] in special else 0
        nxt = Counter()
        for (u,s,prev),mass in states.items():
            if i-1 in h:
                prev = left
            for j,n in enumerate(s):
                tag = -1-j
                if n and tag not in (prev,right):
                    t = s[:j]+(n-1,)+s[j+1:]
                    nxt[u,t,tag] += mass
            for j,n in enumerate(u):
                k = n-int(prev==j+1)
                if k:
                    v = list(u)
                    v[j] -= 1
                    if j:
                        v[j-1] += 1
                    nxt[tuple(v),s,j] += mass*k
        states = nxt
        peak = max(peak,len(states))
    return sum(states.values()),peak


if __name__ == '__main__':
    start = time.monotonic()
    x,mask,_ = old.load()
    rows = []
    for m,h in zip(x,mask):
        row = count(m,h)
        rows.append(row)
        print(len(rows),row[1],time.monotonic()-start,flush=True)
    save('totals',dict(rows=rows,seconds=time.monotonic()-start))
    if (OUT/'ordinary.json').exists():
        assert [r['size'] for r in json.loads((OUT/'ordinary.json').read_text())['rows']]==[n for n,_ in rows]
