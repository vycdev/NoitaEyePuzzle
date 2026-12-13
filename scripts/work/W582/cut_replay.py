"""Verify every terminal inequality via integer symmetric elimination."""
from audit import *
import csv


def positive(a):
    # Leading principal minors via fraction-free symmetric Bareiss.
    prev = 1
    n = len(a)
    for k in range(n):
        diag = a[k][k]
        assert diag>0
        column = a[k]
        for j in range(k+1,n):
            target = a[j]
            off = column[j]
            for i in range(j,n):
                target[i] = (target[i]*diag-off*column[i])//prev
        prev = diag


def verify(key,record,edges):
    text = (OUT/(key+".txt")).read_text()
    assert hashlib.sha256(text.encode()).hexdigest()==record["sha"]
    lines = iter(text.splitlines())
    side = record["partition"]
    observed = sum(side[a]=="1" and side[b]=="0" for a,b in edges)
    assert record["total"]==len(edges) and record["optimal"]==observed
    scale = 10**6

    def prove(mapping,n):
        tag,*items = map(int,next(lines).split())
        if tag==-2:
            i,j = items
            assert 0<=i<j<n
            count = 0
            for sign in [1,-1]:
                new = {}
                for x,(k,s) in mapping.items():
                    if k==j: new[x] = (i,s*sign)
                    elif k==n-1: new[x] = (j,s)
                    else: new[x] = (k,s)
                count += prove(new,n-1)
            return count
        assert tag==len(items)==n
        # Independently build the folded quadratic form from original edges.
        # 8 * value = sum 2*(ref+s_i)*(ref-s_j) in signs.
        matrix = [[0]*n for _ in range(n)]
        for t,v in enumerate(items):
            matrix[t][t]=v
        for x,y in edges:
            i,p = mapping[x]
            j,q = mapping[y]
            for a,b,factor in [(0,i,p),(0,j,-q),(i,j,-p*q)]:
                matrix[a][b]-=factor*scale
                matrix[b][a]-=factor*scale
        assert sum(items)+2*scale*len(edges)<8*scale*(observed+1)
        positive(matrix)
        return 1
    assert prove({x:(x+1,1) for x in range(83)},84)==record["branches"]+1
    assert next(lines,None) is None


def main():
    start = time.perf_counter()
    rows = {}
    with open("data/derived/trigrams.csv") as f:
        for x in csv.DictReader(f):
            rows.setdefault(x["message"],[]).append(int(x["value"]))
    records = json.loads((OUT/"cut.json").read_text())
    for s in [0,1]:
        pairs = [(r[j],r[j+1]) for r in rows.values() for j in range(2+s,len(r)-1,2)]
        for label,edges in [("cells",pairs),("types",sorted(set(pairs)))]:
            key = label+str(s)
            verify(key,records[key],edges)
            print(key,time.perf_counter()-start)
    (OUT/"cut_replay.json").write_text(json.dumps(dict(
        leaves=sum(1+v["branches"] for k,v in records.items() if k.startswith(("cells","types"))),
        seconds=time.perf_counter()-start))+"\n")


if __name__=="__main__":
    main()
