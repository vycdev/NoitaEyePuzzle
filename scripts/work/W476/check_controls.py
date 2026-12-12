"""Independently verify secondary JS detections via inverse permutations and KL sums."""
from time import perf_counter
from check_depth import BitRanks
from replay_frame import read,OUT,json
from follow import packet,inputs,ARMS
from separation import case
from allocation import layouts


def samples(b,w):
    return [[[row[t] for t in h] for h in a] for row,a in zip(b,w)]


def main():
    start=perf_counter()
    numeric,b,w=read()
    f,bb,ww=inputs()
    assert bb==b and ww==w
    ranks=BitRanks(numeric)
    checked=0
    out={}
    ref=json.loads((OUT/"follow.json").read_text())
    for arm,n in ARMS.items():
        expected=[x["both"] for x in ref[arm]["js"]]
        totals=[0]*len(expected)
        for k in range(n):
            x=packet(f,b,arm,k)
            totals[k%len(totals)]+=ranks.flag(samples(x,w))
            checked+=1
        assert totals==expected
        out[arm]=totals
        print(arm,totals,flush=True)
    ref=json.loads((OUT/"separation.json").read_text())
    for arm in ("shared","null"):
        totals=[0]*3
        for k in range(768):
            x=case(f,b,w,k%3,k,arm=="null")
            totals[k%3]+=ranks.flag(samples(x,w))
            checked+=1
        assert totals==[x["both"] for x in ref[arm]]
        out[arm]=totals
        print(arm,totals,flush=True)
    ref=json.loads((OUT/"allocation.json").read_text())
    for d in (0,1,2,None):
        totals=[0]*3
        for j in range(512):
            k=j if d is None else 3*j+d
            for i,(x,u) in enumerate(layouts(f,b,w,d,k)):
                totals[i]+=ranks.flag(samples(x,u))
                checked+=1
        assert totals==[x["both"] for x in ref[str(d)]]
        out[str(d)]=totals
        print(d,totals,flush=True)
    out.update(checked=checked,seconds=perf_counter()-start)
    (OUT/"check_controls.json").write_text(json.dumps(out,indent=2)+"\n")


if __name__=="__main__":
    main()
