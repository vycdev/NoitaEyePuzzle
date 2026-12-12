"""Orthogonal audit of W516 H counts, substring minima and atlas vetoes."""
from replay import OUT,rebuild,WORDS,arrangements,code,matrix
from collections import Counter
from itertools import combinations
from functools import lru_cache
import time, json, csv
from pathlib import Path

@lru_cache(None)
def erase(group):
    # Enumerate retained subsets per glyph in descending size.
    if len(group)<=1:
        return 0
    return next(len(group)-n for n in range(len(group),0,-1)
                if any(len(set(c))==1 for c in combinations(group,n)))

def groups(w,s):
    g = {}
    for a,b in zip(w,s):
        g[a] = g.get(a,"")+b
    return g

def shortest(B,s):
    found = {}
    t = code(s)
    for n in range(1,len(s)+1):
        windows = [v[j:j+n] for v in B.values() for j in range(len(v)-n+1)]
        shapes = set(matrix(w) for w in windows)
        # Collision pairs suffice for H, ignoring glyph names.
        tests = {tuple((i,w.index(x)) for i,x in enumerate(w) if w.index(x)!=i) for w in windows}
        for j in range(len(s)-n+1):
            if "short_par" not in found and matrix(t[j:j+n]) not in shapes:
                found["short_par"] = [j,s[j:j+n]]
            if "short_H" not in found and not any(all(s[j+i]==s[j+k] for i,k in test)
                                                 for test in tests):
                found["short_H"] = [j,s[j:j+n]]
        if len(found)==2:
            break
    return found

def main():
    start = time.monotonic()
    report = json.loads((OUT/"anywhere.json").read_text())
    B = rebuild()
    A = json.loads(Path("results/eye_passage_context_atlas_20261029/ATLAS.json").read_text())["rows"]
    m = list(arrangements(A,B))
    # Verify the explicit contradiction file including its tags, and prove
    # every second leg contradicts the registered equality relation.
    with (OUT/"contradictions.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows)==len(m)
    for row,(h,k,x,l,v,p,flip,d,inside) in zip(rows,m):
        assert (int(row["variant"]),row["pair"],int(row["flip"]),int(row["offset"]))==(h,p,flip,d)
        i,j = int(row["clock1"]),int(row["clock2"])
        assert (row["panel1"],row["panel2"])==(k,l)
        assert i-x==j-v-12 in range(9)
        assert code(WORDS[0])[i-x]==code(WORDS[h])[j-v]
        assert int(row["rank1"])==B[k][i]!=B[l][j]==int(row["rank2"])
        atlas = next(r for r in A if r["id"]==p)
        a,b = atlas["coordinates"][1-flip]
        t = code(WORDS[h])
        assert any((t[u]==t[w])!=(atlas["core_signature"][v+u-a]==atlas["core_signature"][v+w-a])
                   for u,w in combinations([q for q in range(len(t)) if a<=v+q<b],2))
    tables = []
    for s,record in zip(WORDS,report["single"]):
        best = shortest(B,s)
        assert all(record[key]==best.get(key) for key in ["short_par","short_H"])
        table = []
        for k,w in B.items():
            for e in range(len(s),len(w)+1):
                y = w[e-len(s):e]
                g = groups(y,s)
                table.append((k,e-len(s),g,sum(erase(x) for x in g.values()),matrix(y)==matrix(code(s))))
        assert Counter(str(t[3]) for t in table)==record["H"]
        assert sum(t[4] for t in table)==record["par"]==0
        tables.append(table)
    for h in (1,2):
        check = {k:Counter() for k in report[str(h)]["hist"]}
        regs = Counter(p[1:5] for p in m if p[0]==h)
        for k,i,g,c,_ in tables[0]:
            for l,j,f,d,_ in tables[h]:
                if k==l:
                    continue
                total = c+d+sum(erase(g[r]+f[r])-erase(g[r])-erase(f[r]) for r in g.keys()&f.keys())
                n = regs[k,i,l,j]
                check["all"][str(total)]+=1
                check["independent"][str(c+d)]+=1
                if n:
                    check["atlas"][str(total)]+=n
                    check["atlas_independent"][str(c+d)]+=n
        assert check==report[str(h)]["hist"]
    result = dict(confirmed=len(rows),seconds=time.monotonic()-start)
    (OUT/"check_anywhere.json").write_text(json.dumps(result)+"\n")
    print(result)
if __name__=="__main__":
    main()
