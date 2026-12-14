"""Audit compact receipts, sidecar hashes and the retry cursor bound."""
import csv
import json
from collections import Counter
from literal import ROOT, RESULT, S, A, M, PANELS, digest, save
from replay import draws


def consumption():
    bounds = {}
    # Ends are numbered by how many draws have already been consumed.
    for sampler in ("round","floor","mod"):
        rnd = draws(S)
        u = []
        for j in range(1,8193):
            s = (S*pow(A,j,M))%M
            u.append({"round":rnd(83),"floor":(83*s)//M,"mod":s%83}[sampler])
        equal = sum(a==b for a,b in zip(u,u[1:]))
        crude = 2*1036+equal
        assert 82+crude < len(u) and crude<4096
        furthest = []
        jump = []
        for k in range(82+crude):
            p = k+1
            while u[p] == u[k]:
                p += 1
            jump.append(p+1)
        assert sorted(jump) == jump
        for start in range(9,83):
            end = start
            for _ in range(1036):
                end = jump[end]
            furthest.append(end-start)
        assert max(furthest) <= crude
        bounds[sampler] = dict(tied_pairs=equal,pair_upper=crude,max_relative=max(furthest))
    return bounds


def load(name):
    return json.loads((RESULT/(name+".json")).read_bytes())


def check_files(receipt):
    for pin in receipt.get("files",[])+([receipt["file"]] if "file" in receipt else []):
        assert digest(ROOT/pin["file"]) == pin


def check_histogram(receipt,name):
    col = dict(banks=0,rank=3,reserved=3,actions=4,suppress=6,boundary=1)[name]
    counts = Counter()
    deepest = -1
    with (ROOT/receipt["file"]["file"]).open() as f:
        lines = csv.reader(f,delimiter="\t")
        names = next(lines)
        assert len(names)>=10
        for row in lines:
            assert len(row) == len(names)
            family = row[col].split("-")[0] if name=="rank" else row[col]
            for z in row[-9:]:
                v = int(z)
                assert v>=0
                counts[family,v] += 1
                deepest = max(deepest,v)
    assert sum(counts.values())==receipt["panels"]==receipt.get("settings",receipt.get("declarations"))*9
    truth = {(k,int(i)):n for k,h in receipt["histograms"].items() for i,n in h.items()}
    assert dict(counts)==truth, name
    return deepest


def main():
    report = {}
    for name in ("main","banks","rank","reserved","alternate","suppress","actions","homophones",
                 "intervals","suffix","shared","boundary"):
        r = load(name)
        check_files(r)
        row = dict(seconds=r["seconds"])
        if name in ("banks","rank","reserved","actions","suppress","boundary"):
            row["max"] = check_histogram(r,name)
        if name == "main":
            assert len(r["settings"]) == 32 and all(e["exact"]==9 for e in r["settings"])
            assert r["K"]+r["c0"]==r["D"] and all(r["P"][x]==i for i,x in enumerate(r["D"]))
            assert r["state82"] == pow(A,82,M)*S%M
            row["settings"] = len(r["settings"])
        elif name in ("intervals","suffix"):
            assert r["panel_checks"]==74*3*9*3*2*5*2
            assert r["origins_times_cursors"] == 74*3*9*3*2*(82*3+83*2)*2*4096
            assert sum(sum(h.values()) for h in r["histograms"].values())==r["panel_checks"]
            assert not r["remaining"]
        else:
            row["settings"] = r.get("settings",r.get("declarations"))+r.get("witness_settings",0)
        if name in ("main","alternate","homophones"):
            file = (r["files"][0] if name=="main" else r["file"])["file"]
            lines = (ROOT/file).read_text().splitlines()
            packets = {"main":32,"alternate":8,"homophones":6}[name]
            assert len(lines)==10*packets
            for j in range(0,len(lines),10):
                assert tuple(a[:2] for a in lines[j+1:j+10])==PANELS
                assert sum(len(a.split("|")[1]) for a in lines[j+1:j+10])==892
            row["displayed_panels"] = packets*9
        report[name] = row
    replay = load("scalar")
    assert len(replay["rows"]) == 50
    for case in replay["rows"]:
        packet = load("suffix" if case["backward"] else "intervals")
        assert 0 < case["depth"] <= packet["deepest"][case["law"]][0]
    report["scalar"] = dict(seconds=replay["seconds"], checks=len(replay["rows"]))
    report["retry_bound"] = consumption()
    report["panel_displays"] = sum(row.get("displayed_panels",0) for row in report.values())
    report["packet_declarations_except_H"] = sum(
        row.get("settings",0) for row in report.values() if isinstance(row,dict))
    source = ROOT/"scripts/work/W672"
    report["source"] = [digest(p) for p in sorted(source.glob("*.py"))]
    report["dependencies"] = [digest(ROOT/"scripts"/(s+".py")) for s in (
        "class_xgak","deck_model","magician_procedures_20261024","rng_seeded_decks_20261024",
        "tier1_continuous_seed_gak","tier1_game_seeded_keyword_autokey","tier1_game_seeded_xgak",
        "tier1_keyword_deck","tier1_keyword_xgak")]
    report["frequencies"] = [digest(ROOT/"data/reference_texts"/("kalevala_"+s+".txt"))
                              for s in ("english_pg5186","finnish_pg7000")]
    save("audit.json",report)
    for k,row in report.items():
        if not isinstance(row,list):
            print(k,row)


if __name__=="__main__":
    main()
