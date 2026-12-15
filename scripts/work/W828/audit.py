"""Cross-check compact reports and inventory only files specific to this task."""
from pathlib import Path
from collections import Counter
import json
import hashlib
import math
import sys

R = Path("results/work/W828")
S = Path("scripts/work/W828")
G = Path("generated/work_W828")


def load(name):
    return json.loads((R/(name+".json")).read_text())


def check_primary():
    d,l,p = map(load, ("decision","literal","practice"))
    assert len(d["unmasked"]) == len(set(d["unmasked"].values())) == 36
    assert len(l["menu"]) == 64 and len(l["prefix"]) == 36
    assert all(len(menu) == 64 and all(len(row)==9 for row in menu)
               for menu in l["prefix"].values())
    assert Counter(str(x) for vv in l["prefix"].values() for v in vv for x in v) == l["hist"]
    assert not l["complete"]
    print("prefix events",sum(int(x)*y for x,y in l["hist"].items()))
    assert set(d["cases"]) == set(d["unmasked"]) == set(l["prefix"])
    assert all(len(v)==81 for v in d["cases"].values())
    cells=[q for vv in d["cases"].values() for q in vv]
    assert all(z["ok"] is False and z["branches"]==82*z["nodes"] and
               z["length"]+z.get("capacity",0)+z["nodes"]-1==z["branches"] for z in cells)
    for route in d["totals"]:
        for name in ("branches","nodes","length","capacity"):
            assert sum(q.get(name,0) for q in cells) == route[name]
    assert len(p["full"])==48 and len(set(z[-1] for z in p["full"]))==48
    for label in "LGF":
        v=load(label)["cells"]
        assert set(v)==set(d["cases"]) and all(len(group)==82 for group in v.values())
        assert all(x==y==False and a==b<=2_000_000 and h==j for row in v.values()
                   for x,y,a,b,h,j in row)
    spans=load("span")["runs"]
    print("span seconds", [sum(q["times"][r] for q in spans.values()) for r in (0,1)])
    for name in d["cases"]:
        for t in ("F","L"):
            for law in ("last","pair","all","length"):
                direct=spans[t+"_"+law]["records"].get(name)
                supersets={"last":["all","pair","length"],"pair":["all"]}.get(law,[])
                if direct is None:
                    assert any(spans[t+"_"+u]["records"].get(name,{}).get("ok") is False
                               for u in supersets)
                else:
                    assert direct["ok"] is not None
        for law in ("all","length"):
            assert any(spans[t+"_"+law]["records"].get(name,{}).get("ok") is False
                       for t in ("F","L","P"))
    signs=load("signs")
    assert signs["pairs"]*2==sum(l["hist"].values())
    assert signs["different_lengths"]<=signs["different_text"]<=signs["distinct_prediction"]
    assert signs["distinct_prediction"]<=signs["nonzero"]<=signs["space"]<=signs["pairs"]
    assert sum(signs["translated_zero_feedback"].values())==signs["pairs"]
    print("primary and nested checks passed")


def grid():
    w=load("wide")
    f=load("fixed")
    assert w["planned"] == 71555910 and len(w["matched"])==36
    assert len(w["audit"]["groups"])==438 and not w["audit"]["top_reads"]
    assert sum(len(v) for lo,hi,v in w["audit"]["groups"])==450
    print("paired", f["prefix"],f["paired"])
    for side in "AB":
        for info in (w,f):
            r=info[side]
            totals=[sum(q[j] for q in r["counts"]) for j in range(5)]
            print(side, r["cpu"], r["cap"],totals,max(q[5] for q in r["counts"]))
            assert len(r["results"]) == sum(totals[3:])
            assert all(q[5] <= 2_000_000 for q in r["counts"])
            assert all(sum(q[6].values())==q[0] for q in r["counts"])


