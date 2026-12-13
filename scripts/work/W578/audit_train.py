"""Recount conditional training via internal subtraction and IDs."""
from collections import Counter
import itertools
import math
import time
from replay578 import choose_for, ref, OUT, json


def words(s,ids):
    return ["".join(s[i] for i in v) for u,v in itertools.groupby(range(len(ids)),key=ids.__getitem__)]


def grams(s):
    return (s[i:i+4] for i in range(len(s)-3))


def subtract(book,lang,k):
    whole,shuffled,inside = Counter(),Counter(),Counter()
    for r in range(1,17):
        s,ids = book[r]
        whole.update(grams(s))
        w = words(s,ids)
        for word in w:
            inside.update(grams(word))
        for i in range(32):
            choose = choose_for("trainnull-"+lang,32*(r-1)+i)
            shuffled.update(grams(ref.mix(w,choose)))
    for q,n in inside.items():
        whole[q] -= n
        shuffled[q] -= 32*n
    models = []
    for freq,factor in ((whole,1),(shuffled,32)):
        assert min(freq.values())>=0
        prefix = Counter()
        for q,n in freq.items():
            prefix[q[:3]] += n
        table = {q:math.log(n+factor)-math.log(prefix[q[:3]]+k*factor) for q,n in freq.items()}
        back = {p:math.log(factor)-math.log(n+k*factor) for p,n in prefix.items()}
        models.append((table,back))
    return models


def evaluate(packet,models,k):
    q = []
    for tokens in packet:
        s = "".join(tokens)
        ids = [j for j,w in enumerate(tokens) for _ in w]
        q.extend(s[i-3:i+1] for i in range(3,len(s)) if ids[i]!=ids[i-3])
    unknown = -math.log(k)
    a,b,c = [sum(table.get(z,back.get(z[:3],unknown)) for z in q)/len(q)
             for table,back in models]
    return a,b,b-c


def reorder(w,choose):
    pool = list(w)
    result = []
    while len(pool)>1:
        j = choose(len(pool))
        result.append(pool[j])
        pool[j] = pool[-1]
        pool.pop()
    return pool+result[::-1]


def main():
    t = time.monotonic()
    report = {}
    primary = json.loads((OUT/"train.json").read_text())
    for lang,k in (("EN",26),("FI",29)):
        book = ref.parse(lang)
        m = ref.Model(book,k)
        models = [(m.cost,m.back)]+subtract(book,lang,k)
        rows = json.loads((OUT/(lang+"_train.json")).read_text())
        delta = count = 0
        for phase in ("traincal","traintest"):
            cal = phase=="traincal"
            data = []
            for i,(r,x,*saved) in enumerate(rows[phase]):
                g = choose_for(phase+"-"+lang,i)
                assert r==(17+g(9) if cal else 26+g(25))
                s,ids = book[r]
                assert x==[g(len(s)+1-n) for n in ref.LENS]
                parts = []
                intact = []
                for j,n in zip(x,ref.LENS):
                    w = words(s[j:j+n],ids[j:j+n])
                    intact.append(w.copy())
                    left = [w.pop(0)] if j and ids[j-1]==ids[j] else []
                    right = [w.pop()] if j+n<len(s) and ids[j+n]==ids[j+n-1] else []
                    parts.append((left,w,right))
                packets = [intact]
                if not cal:
                    packets.append([l+reorder(w,g)+u for l,w,u in parts])
                    packets.append([l+w[::-1]+u for l,w,u in parts])
                    packets.append([l+sum(reorder([w[h:h+2] for h in range(0,len(w),2)],g),[])+u
                                    for l,w,u in parts])
                values = [evaluate(p,models,k) for p in packets]
                assert len(saved)==len(values)
                delta = max(delta,max(abs(a-b) for v,z in zip(values,saved) for a,b in zip(v,z)))
                count += len(values)*3
                data.append(values)
            if cal:
                cuts = [sum(sorted(v[0][j] for v in data)[25:27])/2 for j in range(3)]
            else:
                totals = [sum(v[a][j]>=cuts[j] for v in data) for j in range(3) for a in range(4)]
                assert totals==primary[lang]["counts"]
                for row,saved in zip(data,rows[phase]):
                    for p,z in zip(row,saved[2:]):
                        assert [a>=b for a,b in zip(p,cuts)]==[a>=b for a,b in zip(z,primary[lang]["cutoffs"])]
        assert delta<1e-10
        report[lang] = dict(max_error=delta,scores=count,counts=totals)
        print(lang,report[lang],flush=True)
    report["seconds"] = time.monotonic()-t
    (OUT/"audit_train.json").write_text(json.dumps(report)+"\n")


if __name__=="__main__":
    main()
