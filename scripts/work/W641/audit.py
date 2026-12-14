"""Cross-check receipts and record the local generated file manifest."""
import hashlib
import json
from pathlib import Path
import re
from main import OUT, TMP


def receipt(s):
    return json.loads((OUT/(s+".json")).read_text())


def digest(path):
    return [path.stat().st_size,hashlib.sha256(path.read_bytes()).hexdigest()]


def main():
    p=receipt("primary")
    data=(TMP/"read.txt").read_text().splitlines()
    assert len(data)==650 and p["bulk"]==digest(TMP/"read.txt")
    assert len(p["arms"])==64 and sum(len(r["labels"]) for r in p["arms"])==96
    assert len(p["nulls"])==199 and all(len(r)==64 for r in p["nulls"])
    for i,r in enumerate(p["arms"]):
        lines=data[10*i+1:10*i+10]
        assert list(map(len,lines))==p["lengths"]
        assert hashlib.sha256("\n".join(lines).encode()).hexdigest()==r["sha256"]
        assert r["scores"]==[max(map(len,re.findall("[a-oA-ZÅÄÖ ]+",s))) for s in lines]
    actual=max(max(r["scores"]) for r in p["arms"])
    assert actual==p["score"]==17
    assert p["tail"]==(1+sum(max(r)>=actual for r in p["nulls"]))/200
    assert sum(v>=actual for v in receipt("controls")["R"])==521
    for v in receipt("controls")["plants"].values():
        assert v["complete"]==50 and v["losses"]==v["ties"]==0 and not v["missing"]
    d=receipt("distance")
    costs={(r["size"],r["strict"],r["id"]):r["panels"] for r in d["rows"]}
    assert len(costs)==864//9
    for r in receipt("edits")["cells"]:
        for i,v in r["costs"].items():
            for a,b,c in zip(v,costs[r["size"],0,int(i)],costs[r["size"],1,int(i)]):
                assert a<=b<=c
    for m in "XY":
        s=receipt("support")["actual"]
        assert all(x<=y for x,y in zip(s["all"+m]["mins"],s["printed"+m]["mins"]))
    for r in receipt("repair")["rows"]:
        assert all(pan[2]==1792 and pan[-1]==0 for pan in r["panels"])
    assert not any(receipt("novel")["caps"])
    for lang in ("EN","FI"):
        words=receipt("words")[lang]
        tolerant=receipt("novel")[lang]
        for j,r in enumerate(tolerant):
            assert r["total"]==words["total"][j]
            assert words["passed"][j]<=r["pass_count"] and 100*r["pass_count"]>=99*r["total"]
    for s in ["30","45","54"]:
        frag=receipt("fragments")[s]
        for j,n in enumerate(p["lengths"]):
            x,y,z=[frag[m]["lengths"][j] for m in ("X","Y","either")]
            assert n==len(z) and z==list(map(max,x,y))
            assert all(i+a<=n for i,a in enumerate(z))
    assert all(not any(r["caps"]) for r in receipt("shared")["X"])
    results=receipt("affine")
    assert all(r[0]==1792 for r in results["actual"])
    files="read.txt dist support quotes shared fragments repair injective edits affine words novel".split()
    manifest={s:digest(TMP/s) for s in files}
    (OUT/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    sizes=[(OUT/(s+".json")).stat().st_size for s in
           "primary controls distance support quotes shared fragments local repair injective edits affine words novel manifest".split()]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print("verified",len(sizes),"receipts",max(sizes),"largest",sum(sizes),"total bytes")


if __name__=="__main__":
    main()
