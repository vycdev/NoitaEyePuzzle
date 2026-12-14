"""Recompute the target by lag transport, audit all receipts and enforce local budgets."""
from collections import Counter
import csv
from fractions import Fraction
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import sys
import orbit as census
import model as m
from conditional import forced


def records(name):
    with (m.OUT/(name+".tsv")).open() as f:
        return list(csv.DictReader(f,delimiter="\t"))


def obj(name):
    return json.loads((m.OUT/(name+".json")).read_text())


def transport(rows):
    # For t < u, test g_u == (B S B^-1)^(u-t)(g_t) directly.
    result=[]
    distinct=set()
    for _,b,S,f in m.CELLS:
        B=m.BASE[b]
        tr=tuple(B[S[B.index(g)]] for g in m.I)
        distinct.add((tr,f))
        freqs=[]
        for c in range(f,f+48):
            freqs.append(Counter(k[-1] for k in {tuple(r[f:c+1]) for r in rows}))
        num=den=0
        for t,early in enumerate(freqs):
            dest={g:g for g in early}
            for late in freqs[t+1:]:
                den+=sum(early.values())*sum(late.values())
                for g,n in early.items():
                    dest[g]=tr[dest[g]]
                    num+=n*late[dest[g]]
        result.append((num,den))
    assert len(distinct)==20
    return result


def primary():
    assert m.check_input()==obj("checks")["files"]
    target=obj("eyes")
    v=transport(m.scalar.load_trigrams())
    assert v==[tuple(c[:2]) for c in target["cells"]]
    rates=[Fraction(x,y) for x,y in v]
    for c,r in zip(target["cells"],rates):
        assert c[2]==1+sum(a>r for a in rates)
        assert c[3]<=c[4] and c[5]<=c[6]
    for key,col in (("L",4),("R",6)):
        assert min(c[col] for c in target["cells"])==target[key][0]
    power=records("power")
    batch=records("batch")
    assert len(power)==512 and len(batch)==115
    for r in power+batch:
        assert int(r["hit"])==((1+max(int(r[s]) for s in ("ge_L","ge_R")))*100<=1+int(r["draws"]))
    for l,q,arm in itertools.product(["EN","FI"],["50","100"],"TU"):
        rows=[r for r in power if r["lang"]==l and r["act"]==q and r["arm"]==arm]
        hits=sum(int(r["hit"]) for r in rows)
        assert len(rows)==64 and (hits>=48 if arm=="T" else hits<=3)
        assert set(int(r["cell"]) for r in rows)==set(range(20))
    for r in records("forks"):
        h=[int(r[str(i)]) for i in range(1,41)]
        assert sum(h)+int(r["censored"])==2000 and sum(h[:4])==int(r["le4"])
    assert len(records("forks"))==144
    assert target["hit"]==0 and max(rates)==Fraction(726,56134)
    return max(rates)


def checks(x):
    laws=records("conditional")
    assert len(laws)==160 and min(float(l["min"]) for l in laws)>x
    assert all(int(r["eye_rank"])==1 for r in laws)
    assert sum(int(r["own_reject"]) for r in laws)==176
    assert len(obj("conditional")["worst"])==115 and max(obj("conditional")["worst"].values())==1
    delayed=obj("delay_eyes")
    top=Fraction(*delayed["real"][1:3])
    for j in (0,1):
        vv=delayed["maxima"][j]
        assert len(vv)==199 and delayed["null"][j]["cells"]==199*1048580
        assert sum(Fraction(a,b)>=top for a,b in vv)==delayed["null"][j]["ge"]
    for entry in obj("delay_batch").values():
        assert entry["real"][0]==1048580 and entry["real"][3]==0
        assert all(r["ge"]==2 for r in entry["null"])
    for _,_,_,rates in obj("delay_plants"):
        assert len(rates)==999 and min(Fraction(a,b) for a,b in rates)>=Fraction(1,50)>top
    packets={tag:(rows,B) for tag,rows,B,_ in itertools.islice(census.run.batch(),16)}
    packets["eyes"]=(m.W.EYES,m.BASE)
    impossible=set()
    for tag,(packet,B) in packets.items():
        for label,b,S,f in m.CELLS:
            reset={B[b].index(row[f]) for row in packet}
            for size in (27,30,37):
                if not forced(S,size,reset):
                    assert reset.intersection(S[j] for j in reset)
                    impossible.add((tag,label,size))
    assert len(impossible)==48 and not any(tag=="eyes" for tag,_,_ in impossible)
    for name,n in (("bounds",120),("bounds_batch",1920)):
        rows=records(name)
        assert len(rows)==n
        for r in rows:
            if (r["tag"],r["cell"],int(r["A"])) in impossible:
                assert r["min_active"]==r["min_struck"]==r["min_endpoints"]=="infeasible"
                continue
            assert int(r["min_active"])==(1+int(r["min_endpoints"]))//2
            assert int(r["min_struck"])<=int(r["n"])
    assert min(int(r["min_endpoints"]) for r in records("bounds"))==6


