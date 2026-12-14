"""Reconcile the compact receipts without reading any research inputs."""
from collections import Counter
import json
from pathlib import Path

OUT=Path("results/work/W708")
sizes={}


def read(name):
    p=OUT/(name+".json")
    sizes[p.name]=p.stat().st_size
    return json.loads(p.read_text())


def reconcile(width):
    inv=read("width" if width else "scan")
    phy=read("width_physical" if width else "physical")["replay"]
    assert len(phy)==len(inv)==(4 if width else 8)
    for r,t in zip(inv,phy,strict=True):
        assert (r["deck"],r["start"],r["optional"])==(t["deck"],t["frame"],t["optional"])
        assert max(r["decisions"],t["forks"])<=20000000
        assert sum(c["n"] for c in r["groups"])==13286*6806
        assert sum(c["raw"] for c in r["groups"])==13695*6806
        weighted=Counter()
        for c in r["groups"]:
            for a in ("27","30","37"):
                counts=c[a]["counts"]
                assert all(k not in counts for k in ("yes","unknown"))
                assert sum(x for x,y in counts.values())==sum(c[a]["depth"].values())==c["n"]
                assert sum(y for x,y in counts.values())==c["raw"]
            weighted.update({k:v[1] for k,v in c["37" if width else "30"]["counts"].items()})
        labels=["preWidth","landing","width"] if width else ["prePair","landing","pair"]
        assert [weighted[k] for k in labels]==[sum(c[k] for c in t["moves"].values())
                                               for k in ("prefix","landing","trace")]
        assert all(c["unknown"]==c["open"]==0 for c in t["moves"].values())
    print("Matched inverse and physical failures",len(inv),"cells, width-only",width)


def paired(name):
    a,b=read(name+"_clock"),read(name+"_list")
    assert a["check"]==b["check"]
    if name!="solo":
        for key in ["ops","multiplicity","overlap"]:
            assert a[key]==b[key]
        if name=="affine":
            assert a["packet_overlap"]==b["packet_overlap"]
        print(name,a["ops"],"operations, original overlap",a["overlap"])
    for r in a,b:
        forks=Counter()
        assert len(r["runs"])==(36 if name=="solo" else 4)
        for t in r["runs"]:
            assert t["cap"]==t["complete"]==0
            assert t["prefix"]+t["roots"]*r["ops"]==6806*r["ops"]
            assert t["killed"]==t["roots"]*r["ops"]+t["scalar_incidences"]
            assert t["branches"]==2*t["scalar_incidences"]
            forks[t["deck"],t["frame"]]+=t["set_forks"]
        assert max(forks.values())<=20000000
        print(name,"set forks",sum(forks.values()),"incidences",sum(t["scalar_incidences"] for t in r["runs"]))
    for x,y in zip(a["runs"],b["runs"],strict=True):
        for k in ("deck","frame","panel","roots","furthest"):
            assert x.get(k)==y.get(k)
    if name=="solo": print("Single-body depths",[x["furthest"] for x in a["runs"]])


def variable():
    for src,key in [("support","levels"),("opening","runs")]:
        certified={}
        for r in read(src)[key]:
            assert r["terminal"]+r["pruned"]+r["split"]==r["verified"]<=r["nodes"]<=20000000
            if r["state"]=="zero":
                assert r["verified"]==r["nodes"] and r["closed"]==6806
                certified[r["deck"],r["frame"]]=r["k"]
        print(src,certified)
        assert len(certified)==4
    hist={(x["deck"],x["frame"]):x["max_rejected_length"] for x in read("reach")["runs"] if x["k"]==0}
    assert len(hist)==4 and all(sum(v.values())==83*6806 for v in hist.values())
    bound={k:min(map(int,v)) for k,v in hist.items()}
    for name in ("chain","spaced"):
        stopped=set()
        for r in read(name)["runs"]:
            k=r["deck"],r["frame"]
            assert k not in stopped and r["length"]==bound[k]+1
            assert sum(v for i,v in hist[k].items() if int(i)<r["length"])==r["active"]
            assert r["disagree"]==r["caps"]==0 and r["tested"]==r["closed"]+r["open"]
            assert r["forward_forks"]==r["edge_forks"]
            if r["open"]: stopped.add(k)
            else:
                assert r["closed"]==r["active"]
                bound[k]+=1
        print(name,bound)


if __name__=="__main__":
    assert "unknown" not in read("controls")["by_size"]
    assert read("width_controls")["by_size"]["unknown"]==42
    oracle=read("oracle")
    assert sum(2*r["decisions_each"] for r in oracle)==90104976
    for width in False,True: reconcile(width)
    for name in ["blocks","solo","affine"]: paired(name)
    variable()
    assert max(sizes.values())<2**20 and sum(sizes.values())<5*2**20
    print(len(sizes),"receipts",sum(sizes.values()),"bytes. Largest",max(sizes.values()))
