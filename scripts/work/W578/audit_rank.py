"""ID-based reconstruction, selection from a shrinking pool, full minus internal."""
from collections import Counter
import itertools
import hashlib
import math
import time
from replay578 import choose_for, ref, OUT, json


def model(book,size):
    counts = Counter()
    for r in range(1,17):
        s = book[r][0]
        counts.update(s[i:i+4] for i in range(len(s)-3))
    pref = Counter()
    for q,n in counts.items():
        pref[q[:3]] += n

    def fixed(n,d):
        return round(math.log(n/d)*1000000000)
    unseen = fixed(1,size)
    table = {q:fixed(1+n,pref[q[:3]]+size) for q,n in counts.items()}
    rare = {q:fixed(1,n+size) for q,n in pref.items()}

    def total(s):
        val = 0
        for i in range(len(s)-3):
            q = s[i:i+4]
            v = table.get(q)
            val += v if v is not None else rare.get(q[:3],unseen)
        return val
    return total


def trial(book,total,lang,i):
    g = choose_for("rank-"+lang,i)
    r = 26+i//32
    s,ids = book[r]
    starts = [g(len(s)+1-n) for n in ref.LENS]
    internal = 0
    bags = []
    for x,n in zip(starts,ref.LENS):
        w = ["".join(s[k] for k in group) for _,group in
             itertools.groupby(range(x,x+n),key=ids.__getitem__)]
        internal += sum(total(u) for u in w)
        left = w.pop(0) if x and ids[x-1]==ids[x] else ""
        right = w.pop() if x+n<len(s) and ids[x+n-1]==ids[x+n] else ""
        bags.append((left,w,right))

    def event(arm):
        val = -internal
        for left,w,right in bags:
            if arm==0:
                inner = "".join(w)
            elif arm==2:
                inner = "".join(reversed(w))
            elif arm==3:
                inner = ref.mix(["".join(w[j:j+2]) for j in range(0,len(w),2)],g)
            else:
                inner = ref.mix(w,g)
            val += total(left+inner+right)
        return val
    values = [event(a) for a in range(203)]
    refs = sorted(values[4:],reverse=True)
    ranks = [200-sum(v>x for x in refs) for v in values[:4]]
    assert [v>refs[9] for v in values[:4]]==[k<=10 for k in ranks]
    return [r,starts,ranks,hashlib.sha256(str(values).encode()).hexdigest()]


def main():
    t = time.monotonic()
    report = {}
    primary = json.loads((OUT/"rank.json").read_text())
    for lang,size in (("EN",26),("FI",29)):
        book = ref.parse(lang)
        total = model(book,size)
        rows = json.loads((OUT/(lang+"_rank.json")).read_text())
        counts = [0]*4
        assert len(rows)==800
        for i,row in enumerate(rows):
            rebuilt = trial(book,total,lang,i)
            assert rebuilt==row,(lang,i,rebuilt,row)
            for k,v in enumerate(rebuilt[2]):
                counts[k] += v<=10
        assert counts==primary[lang]["counts"]
        report[lang] = dict(counts=counts,verified_scores=len(rows)*203)
        print(lang,report[lang],flush=True)
    report["seconds"] = time.monotonic()-t
    (OUT/"audit_rank.json").write_text(json.dumps(report)+"\n")


if __name__=="__main__":
    main()
