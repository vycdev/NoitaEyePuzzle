"""Read-only final comparisons and small arithmetic audit of the reported totals."""
import json
from screen import OUT


def read(name):
    return json.loads((OUT/(name+".json")).read_text())


def signed():
    a,b = read("signed"),read("signed_replay")
    assert len(a["records"])==len(b["records"])==210
    aa,bb = [{tuple(m):r for m,r in doc["records"]} for doc in (a,b)]
    assert len(aa)==210 and aa==bb
    print("Signed",a["validation_seconds"],a["seconds"],b["seconds"])
    print("masks",sum(3**m[0]-1 for m in aa))
    for t in (0,1):
        print("target",t,"single misses 1-6, perfect six",
              [sum(row[t]["hist"][j] for row in aa.values()) for j in range(7)])
        print("at least five, six, at least eight, nine",
              sum(sum(r[t]["hist"]) for r in aa.values()),
              *[sum(len(r[t][s]) for r in aa.values()) for s in ("six","eight","nine")])
        for m,r in aa.items():
            assert len(r[t]["six"])==r[t]["hist"][6]
            if r[t]["eight"]:
                print("near/exact",m,r[t]["eight"])


def binary():
    a = read("tolerance")
    assert len(a["records"])==210
    print("Binary",a["seconds"])
    for i in (4,5,6,7,8):
        print(i+1,[sum(r[i][s] for m,r,z in a["records"]) for s in range(6)])


def grouped():
    a = read("groups")
    print("Groups",a["plants"],a["validation_seconds"],a["seconds"])
    assert len(a["records"])==106
    for k in (3,4,5):
        for partial in (True,False):
            rows = [r for r in a["records"] if r["k"]==k and r["partial"]==partial]
            assert len(rows)==2**k-1
            print(k,partial,"count",sum(r["counts"][1] for r in rows),
                  "columns with count",[r["mask"] for r in rows if r["counts"][1]],
                  "six",[sum(len(r[s][0][t]) for r in rows) for s in ("sum","alt") for t in (0,1)])
    print("masks",sum((1<<r["n"])-1 for r in a["records"]))
    print("counts",[sum(r["counts"][t] for r in a["records"]) for t in (0,1)])
    for i in (0,1):
        print("six/nine",[sum(len(r[s][i][t]) for r in a["records"])
                          for s in ("sum","alt") for t in (0,1)])
    print("variable hits",[r for r in a["records"] if any(r["sum"][1]+r["alt"][1])])


if __name__=="__main__":
    signed()
    binary()
    grouped()
    names = "screen subsets replay conventions span signed signed_replay groups tolerance lines_join lines_bits".split()
    sizes = [(OUT/(name+".json")).stat().st_size for name in names]
    print("receipt bytes",max(sizes),sum(sizes))
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
