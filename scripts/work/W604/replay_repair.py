"""Independent lower-bound replay using order-only relaxed matching
followed by literal subsequence tables (stack recognizer)."""
import json
from itertools import permutations,combinations
from common import OUT,eyes
from repair import brute

rows,_=eyes()
claim=json.loads((OUT/'repair.json').read_text())
limit=claim['best']
pairs=[]
for a,b in permutations(range(83),2):
    losses=mask=0
    for j,r in enumerate(rows):
        # Greedily pair each closing with any still unmatched opening.
        # Allows empties and ignores the other type, giving a lower bound.
        free=0
        for x in r:
            if x==a: free+=1
            if x==b:
                if free:
                    free-=1
                    mask|=1<<j
                else: losses+=1
        losses+=free
    if bin(mask).count('1')>=3: pairs.append((a,b,losses,mask))

def minimum(marks):
    menu=[]
    for r in rows:
        toks=[(i,marks.index(x)) for i,x in enumerate(r) if x in marks]
        opts=brute(toks)
        menu.append([(s,len(toks)-len(v)) for s,v in opts.items() if s])
    def search(j,left,right,nested,spent):
        if spent>limit or min(left,right)+9-j<3:return limit+1
        if j==9: return spent if nested else limit+1
        return min((search(j+1,left+bool(s&1),right+bool(s&2),nested or s&4,spent+loss)
                    for s,loss in menu[j]),default=limit+1)
    return search(0,0,0,False,0)

hits=[]
tested=0
for (a,b,u,m),(c,d,v,n) in combinations(pairs,2):
    if u+v>limit or (m|n)!=511 or not m&n or len({a,b,c,d})!=4: continue
    tested+=1
    cost=minimum((a,b,c,d))
    assert cost>=limit
    if cost==limit: hits.append([a,b,c,d])
assert hits==[h['marks'] for h in claim['witnesses']]
print(len(pairs),tested,len(hits))
(OUT/'replay_repair.json').write_text(json.dumps(dict(pairs=len(pairs),checked=tested,hits=hits))+'\n')
