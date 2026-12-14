"""Generate exact-distance tasks and compare to small exhaustive controls."""
from itertools import product
import json
import subprocess
import time
from main import ALPHABET, GOOD, TMP, OUT, eyes, menu, coeff, transform

LETTERS=[i for i,yes in enumerate(GOOD) if yes]
BROAD=LETTERS+[ALPHABET.index(c) for c in ".,:;!?-'\""]
PALETTES=[list(range(30)), LETTERS, BROAD]
assert list(map(len,PALETTES))==[30,45,54]


def job(y,k,S,strict):
    u,v=zip(*coeff(k,len(y)))
    return " ".join(map(str,[len(y),len(S),int(k[2]=="X"),strict,*y,*u,*v,*S]))


def solve(jobs):
    s=subprocess.check_output([str(TMP/"dist")],input="\n".join(jobs)+"\n",text=True)
    costs=list(map(int,s.split()))
    assert len(costs)==len(jobs)
    return costs


def audit(keys):
    jobs,expected=[],[]
    for k in keys:
        for S in ([0,1,29],[3,15,66]):
            wires=[transform(x,k,False)[0] for x in product(S,repeat=5)]
            # Force an illegal join and one further double in a second test.
            probe=wires[17][:]
            probe[0]=66
            probe[3]=probe[2]
            for w in [wires[17],probe,[5,6,40,9,32]]:
                for strict in (0,1):
                    jobs.append(job(w,k,S,strict))
                    expected.append(min((sum(a!=b for a,b in zip(w,y)) for y in wires
                        if not strict or all(a!=b for a,b in zip([66]+y,y))),default=9999))
    assert solve(jobs)==expected
    return len(jobs)


def main():
    start=time.monotonic()
    keys={i:k for i,k in enumerate(menu()) if i<32 and all(k[:2])}
    tiny=audit(keys.values())
    packet=eyes()[2]
    specs=list(product(range(3),(0,1),keys))
    costs=solve([job(y,keys[i],PALETTES[a],s) for a,s,i in specs for y in packet])
    rows=[dict(size=len(PALETTES[a]),strict=s,id=i,panels=costs[j*9:j*9+9])
          for j,(a,s,i) in enumerate(specs)]
    for size,strict,mode in product((30,45,54),(0,1),"XY"):
        group=[r for r in rows if r["size"]==size and r["strict"]==strict and keys[r["id"]][2]==mode]
        best=min(group,key=lambda r:sum(r["panels"]))
        print(size,strict,mode,sum(best["panels"]),best)
    seconds=time.monotonic()-start
    print(seconds)
    (OUT/"distance.json").write_text(json.dumps(dict(tiny=tiny,seconds=seconds,rows=rows))+"\n")


if __name__=="__main__":
    main()
