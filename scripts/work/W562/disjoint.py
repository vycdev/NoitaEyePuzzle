"""Small Python-only proof for arbitrary numbers of disjoint signs."""
import json,time
from collections import defaultdict
from itertools import combinations
from replay import read,strings
from screen import OUT

def solve(w):
    # For each possible conflict (rank, letter), find all incompatible windows.
    rows = []
    local = []
    for i in range(4):
        seq = []
        all_count = two = strict = 0
        for b in (0,1):
            s = strings(b)[i]
            for p,v in enumerate(w):
                for j in range(len(v)-len(s)+1):
                    all_count+=1
                    x = v[j:j+len(s)]
                    if all(len({r for c,r in zip(s,x) if c==a})<=2 for a in set(s)):
                        two+=1
                    if all((t==u)==(a==z) for (a,t),(z,u) in combinations(zip(x,[(c,s[:h].count(c)%2) for h,c in enumerate(s)]),2)):
                        strict+=1
                    if any(c!=s[x.index(r)] for c,r in zip(s,x)):
                        continue
                    seq.append((p,j,b,set(zip(x,s))))
        rows.append(seq)
        local.append([all_count,two,strict,len(seq)])
    links = {}
    for q in range(1,4):
        panel = defaultdict(int)
        has = defaultdict(int)
        both = defaultdict(int)
        for j,(p,_,_,pairs) in enumerate(rows[q]):
            panel[p]|=1<<j
            for r,c in pairs:
                has[r]|=1<<j
                both[r,c]|=1<<j
        for i in range(q):
            a = []
            for p,_,_,pairs in rows[i]:
                no = panel[p]
                for r,c in pairs:
                    no |= has[r]^both[r,c]
                a.append(((1<<len(rows[q]))-1)&~no)
            links[i,q] = a
    def extend(ids,allowed):
        i = ids[0]
        if len(ids)==1:
            return bin(allowed[i]).count('1')
        n = 0
        bits = allowed[i]
        while bits:
            j = (bits&-bits).bit_length()-1
            bits ^= 1<<j
            rem = {q:allowed[q]&links[i,q][j] for q in ids[1:]}
            if all(rem.values()):
                n+=extend(ids[1:],rem)
        return n
    counts = {}
    for k in range(1,5):
        for ids in combinations(range(4),k):
            counts[''.join(map(str,ids))]=extend(ids,{i:(1<<len(rows[i]))-1 for i in ids})
    return dict(local=local,counts=counts)

if __name__=='__main__':
    tic = time.monotonic()
    report = solve(read())
    report['seconds'] = time.monotonic()-tic
    print(report)
    (OUT/'disjoint.json').write_text(json.dumps(report)+'\n')
