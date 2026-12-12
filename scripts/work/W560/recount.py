"""CSV-only directed replay via shared-position indices and canonical codes."""
import itertools as it
import json
import time
from functools import lru_cache
from collections import Counter, defaultdict
from replay import OUT, W, read


def norm(seq):
    return [seq.index(c) for c in seq]


@lru_cache(None)
def index(w,shared,forward):
    table = defaultdict(list)
    for p,b in wire.items():
        for i in range(len(b)-len(w)+1):
            for d in ((1,) if forward else (1,-1)):
                x = b[i:i+len(w)][::d]
                kept = [v for u,v in zip(w,x) if u!='.']
                if norm(w.replace('.',''))!=norm(kept):
                    continue
                table[tuple(x[j] for j in shared)].append((p,i,d,kept))
    return table


def recount(words,forward=False):
    # Choose the next word using plaintext overlap alone.
    plan = []
    t = ''
    remaining = [0,2,4,1,3,5]
    while remaining:
        j = max(remaining,key=lambda i:len(set(t)&set(words[i])))
        remaining.remove(j)
        w = words[j]
        shared = tuple(i for i,c in enumerate(w) if c in t)
        loc = [t.index(w[i]) for i in shared]
        t += w.replace('.','')
        plan.append((j,loc,index(w,shared,forward),norm(t)))
    result = Counter()
    signs = ['']*6
    def visit(k,used,x):
        if k==6:
            result[''.join(signs)]+=1
            return
        j,loc,table,pattern = plan[k]
        for p,i,d,y in table.get(tuple(x[h] for h in loc),()):
            if p in used or norm(x+y)!=pattern:
                continue
            signs[j] = '+' if d==1 else '-'
            visit(k+1,used+[p],x+y)
    visit(0,[],[])
    return result


def verify(ws,rows):
    x = []
    for w,(p,s,sign) in zip(ws,rows):
        b = list(wire.values())[p]
        x.extend(b[s-1:s-1+len(w)][::1 if sign=='+' else -1])
    t = ''.join(ws)
    assert len(set(r[0] for r in rows))==6
    for i,j in it.combinations(range(len(t)),2):
        if '.' not in (t[i],t[j]):
            assert (t[i]==t[j])==(x[i]==x[j])


if __name__=='__main__':
    start = time.monotonic()
    wire = read()
    assert list(wire)=='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
    results = json.loads((OUT/'sensitivity.json').read_text())
    for form in ('AL','ALl'):
        total = 0
        for key,row in results[form].items():
            ws = W.copy()
            ws[4] = form
            if key!='intact':
                w,k = key[:-1].split('[')
                i = int(k)
                ws[ws.index(w)] = w[:i]+'.'+w[i+1:]
            counts = recount(ws)
            assert counts==row['counts'],(key,counts,row)
            for witness in row['witnesses'].values():
                verify(ws,witness)
            total += sum(counts.values())
        print(form,total,flush=True)
    print('OK',time.monotonic()-start)
