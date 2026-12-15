"""Tail of the grid. Test the original constant multiplier across all words."""
import json
import random
import time
import model as m
import gaps as g
import span
import wide


def controls():
    t0 = time.process_time()
    rng = random.Random(82831)
    jobs, plans, expected = [], [], []
    def add(pk,a,ok):
        plans.append((len(jobs),9,81,0,0,a))
        jobs.append((0,0,[bytes(f[t][v] for t,v in enumerate(row)) for row in pk]))
        expected.append(int(ok))
    f = g.mask(9,81,0)
    for j in range(12):
        chart = rng.sample(range(1,82),24)
        keys = [rng.randrange(82) for _ in range(6)]
        a = rng.choice((41,2,81,79))
        for variable in (False,True):
            factors = rng.sample(range(82),len(keys)) if variable else [a]*len(keys)
            rows = []
            for i in range(9):
                h, out = 0, []
                for key,b in zip(keys,factors):
                    letters = rng.choices(chart,k=rng.randint(3,9))
                    out.extend((x+key+h*b)%82 for x in letters+[0])
                    h = sum(letters)
                rows.append(bytes(out))
            ref = [m.check(m.endpoints, rows, b, 36, deadline=t0+75)["ok"] for b in range(82)]
            assert None not in ref
            assert span.search(rows,"last","P",0,t0+75)["ok"]
            add(rows,-1,True)
            add(rows,-2,any(ref))
    assert 0 in expected
    a,b = wide.native(jobs,plans,"compare")
    assert [r[5] for r in a["results"]] == expected
    return dict(variable_passes=len(expected)//2, fixed_only_failures=expected.count(0),
                cpu=[time.process_time()-t0,a["cpu"],b["cpu"]])


def main():
    c = controls()
    print(c,flush=True)
    t0=time.process_time()
    old=json.loads((m.OUT/"wide.json").read_bytes())
    start=min(old[r]["cap"] or g.LAST+1 for r in "AB")
    jobs,audit=g.all_traces()
    assert old["audit"]==audit
    for side in "AB":
        stop=old[side]["cap"] or g.LAST+1
        total=len(jobs)+24*sum(max(0,min(hi+1,stop)-lo) for lo,hi,rows in jobs)
        assert sum(r[0] for r in old[side]["counts"])==total
        assert not any(row[3] or row[4] for row in old[side]["counts"])
        assert not old[side]["results"]
    prefix=len(jobs)+24*sum(max(0,min(hi+1,start)-lo) for lo,hi,rows in jobs)
    plans=[p[:-1]+[-2] for p in old["matched"]]
    for record in wide.native(jobs,plans,"constant"):
        assert [x[5] for x in record["results"]]==[0]*36
    print(start,prefix,flush=True)
    a,b=wide.native(jobs,None,"tail",[str(start)])
    stop=min(rec["cap"] or g.LAST+1 for rec in (a,b))
    for rec in (a,b):
        hi_excl=rec["cap"] or g.LAST+1
        total=24*sum(max(0,min(hi+1,hi_excl)-max(lo,start)) for lo,hi,rows in jobs)
        assert sum(x[0] for x in rec["counts"])==total
        print(total,rec["cpu"],len(rec["results"]),rec["cap"])
    coverage=len(jobs)+24*sum(max(0,min(hi+1,stop)-lo) for lo,hi,rows in jobs)
    m.save("fixed.json",dict(controls=c,cpu=time.process_time()-t0,start=start,prefix=prefix,
                             stop=stop,paired=coverage,A=a,B=b))


if __name__=="__main__":
    main()
