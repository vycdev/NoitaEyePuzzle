"""Upper envelopes for W516. Only equality conflicts are evaluated."""
from collections import Counter
import itertools, json, time
from screen import OUT, inputs, verse, placements, tags, inject

def hcost(pairs):
    groups = {}
    for r,x in pairs:
        groups.setdefault(r,Counter())[x]+=1
    return sum(sum(c.values())-max(c.values()) for c in groups.values())

def window_table(B,text):
    t = tags(text)
    for k,b in B.items():
        for j in range(len(b)-len(t)+1):
            w = b[j:j+len(t)]
            yield (k,j), (w,inject(t,w),hcost(zip(w,text)))

def shortest(B,s,rule):
    # H and parity compatibility both restrict to substrings.
    def missing(n):
        for j in range(len(s)-n+1):
            v = s[j:j+n]
            if not any(par if rule=="par" else c==0 for _,(_,par,c) in window_table(B,v)):
                return [j,v]
    lo,hi = 0,len(s)+1
    while lo+1<hi:
        mid = (lo+hi)//2
        if missing(mid):
            hi = mid
        else:
            lo = mid
    if hi<=len(s):
        return missing(hi)

def audit():
    n = 0
    for m in range(1,7):
        words = list(itertools.product(range(2),repeat=m))
        for w,t in itertools.product(words,repeat=2):
            conflicts = [(1<<i)|(1<<j) for i in range(m) for j in range(i)
                         if w[i]==w[j] and t[i]!=t[j]]
            brute = min(bin(d).count("1") for d in range(1<<m)
                        if all(d&e for e in conflicts))
            assert brute==hcost(zip(w,t))
            n+=1
    return n

def main():
    start = time.monotonic()
    out = {"exhaustive":audit()}
    B,A = inputs()
    X = verse()
    menu = list(placements(A,X))
    tables = [dict(window_table(B,s)) for s in X]
    out["single"] = []
    for s,table in zip(X,tables):
        t = tags(s)
        w = [t.index(a) for a in t]
        assert inject(t,w) and hcost(zip(w,s))==0
        w[1] = w[0]
        assert not inject(t,w) and hcost(zip(w,s))==1
        out["single"].append(dict(windows=len(table),par=sum(v[1] for v in table.values()),
            H=Counter(v[2] for v in table.values()),short_par=shortest(B,s,"par"),
            short_H=shortest(B,s,"H")))
    for h in (1,2):
        text = X[0]+X[h]
        t = tags(X[0])+tags(X[h])
        # Each pair can be registered multiple times at overlapping atlas spans.
        counts = Counter(p[1:5] for p in menu if p[0]==h)
        hist = {k:Counter() for k in ("all","atlas","independent","atlas_independent")}
        parity = Counter()
        for (k,i),(w,ok,c) in tables[0].items():
            for (l,j),(z,valid,d) in tables[h].items():
                if k==l:
                    continue
                q = hcost(zip(w+z,text))
                assert q>=c+d
                hist["all"][q]+=1
                hist["independent"][c+d]+=1
                m = counts[k,i,l,j]
                if m:
                    hist["atlas"][q]+=m
                    hist["atlas_independent"][c+d]+=m
                if ok and valid:
                    parity["independent"]+=1
                    if inject(t,w+z):
                        parity["shared"]+=1
        out[h] = dict(hist=hist,parity=dict({"shared":0,"independent":0},**parity))
    out["seconds"] = time.monotonic()-start
    (OUT/"anywhere.json").write_text(json.dumps(out,indent=2)+"\n")
    print(out)
if __name__=="__main__":
    main()
