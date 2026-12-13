"""Reconstruct the synthetic experiment independently from letter/word IDs."""
import hashlib
import itertools
import json
import math
from pathlib import Path
import random
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"W543"))
import recount543 as ref

OUT = Path("results/work/W578")


def choose_for(label,i):
    g = random.Random(int(hashlib.sha256(("W578|%s|%d"%(label,i)).encode()).hexdigest(),16))
    def choose(n):
        while True:
            x = g.getrandbits(n.bit_length())
            if x<n:
                return x
    return choose


def rearrange(s,ids,x,n,choose):
    w = ["".join(s[i] for i in grp) for _,grp in
         itertools.groupby(range(x,x+n),key=ids.__getitem__)]
    a = int(x>0 and ids[x-1]==ids[x])
    b = len(w)-int(x+n<len(s) and ids[x+n-1]==ids[x+n])
    return w,("".join(w[:a])+ref.mix(w[a:b],choose)+"".join(w[b:])),(
        "".join(w[:a]+w[a:b][::-1]+w[b:]))


def main():
    t = time.monotonic()
    report = json.loads((OUT/"primary.json").read_text())
    out = {}
    for lang,size in (("EN",26),("FI",29)):
        corpus = ref.parse(lang)
        model = ref.Model(corpus,size)
        rows = json.loads((OUT/(lang+".json")).read_text())
        delta = 0
        count = 0
        for phase in ("cal","test"):
            sample = []
            for i,(r,starts,njoin,*saved) in enumerate(rows[phase]):
                choose = choose_for(phase+"-"+lang,i)
                assert r==(17+choose(9) if phase=="cal" else 26+choose(25))
                s,ids = corpus[r]
                assert starts==[choose(len(s)+1-n) for n in ref.LENS]
                parts,shuf,rev = zip(*(rearrange(s,ids,x,n,choose) for x,n in zip(starts,ref.LENS)))
                inner = [val for body in parts for w in body for val in model.series(w)]
                assert 1000-len(inner)==njoin
                values = []
                for packet,pair in zip(([s[x:x+n] for x,n in zip(starts,ref.LENS)],shuf,rev),saved):
                    total = sum(sum(model.series(b)) for b in packet)
                    new = [total/1000,(total-sum(inner))/njoin]
                    delta = max(delta,*(abs(a-b) for a,b in zip(new,pair)))
                    values.extend(new)
                    count += 2
                sample.append(values)
            if phase=="cal":
                thresholds = [sum(sorted(v)[25:27])/2 for v in list(zip(*sample))[:2]]
            flags = [[int(x>=u) for x,u in zip(row,thresholds*3)] for row in sample]
            assert flags==[[int(x>=u) for pair in rec[3:] for x,u in zip(pair,report[lang]["cutoffs"])]
                           for rec in rows[phase]]
            assert list(map(sum,zip(*flags)))==report[lang][phase]["counts"]
        a,b = [sum((v[2],v[3])==p for v in flags) for p in ((1,0),(0,1))]
        paired = report[lang]["paired"]
        assert (a,b)==(paired["full_only"],paired["join_only"])
        # Exact fair-sign distribution via Pascal recurrence.
        pmf = [1]
        for _ in range(a+b):
            pmf = [i+j for i,j in zip([0]+pmf,pmf+[0])]
        assert sum(pmf[:b+1])/sum(pmf)==paired["p"]
        assert delta<1e-10
        out[lang] = dict(scores=count,max_error=delta,cutoffs=thresholds)
    out["seconds"] = time.monotonic()-t
    print(out)
    (OUT/"replay.json").write_text(json.dumps(out)+"\n")


if __name__=="__main__":
    main()
