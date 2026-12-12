"""Exact placement counts with unscored boundary cells."""
from collections import Counter
import itertools, json, time, re
from screen import OUT, K, inputs, verse, tags, inject

def layouts(i):
    lines = K.read_text().upper().splitlines()
    q = (10152,11206,11214)[i]-1
    a,b = [re.findall(r"[^\W\d_]+",s) for s in lines[q:q+2]]
    words = a+b
    assert "".join(words)==verse()[i]
    limits = [3 if j==len(a) or words[j-1]=="TOIP" else 2 for j in range(1,len(words))]
    for gaps in itertools.product(*(range(n) for n in limits)):
        line = words[0]+"".join("."*g+w for g,w in zip(gaps,words[1:]))
        yield line.index("NALJASILM"),[j for j,t in enumerate(line) if t!="."]

def H(s,w):
    seen = {}
    return all(seen.setdefault(x,y)==y for x,y in zip(w,s))

def scan(B,i,s):
    t = tags(s)
    counts,passing = Counter(),[]
    forms = list(layouts(i))
    for anchor,idx in forms:
        for k,b in B.items():
            for j in range(len(b)-idx[-1]):
                counts[k,j+anchor]+=1
                w = [b[j+r] for r in idx]
                if H(s,w):
                    passing.append((k,j+anchor,w,inject(t,w)))
    return counts,passing,len(forms)

def pair(X,A,tables,h):
    r = Counter()
    for a in A:
        (k,l),((i,_),(j,_)) = a["bodies"],a["coordinates"]
        for d in range(a["length"]):
            r[k,i+d,l,j+d]+=1
            r[l,j+d,k,i+d]+=1
    c,p,_ = tables[0]
    d,q,_ = tables[h]
    allcount = sum(n*m for (k,i),n in c.items() for (l,j),m in d.items() if k!=l)
    regcount = sum(n*c[k,i]*d[l,j] for (k,i,l,j),n in r.items())
    ans = {"all":[allcount,0,0,0,0],"A":[regcount,0,0,0,0]}
    for k,i,u,good in p:
        for l,j,v,valid in q:
            if k==l:
                continue
            flags = [True,H(X[0]+X[h],u+v),good and valid,inject(tags(X[0])+tags(X[h]),u+v)]
            for a,flag in enumerate(flags,1):
                if flag:
                    ans["all"][a]+=1
                    ans["A"][a]+=r[k,i,l,j]
    return ans

def plants(X,A):
    n = 0
    for h in (1,2):
        for choices in [(0,-1),(-1,0),(-1,-1)]:
            B = {"E1":[81,82]*49,"E2":[82,81]*58+[82]}
            chart = {}
            for k,anchor,i,sel in zip(B,[52,64],[0,h],choices):
                offset,idx = list(layouts(i))[sel]
                for r,t in zip(idx,tags(X[i])):
                    B[k][anchor-offset+r] = chart.setdefault(t,len(chart))
            tables = {i:scan(B,i,X[i]) for i in [0,h]}
            assert pair(X,A,tables,h)["A"][4]>=1
            B["E1"][53] = B["E1"][52]
            assert not any(k=="E1" and j==52 for k,j,_,_ in scan(B,0,X[0])[1])
            n+=1
    return n

def main():
    start = time.monotonic()
    X = verse()
    B,A = inputs()
    ctl = plants(X,A)
    tables = [scan(B,i,s) for i,s in enumerate(X)]
    out = {"plants":ctl,"single":[[n,sum(c.values()),len(p),sum(t[-1] for t in p)] for c,p,n in tables]}
    for h in (1,2):
        out[h] = pair(X,A,tables,h)
    out["seconds"] = time.monotonic()-start
    print(out)
    (OUT/"gaps.json").write_text(json.dumps(out,indent=2)+"\n")
if __name__=="__main__":
    main()