def cuts():
    c=load("cuts")
    proof=load("proof")
    H=c["maximum"]
    hist=Counter()
    lower=[0]*512
    upper=[H+1]*512
    for mask,h,status,idx,cells,branches,deep,maxcell in c["cells"]:
        assert maxcell<=2_000_000
        k=bin(mask).count("1")
        if h==H:
            hist[k,status]+=1
        if status==0:
            assert cells==2952 and idx==-1
            upper[mask]=min(upper[mask],h)
        if status==1:
            assert idx==cells-1
            lower[mask]=max(lower[mask],h)
        assert lower[mask]<upper[mask]
    print("cut counts",hist,"CPU",c["cpu"],c["python"])
    print("queries",len(c["cells"]),"cells",sum(q[4] for q in c["cells"]),
          "branches",sum(q[5] for q in c["cells"]))
    for label,record in c["extrema"].items():
        k=int(label)
        group=[i for i in range(1,512) if bin(i).count("1")==k]
        assert len(group)==math.comb(9,k)
        h,mask=record["min"]
        assert lower[mask]+1==upper[mask]==h
        assert min((lower[i]+1,i) for i in group)==(h,mask)
        if "max" in record:
            h,mask=record["max"]
            assert max(upper[i] for i in group)==upper[mask]==lower[mask]+1==h
    assert min(((lower[i]+1)*bin(i).count("1"),bin(i).count("1"),i) for i in range(1,512) if lower[i]<H) == (
        proof["area"],len(proof["panels"]),proof["mask"])


def extensions():
    names = set(load("decision")["cases"])
    for law, states in load("poly")["laws"].items():
        assert set(states) == names
        for record in states.values():
            assert record["checked"] and record["native"]["ok"]==0 and record["python"]["ok"] is False
    for collection in (load("history")["cases"]["36"],
                       load("release")["cases"]["release-140"], load("margin")["cases"]["37"]):
        assert set(collection)==names and all(x[0]==y[0]==0 for x,y in collection.values())
    assert all(v[0] is False for v in load("boundary")["cells"].values())
    minimum=load("difference")["packets"]
    assert set(minimum)==names
    assert min(a for a,b,*rest in minimum.values())==48
    assert all(a==b and 48<=a<=75 and max(x,y)<=2_000_000 for a,b,x,y in minimum.values())
    assert all(v[0] is False for v in load("prefix")["whole"].values())
    by_cap=load("extras")["records"]
    for k,data in by_cap.items():
        assert set(data)==names
        for name,(x,y,a,b) in data.items():
            assert x==y and x>=minimum[name][0]-int(k)
            assert max(a,b)<=2_000_000
    for name in names:
        assert by_cap["26"][name][0] >= by_cap["29"][name][0] >= by_cap["36"][name][0]
    print("history bounds checked")
    failed=[]
    for mode,cases in load("timing")["cases"].items():
        assert set(cases)==names and all(len(row)==82 for row in cases.values())
        for name,row in cases.items():
            for a,x in enumerate(row):
                assert x[0]==0 and max(x[1],x[5])<=2_000_000
                if x[4]!=0:
                    failed.append((mode,name,a,x[4]))
    alt=load("simultaneous")
    assert failed==[("3",alt["target"],alt["a"],-1)] and alt["results"]["81"]["ok"] is False
    for k,states in load("initial")["cases"].items():
        assert set(states)==names
        remaining=set()
        for name,(x,y) in states.items():
            if (x[0],y[0])!=(0,0):
                remaining.add(name)
        if k=="2":
            assert not remaining
        else:
            recheck=load("look")["cases"]
            assert remaining==set(recheck)
            assert all(x[0]==y[0]==0 and max(x[1],y[1])<=2_000_000
                       for x,y in recheck.values())
    print("timing and priming checked")
    # Follow-ups 3, 9 and 11. Pair only the shorter completed interval.
    f=load("fixed")
    total=load("wide")["planned"]
    assert f["paired"]==total and not f["A"]["results"] and not f["B"]["results"]
    interval=load("shared")["intervals"][0]
    tail=load("paired")
    assert interval["lo"]==f["start"]
    assert tail["start"]==min(interval[r]["cap"] or interval["hi"] for r in "AB")
    assert tail["end"]==6890
    count=f["prefix"]
    for info in (interval,tail):
        totals=[]
        for r in "AB":
            rows=info[r]["summary"]
            assert len(rows)==25 and all(v[5]==v[6]==0 and max(v[7:9])<=2_000_000 for v in rows)
            assert not info[r]["rows"]
            totals.append(sum(v[0] for v in rows))
        count+=min(totals)
    assert count==total
    print("variable grid disjoint cover",count)


