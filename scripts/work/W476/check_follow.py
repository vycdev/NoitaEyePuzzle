"""Exact orbit diagnostics and secondary tests via sparse distances."""
from collections import Counter
import itertools as it
import json
import math
from time import perf_counter
from replay_frame import OUT,read,matrix,assignments
from follow import DEN


def check_scores(ds,groups,rows,expected):
    def contrast(m,g):
        a,b=g
        return sum(m[i][j] for i,j in b)/len(b)-sum(m[i][j] for i,j in a)/len(a)
    values=[min(contrast(d,g) for d in ds) for g in groups]
    assert max(abs(x-y) for x,y in zip(values,expected["values"])) < 1e-12
    ref=[Counter() for _ in DEN]
    for (a,b,c,side),p in zip(rows,it.permutations(range(9))):
        x=max(values[a],values[b],values[c])
        ref[0][x]+=1
        if side:
            ref[1][x]+=1
            if set(p[:3])=={0,1,2}: ref[2][x]+=1
            if p[-1]==8 and all(p[i+1]==p[i]+1 for i in range(0,8,2)): ref[3][x]+=1
    stats=[]
    for i,dist in enumerate(ref):
        assert sum(dist.values())==DEN[i]
        assert sum(n for x,n in dist.items() if x>=max(values[:3])-1e-12)==expected["counts"][i]
        ordered=sorted(dist,reverse=True)
        end=total=flagged=positive=0
        for x in ordered:
            while end<len(ordered) and ordered[end]>=x-1e-12:
                total+=dist[ordered[end]]
                end+=1
            if total*20<=DEN[i]:
                flagged+=dist[x]
                if x>1e-12: positive+=dist[x]
            assert flagged<=DEN[i]*.05
        stats.append(dict(min_count=sum(n for x,n in dist.items() if x>=ordered[0]-1e-12),
                          flagged=flagged,positive=positive))
    return stats


def cross(b,w):
    def diff(i,j,k,h):
        def freq(u):
            return sum(b[u][t]==k for t in w[u][h])/len(w[u][h])
        return freq(i)-freq(j)
    return [[math.fsum(diff(i,j,k,0)*diff(i,j,k,1) for k in range(83))
             for j in range(9)] for i in range(9)]


def rms(n,m):
    # Compute expected entropy of mixture minus mean entropy, via binomial recurrence.
    def terms(n):
        p=(82/83)**n
        for i in range(n+1):
            yield i/n,p
            p=p*(n-i)/(82*(i+1))
    def h(p):
        return -p*math.log2(p) if p else 0
    return math.sqrt(83*math.fsum(a*b*(h((p+q)/2)-(h(p)+h(q))/2)
                                  for p,a in terms(n) for q,b in terms(m)))


if __name__=="__main__":
    start=perf_counter()
    f,b,w=read()
    groups,rows=assignments(f)
    eye=json.loads((OUT/"follow.json").read_text())["eye"]
    js_matrix=matrix(b,w)
    center=[[[js_matrix[h][i][j]-rms(len(u[h]),len(v[h]))
              for j,v in enumerate(w)] for i,u in enumerate(w)] for h in range(2)]
    out={s:check_scores(ds,groups,rows,eye[s])
         for s,ds in (("js",js_matrix),("cross",[cross(b,w)]),("center",center))}
    out["seconds"]=perf_counter()-start
    print(out)
    (OUT/"check_follow.json").write_text(json.dumps(out,indent=2)+"\n")
