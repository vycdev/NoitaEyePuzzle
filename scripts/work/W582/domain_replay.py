from audit import *
import subprocess


def main():
    start = time.perf_counter()
    lines = subprocess.check_output(["generated/work_W582/domain_replay"],text=True)
    records = json.loads((OUT/"domain.json").read_text())["proof"]
    checked = set()
    for line in lines.splitlines():
        arm,*hist = line.split()
        assert list(map(int,hist))==records[arm][0]
        checked.add(arm)
    assert len(checked)==len(records)==768
    summary = {}
    for mode in ["0","1"]:
        for scope,masks in [("global",["0","15"]),("all",list(map(str,range(16))))]:
            cells = [v for k,v in records.items()
                     if k.split("-")[1] in masks and k.endswith(mode)]
            result = dict(maxima=Counter(len(w) for c,w in cells),
                          legal=sum(sum(c) for c,w in cells))
            summary[scope+mode] = result
            print(scope,mode,result)
    summary["seconds"] = time.perf_counter()-start
    print(summary["seconds"])
    (OUT/"domain_replay.json").write_text(json.dumps(summary,indent=1)+"\n")


if __name__=="__main__":
    main()