def timing_sums():
    # Charge shared preparation and the quick third proofs to both routes.
    values=[]
    for r,side in enumerate("AB"):
        seconds=load("decision")["cpu"]+load("signs")["cpu"]
        seconds+=sum(load(law)["times"][r] for law in "LGF")
        seconds+=sum(x["times"][r] for x in load("span")["runs"].values())
        seconds+=sum(load(s)[side]["cpu"]+load(s)["cpu"] for s in ("wide","fixed"))
        seconds+=sum(x[side]["cpu"] for x in load("shared")["intervals"])+load("shared")["python"]
        seconds+=load("paired")[side]["cpu"]+load("paired")["python"]
        seconds+=load("timing")["times"][r]+load("simultaneous")["cpu"]
        seconds+=load("poly")["cpu"]+max(x["native"]["cpu"] for law in load("poly")["laws"].values()
                                            for x in law.values())
        seconds+=load("cuts")["cpu"][r]+load("cuts")["python"]+load("proof")["cpu"]
        seconds+=load("prefix")["times"][r]+load("prefix")["global_cpu"]
        seconds+=load("boundary")["cpu"]+load("margin")["used"][r]+load("difference")["cpu"]
        seconds+=load("extras")["times"][r]
        for rows in [load("history")["cases"]["36"],load("release")["cases"]["release-140"],
                     load("release")["cases"]["all-140"],*load("initial")["cases"].values(),
                     load("look")["cases"]]:
            seconds+=max(pair[r][-1] for pair in rows.values())
        values.append(seconds)
    print("summed receipt CPU by route",values)
    assert max(values)<1500


def inventory():
    def record(p):
        data=p.read_bytes()
        return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
    # No discovery over results or other tasks' generated data.
    scripts=sorted(S.glob("*.py"))+sorted(S.glob("*.cpp"))
    reports=[R/(p+".json") for p in ("practice","literal","decision","L","G","F","span",
                                      "wide","fixed","poly","cuts","proof","history","prefix",
                                      "release","shared","paired","timing","simultaneous",
                                      "margin","boundary","difference","initial","look","extras","signs")]
    generated=[G/(prefix+".txt") for prefix in ("control","matched","grid","compare","constant",
               "tail","sharedtest","sharedprimary","after","before","pairtest","pairgrid")
               if (G/(prefix+".txt")).is_file()]
    files={str(p):record(p) for p in scripts+reports+generated}
    if "--save" in sys.argv:
        assert generated, "Run the grid scripts before recording a fresh inventory"
        (R/"inventory.json").write_text(json.dumps(files,indent=2)+"\n")
    else:
        expected=load("inventory")
        assert all(expected.get(key)==entry for key,entry in files.items())
        assert all(path in files or path.startswith(str(G)+"/") for path in expected)
        print("verified",len(files),"local file hashes")
    sizes=[p.stat().st_size for p in reports+[R/"inventory.json"]]
    print(len(sizes),"results",sum(sizes),"bytes, largest",max(sizes))
    assert max(sizes)<1024**2 and sum(sizes)<5*1024**2


if __name__=="__main__":
    check_primary()
    grid()
    cuts()
    extensions()
    timing_sums()
    inventory()
