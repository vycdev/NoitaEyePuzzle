"""Verify tightness by explicit subset joins at one below each claimed minimum."""
from collections import Counter,defaultdict
from itertools import combinations,product
from replay import rebuild,OUT,WORDS
from pathlib import Path
import json,time

def read(B,h,mode):
    cuts = [(13,20,27),(6,12,22,28,34),(6,12,22,26,28,33)][h]
    limits = [(2,3,2),(2,2,3,2,2),(2,2,3,3,2,2)][h]
    for num,delta in enumerate(product(*(range(n) for n in limits))):
        if mode=="bare" and num:
            break
        pos = [i+sum(d for d,c in zip(delta,cuts) if c<=i) for i in range(len(WORDS[h]))]
        for k,b in B.items():
            for j in range(len(b)-pos[-1]):
                ranks = {}
                for offset,x in zip(pos,WORDS[h]):
                    ranks[x] = ranks.get(x,0)|(1<<b[j+offset])
                yield (num,k,j,j+pos[12 if h else 0]),ranks,max(bin(v).count("1") for v in ranks.values())

def cost(a,c):
    return max(bin(a.get(x,0)|c.get(x,0)).count("1") for x in a.keys()|c.keys())

def bits(v):
    while v:
        yield v&-v
        v &= v-1

def no_lower(left,right,b,h):
    # Every feasible pair at bound b must share a subset of size |L|+|R|-b
    # in the chosen letter. Index by these exact subsets of left ranks.
    first = "A" if h==1 else "I"
    X,Y = defaultdict(list),defaultdict(list)
    for table,d in [(left,X),(right,Y)]:
        for (_,panel,_,_),g,local in table:
            if local<=b:
                v = tuple(bits(g[first]))
                d[len(v)].append((panel,g,v))
    for n,ll in X.items():
        for m,rr in Y.items():
            need = max(0,n+m-b)
            by_subset = defaultdict(list)
            for k,g,u in ll:
                for q in combinations(u,need):
                    by_subset[q].append((k,g))
            for l,f,v in rr:
                for q in combinations(v,need):
                    for k,g in by_subset.get(q,()):
                        if k!=l:
                            assert any(bin(g[x]|f[x]).count("1")>b for x in g if x in f)

def main():
    start = time.monotonic()
    report = json.loads((OUT/"capacity.json").read_text())
    A = json.loads(Path("results/eye_passage_context_atlas_20261029/ATLAS.json").read_text())["rows"]
    B = rebuild()
    checked = 0
    for mode in ("bare","gaps"):
        left = list(read(B,0,mode))
        for h in [1,2]:
            right = list(read(B,h,mode))
            by_anchor = defaultdict(list)
            for idx,g,n in right:
                by_anchor[idx[1],idx[3]].append((g,n))
            for i,table in [(0,left),(h,right)]:
                assert Counter(str(t[2]) for t in table)==report[mode]["local"][i]
            for label in ["atlas","all"]:
                settings = report[mode][label+str(h)]
                independent,shared = [settings[t][0] for t in ["independent","shared"]]
                if label=="atlas":
                    low,low_shared = 100,100
                    for (_,k,j,x),g,n in left:
                        for row in A:
                            if k not in row["bodies"]:
                                continue
                            i = row["bodies"].index(k)
                            u,v = row["coordinates"][i]
                            if u<=x<v:
                                l = row["bodies"][1-i]
                                y = row["coordinates"][1-i][0]+x-u
                                for f,m in by_anchor[l,y]:
                                    low = min(low,max(n,m))
                                    low_shared = min(low_shared,cost(g,f))
                    assert (low,low_shared)==(independent,shared)
                else:
                    assert max(min(z[2] for z in left),min(z[2] for z in right))==independent
                    no_lower(left,right,shared-1,h)
                for typ,(threshold,x,y) in settings.items():
                    assert x[1]!=y[1]
                    if label=="atlas":
                        assert any(set(r["bodies"])=={x[1],y[1]} and
                                   len({p[3]-r["coordinates"][r["bodies"].index(p[1])][0]
                                        for p in (x,y)})==1 and
                                   x[3] in range(*r["coordinates"][r["bodies"].index(x[1])])
                                   for r in A)
                    _,g,a = next(z for z in left if z[0]==tuple(x))
                    _,f,b = next(z for z in right if z[0]==tuple(y))
                    assert threshold==(cost(g,f) if typ=="shared" else max(a,b))
                    checked+=1
            del right,by_anchor
    out = dict(bounds=checked,seconds=time.monotonic()-start)
    print(out)
    (OUT/"check_capacity.json").write_text(json.dumps(out)+"\n")
if __name__=="__main__":
    main()
