"""Supply exact Hamming bands and test with exhaustive small words."""
import json
from itertools import product
from time import monotonic
import subprocess
from main import eyes, TMP, OUT, transform, menu, coeff
from distance import PALETTES


def lev(x,y):
    row=list(range(len(y)+1))
    for i,c in enumerate(x):
        new=[i+1]
        for j,d in enumerate(y):
            new.append(min(row[j]+(c!=d),new[-1]+1,row[j+1]+1))
        row=new
    return row[-1]


def job(y,k,S,B):
    a,b=zip(*coeff(k,len(y)))
    return " ".join(map(str,[len(y),len(S),int(k[2]=="X"),B,*y,*a,*b,*S]))


def solve(jobs):
    s=subprocess.check_output([str(TMP/"edits")],input="\n".join(jobs)+"\n",text=True)
    data=list(map(int,s.split()))
    assert len(data)==len(jobs)
    return data


def controls(keys):
    jobs,expected=[],[]
    for k in keys:
        S=[1,29,69]
        wires=[transform(x,k,False)[0] for x in product(S,repeat=5)]
        for y in [wires[13],wires[13][1:]+[17],[0,9,47,19,4],wires[12][:4]+[66]]:
            h=min(sum(i!=j for i,j in zip(y,w)) for w in wires)
            jobs.append(job(y,k,S,h))
            expected.append(min(lev(y,w) for w in wires))
    assert solve(jobs)==expected
    return len(jobs)


def main():
    start=monotonic()
    keys={i:k for i,k in enumerate(menu()) if i<32 and all(k[:2])}
    stats=dict(tiny=controls(keys.values()),cells=[])
    rows=eyes()[2]
    base=json.loads((OUT/"distance.json").read_text())["rows"]
    for mode,S in product("XY",PALETTES):
        ids=[i for i in keys if keys[i][2]==mode]
        tasks=[]
        for i in ids:
            upper=next(r["panels"] for r in base if r["id"]==i and r["size"]==len(S) and not r["strict"])
            tasks.extend(job(y,keys[i],S,h) for y,h in zip(rows,upper))
        scores=solve(tasks)
        costs={i:scores[9*j:9*j+9] for j,i in enumerate(ids)}
        print(mode,len(S),min(map(sum,costs.values())),monotonic()-start,flush=True)
        stats["cells"].append(dict(mode=mode,size=len(S),costs=costs))
    stats["seconds"]=monotonic()-start
    (OUT/"edits.json").write_text(json.dumps(stats)+"\n")


if __name__=="__main__":
    main()
