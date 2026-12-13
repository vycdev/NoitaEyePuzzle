"""Rebuild the two sampling distributions and the order-statistic bounds."""
import itertools
import math
import time
from functools import lru_cache
from audit_contrast import bags, judge, ref, OUT, json, choose_for


def binom(p):
    masses = [1.]
    for _ in range(256):
        masses = [(1-p)*a+p*b for a,b in zip(masses+[0.],[0.]+masses)]
    assert abs(sum(masses)-1)<1e-12
    return masses


def tiny():
    cases = 0
    # True population finite, e=0. Check sample order implications with ties.
    for sample in itertools.combinations_with_replacement(range(3),6):
        x,y = sample[1:3]
        for lo,hi in itertools.product(range(3),repeat=2):
            accept = lo<(x+y)/2<=hi
            smaller = sum(z<=lo for z in sample)
            larger = sum(z<=hi for z in sample)
            if smaller<2 and larger>=3:
                assert accept
            if accept:
                assert smaller<3 and larger>=2
            cases += 1
    return cases


def main():
    t = time.monotonic()
    report = dict(tiny=tiny())
    primary = json.loads((OUT/"stability.json").read_text())
    n = 32768
    e = (math.log(12000)/65536)**.5
    assert abs(e-primary["epsilon"])<1e-15
    for lang,k in (("EN",26),("FI",29)):
        book = ref.parse(lang)
        measure = judge(book,lang,k)
        cal,positive,negative = [],[],[]
        for i in range(n):
            g = choose_for("stabilitycal-"+lang,i)
            v = bags(book,17+g(9),g)
            cal.append(measure(v)[0])
            g = choose_for("stabilitytest-"+lang,i)
            v = bags(book,26+g(25),g)
            orig,score = measure(v)
            positive.append(orig)
            negative.append(score(l+ref.mix(w,g)+u for l,w,u in v))
        err = 0
        checks = {}
        for label,sign in (("inner",1),("outer",-1)):
            spec = primary[lang][label]
            lo = sorted(negative)[int(n*(.90+sign*e))]
            hi = sorted(positive)[int(n*(.20-sign*e))]
            # Verify both sides of each quantile without depending on sorting.
            for values,x,f in ((negative,lo,.90+sign*e),(positive,hi,.20-sign*e)):
                assert sum(z<x for z in values)<n*f<sum(z<=x for z in values)
            err = max(err,abs(lo-spec["lo"]),abs(hi-spec["hi"]))
            a,b = [sum(z<=x for z in cal) for x in (lo,hi)]
            assert [a,b]==spec["cal_counts"]
            ma = binom(max(0,min(1,a/n+sign*e)))
            mb = binom(max(0,min(1,b/n-sign*e)))
            val = max(0,sum(ma[:26])+sum(mb[27:])-1) if sign>0 else min(sum(ma[:27]),sum(mb[26:]))
            if hi<=lo:
                val = 0
            assert abs(val-spec["bound"])<1e-12 and err<1e-10
            checks[label] = val
        report[lang] = dict(bounds=checks,max_quantile_error=err)
        print(lang,report[lang],time.monotonic()-t,flush=True)
    report["seconds"] = time.monotonic()-t
    (OUT/"audit_stability.json").write_text(json.dumps(report)+"\n")


if __name__=="__main__":
    main()
