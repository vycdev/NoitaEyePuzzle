"""Independently expose predecessors backwards, integrating random position."""
from functools import lru_cache
import itertools
import math
import time
from replay578 import OUT, ref, json


def integrate(s,ids,x,n,cost):
    pieces = ["".join(s[i] for i in g) for k,g in
              itertools.groupby(range(x,x+n),key=ids.__getitem__)]
    left = pieces.pop(0) if x and ids[x-1]==ids[x] else ""
    right = pieces.pop() if x+n<len(s) and ids[x+n-1]==ids[x+n] else ""

    def prior(pool, target, suffix="", anchored=False):
        if len(suffix)>=3:
            return cost(suffix[-3:],target)
        if not pool:
            return cost((left+suffix)[-3:],target)
        # With a random target, predecessors and the start sentinel are equiprobable.
        # With a fixed right edge, all unused words must precede that edge.
        vals = [] if anchored else [cost((left+suffix)[-3:],target)]
        for i,p in enumerate(pool):
            if len(p)+len(suffix)>=3:
                vals.append(cost((p+suffix)[-3:],target))
            else:
                vals.append(prior(pool[:i]+pool[i+1:],target,p+suffix,anchored))
        return math.fsum(vals)/len(vals)
    return math.fsum([prior(pieces[:i]+pieces[i+1:],w[:3]) for i,w in enumerate(pieces)]
                     +([prior(pieces,right[:3],anchored=True)] if right else []))


def main():
    t = time.monotonic()
    report = {}
    for lang,size in (("EN",26),("FI",29)):
        book = ref.parse(lang)
        model = ref.Model(book,size)
        @lru_cache(maxsize=300000)
        def cost(prefix,target):
            return sum(model.series(prefix+target))
        err = 0
        count = 0
        rows = json.loads((OUT/(lang+".json")).read_text())
        estimates = json.loads((OUT/(lang+"_center.json")).read_text())
        for phase in rows:
            for (r,starts,n,*pairs),(k,*centered,values) in zip(rows[phase],estimates[phase]):
                assert r==k
                totals = [integrate(*book[r],x,m,cost) for x,m in zip(starts,ref.LENS)]
                err = max(err,*(abs(a-b) for a,b in zip(values,totals)))
                count += len(totals)
                for (_,j),c in zip(pairs,centered):
                    assert abs(j-sum(totals)/n-c)<1e-10
        assert err<1e-10 and count==6912
        report[lang] = dict(bodies=count,max_error=err)
        print(lang,report[lang],flush=True)
        cost.cache_clear()
    report["seconds"] = time.monotonic()-t
    (OUT/"audit_center.json").write_text(json.dumps(report)+"\n")


if __name__=="__main__":
    main()
