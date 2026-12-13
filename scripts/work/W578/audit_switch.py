"""Incremental pair scan and integer table reconstruction from strings."""
from collections import Counter, defaultdict
from functools import lru_cache
import math
import time
from audit_train import words, grams
from replay578 import choose_for, ref, OUT, json


def build(book,lang,k):
    whole,inside,randomized = Counter(),Counter(),Counter()
    pairs = set()
    for r in range(1,17):
        s,ids = book[r]
        w = words(s,ids)
        whole.update(grams(s))
        pairs.update(a+" "+b for a,b in zip(w,w[1:]))
        for u in w:
            inside.update(grams(u))
        for i in range(32):
            randomized.update(grams(ref.mix(w,choose_for("trainnull-"+lang,32*(r-1)+i))))
    pos = whole-inside
    for q,n in inside.items():
        randomized[q] -= n*32

    def term(freq,s):
        prefix = Counter()
        for q,n in freq.items():
            prefix[q[:-1]] += n
        return lambda q: math.log((s+freq[q])/(s*k+prefix[q[:-1]]))
    full,native,control = term(whole,1),term(pos,1),term(randomized,32)

    @lru_cache(maxsize=400000)
    def score(l,r):
        values = [l[-j:]+r[:4-j] for j in (1,2,3)]
        return (sum(round(full(v)*1e9) for v in values),
                sum(round((native(v)-control(v))*1e9) for v in values))
    return pairs,score


def main():
    start = time.monotonic()
    report = {}
    primary = json.loads((OUT/"switch.json").read_text())
    for lang,k in (("EN",26),("FI",29)):
        book = ref.parse(lang)
        known,score = build(book,lang,k)
        result = {mode:[defaultdict(lambda:[0]*7) for _ in range(2)] for mode in ("all","unseen")}
        for r in range(26,51):
            w = words(*book[r])
            prior = defaultdict(list)
            for i in range(1,len(w)):
                c,d = w[i-1:i+1]
                if len(c)<3 or len(d)<3:
                    continue
                key = "%d,%d"%(len(c),len(d))
                for j,a,b in prior[key]:
                    if i-j<=1 or a==c or b==d:
                        continue
                    good = all(x+" "+y not in known for x in (a,c) for y in (b,d))
                    dif = [v-z+y-u for v,z,y,u in zip(score(a,b),score(a,d),score(c,d),score(c,b))]
                    for mode in (("all","unseen") if good else ("all",)):
                        for dst in (result[mode][0][str(r)],result[mode][1][key]):
                            dst[0] += 1
                            for h,value in zip((1,4),dif):
                                dst[h+(value==0)] += value>=0
                                dst[h+2] += value
                prior[key].append((i,c,d))
        assert result==primary["groups"][lang]
        report[lang] = {mode:sum(v[0] for v in data[0].values()) for mode,data in result.items()}
        print(lang,report[lang],time.monotonic()-start,flush=True)
    report["seconds"] = time.monotonic()-start
    (OUT/"audit_switch.json").write_text(json.dumps(report)+"\n")


if __name__=="__main__":
    main()
