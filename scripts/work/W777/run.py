"""Generate exact input packets in memory. Persist counts and ranks only."""
import json
import struct
import subprocess
import sys
import time
from fractions import Fraction
from collections import Counter
import model as m


def labels(tag,n,fixed=m.FIXED):
    rr=m.rng(tag,"labels")
    free=sorted(set(m.I)-fixed)
    v=m.I.copy()
    for _ in range(n):
        tmp=free.copy()
        rr.shuffle(tmp)
        for i,j in zip(free,tmp):
            v[i]=j
        yield bytes(v)


def roots(tag,n):
    rr=m.rng(tag,"states")
    return [rr.randrange(1,m.P) for _ in range(n)]


def batch():
    for i in range(8):
        tag="body"+str(i)
        pi=m.rng(tag).sample(m.I,83)
        yield tag, [[r[0]]+[pi[x] for x in r[1:]] for r in m.W.EYES],m.BASE,9999
    for i in range(8):
        tag="deck"+str(i)
        pi=m.rng(tag).sample(range(74),74)+list(range(74,83))
        yield tag,m.W.EYES,[[B[j] for j in pi] for B in m.BASE],9999
    for i in range(99):
        tag="n3-"+str(i)
        rows=m.W.n3_packet(m.rng(tag))
        for r,v in zip(rows,m.TAIL):
            r[0]=v
        yield tag,rows,m.BASE,199


def plan(tag,lang,activity,i):
    feasible=[j for j,(_,_,S,_) in enumerate(m.CELLS)
              if m.banks(tuple(S),len(m.W.TEXT[lang][1])).total]
    return feasible[i%len(feasible)]


def plants(n=64,prefix="main",version="P"):
    for lang in ["EN","FI"]:
        for act in [.5,1.]:
            for i in range(n):
                base=f"{prefix}-{lang}-{int(100*act)}-{i}"
                j=plan(base,lang,act,i)
                for tag,rows,active,draws in m.pair(base,lang,act,j,version):
                    yield tag,rows,[lang,int(100*act),i,j,tag[-1],active,draws]


def rowbytes(rows,B):
    assert len(rows)==9 and all(51<=len(row) for row in rows)
    return b"".join(bytes(r[:51]) for r in rows)+bytes(B[0]+B[1])


class Screen:
    def __init__(self):
        self.p=subprocess.Popen([str(m.TMP/"screen")],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
        self.p.stdin.write(b"".join(bytes(S) for _,_,S,f in m.CELLS if f==1))

    def run(self,tag,rows,B,n):
        self.p.stdin.write(struct.pack("<I",n)+rowbytes(rows,B))
        self.p.stdin.write(b"".join(labels(tag,n)))
        self.p.stdin.write(struct.pack(f"<{n}I",*roots(tag,n)))
        self.p.stdin.flush()
        out=json.loads(self.p.stdout.readline())
        ge=[out[k][0] for k in ("L","R")]
        assert ge==[min(c[j] for c in out["cells"]) for j in (4,6)]
        out.update(draws=n,hit=int((1+max(ge))*100 <= n+1))
        return out

    def close(self):
        self.p.stdin.close()
        assert self.p.wait()==0


def brief(o):
    v=max(Fraction(*c[:2]) for c in o["cells"])
    return [o["draws"],*o["n"],v.numerator,v.denominator,o["L"][0],o["R"][0],o["hit"]]


FIELDS=["draws","n1","n3","num","den","ge_L","ge_R","hit"]


def main(step):
    tic=time.monotonic()
    assert m.check_input()==json.loads((m.OUT/"checks.json").read_text())["files"]
    x=Screen()
    if step=="power":
        records=[]
        hits=Counter()
        for tag,rows,meta in plants():
            o=x.run(tag,rows,m.BASE,199)
            l,a,i,j,arm,active,draws=meta
            z=o["cells"][j]
            records.append([tag]+meta+brief(o)+z)
            hits[l,a,arm]+=o["hit"]
            if arm=="U" and (i+1)%16==0:
                print(tag,round(time.monotonic()-tic,2),dict(hits),flush=True)
        m.table("power.tsv",["tag","lang","act","i","cell","arm","active","redraws"]+FIELDS+
                ["given_num","given_den","given_rank","L","Lmax","R","Rmax"],records)
        print("powered",all(hits[l,a,"T"]>=48 and hits[l,a,"U"]<=3 for l in ("EN","FI") for a in (50,100)))
    elif step=="controls":
        assert (m.OUT/"power.tsv").exists()
        records=[]
        for tag,rows,B,n in batch():
            o=x.run(tag,rows,B,n)
            records.append([tag]+brief(o))
            if n>199:
                print(tag,brief(o),round(time.monotonic()-tic,2),flush=True)
        m.table("batch.tsv",["tag"]+FIELDS,records)
    elif step=="eyes":
        for name,total in [("batch.tsv",115),("power.tsv",512),("forks.tsv",144)]:
            assert len((m.OUT/name).read_text().splitlines())==total+1
        o=x.run("eyes",m.W.EYES,m.BASE,9999)
        print(o)
        m.dump("eyes.json",dict(o,labels=[v[0] for v in m.CELLS]))
    else:
        raise ValueError(step)
    x.close()
    print(step,"elapsed",round(time.monotonic()-tic,3))


if __name__=="__main__":
    main(sys.argv[1])