def orbit():
    b=obj("orbit_batch")
    assert len(b["batch"])==16 and min(x[-1] for x in b["plants"])>=60
    assert all(c["n"]==2**20 for c in b["batch"].values())
    o=obj("orbit")
    n=0
    assert len(o["parts"])==len(o["times"])
    for r in o["parts"]:
        assert r["start"]==n and r["n"]>0
        n+=r["n"]
        for i,(a,s,_,count,hi) in enumerate(r["stats"]):
            assert a*a<=r["n"]*s and s<=hi*a
            assert bool(count)==(50*hi>=[50918,56134][i%2])
    assert n<=m.P-1 and all(sum(h)==n for h in o["hist"])
    def summary(parts):
        den=[50918,56134]*4
        maxnums=[max(r["stats"][i][-1] for r in parts) for i in range(8)]
        return dict(n=sum(r["n"] for r in parts),maximum=max(q/d for q,d in zip(maxnums,den)),
                    nums=maxnums,over=sum(x[3] for r in parts for x in r["stats"]))
    return [summary(group) for group in (o["parts"][:64],o["parts"][64:]) if group]


def replay(indices):
    # Reuse the exact receipt ranges, independent of calibration speed. Do not write to the receipt.
    receipt=obj("orbit")
    chunks=receipt["parts"]
    selected=list(map(int,indices)) if indices else range(len(chunks))
    total=[[0]*32 for _ in range(8)]
    for i in selected:
        part=chunks[i]
        out=census.paired(m.W.EYES,m.BASE,part["start"],part["n"])
        times=out.pop("times")
        for t,h in zip(total,out.pop("bins")):
            for j,v in enumerate(h):
                t[j]+=v
        assert out==part
        print("matched chunk",i, times,flush=True)
    if not indices:
        assert total==receipt["hist"]


def main():
    if sys.argv[1:2]==["replay"]:
        replay(sys.argv[2:])
        return
    x=primary()
    checks(x)
    orbit_records=orbit()
    dif,alias=subprocess.check_output([str(m.TMP/"aliases")],text=True).splitlines()
    info=dict(transport=20,offset_aliases=list(map(int,alias.split())),
              differences=list(map(int,dif.split())),orbit=orbit_records)
    print(info)
    names="""checks.json eyes.json power.tsv batch.tsv forks.tsv conditional.tsv conditional.json
             delay_batch.json delay_plants.json delay_eyes.json bounds.tsv bounds_batch.tsv
             orbit_batch.json orbit.json""".split()
    info["receipts"]={s:hashlib.sha256((m.OUT/s).read_bytes()).hexdigest() for s in names}
    m.dump("verify.json",info)
    sizes=[(m.OUT/s).stat().st_size for s in names+["verify.json"]]
    assert max(sizes)<1<<20 and sum(sizes)<5<<20
    print(len(sizes),"receipts, bytes",sum(sizes),"largest",max(sizes))


if __name__=="__main__":
    main()
