"""D. Verify both support algorithms and gap criteria on finite and periodic inputs."""
from collections import Counter
import json
from itertools import product
import subprocess
import sys
from time import perf_counter

from cycle import bins, build, setup, save, OUT, order
from screen import EN, FI
import scalar


def batch(exe, jobs):
    lines = []
    for mode, tape, words in jobs:
        lines.append(f"{mode} {len(words)} {len(tape)}")
        lines.append(" ".join(map(str,tape)))
        lines.append(str(len(words[0])))
        for w in words:
            assert len(w)==len(words[0])
            assert all(a!=b for a,b in zip(w,w[1:]))
            lines.append(" ".join(map(str,w)))
    answer = subprocess.run([exe], input="\n".join(lines)+"\n", text=True, check=True,
                            stdout=subprocess.PIPE)
    parsed = iter([list(map(int, row.split())) for row in answer.stdout.splitlines()])
    result = []
    for mode, tape, words in jobs:
        n, m, wait = next(parsed)
        assert n==(len(tape) or 2147483646) and wait<=4096
        cases = []
        for w in words:
            reachable, *hist = next(parsed)
            assert len(hist)==83 and sum(hist)==(tape.count(w[0]) if tape else bins(mode)[w[0]])
            support = {str(i):v for i,v in enumerate(hist) if v}
            cases.append(dict(reachable=reachable, histogram=support,
                              minimum=min(map(int,support))))
        result.append(dict(states=n, max_multiplicity=m, max_wait=wait, cases=cases))
    assert next(parsed,None) is None
    return result


def brute(tape, word):
    n = len(tape)
    support = Counter()
    longest = 0
    peak = 0
    # Raw multiplicities and inter-hit gaps computed from direct slices.
    for i,c in enumerate(tape):
        peak=max(peak,max(Counter(tape[(i+d)%n] for d in range(104)).values()))
        longest=max(longest,next(d for d in range(1,n+1) if tape[(i+d)%n]==c))
    layer = {j for j in range(n) if tape[j]==word[0]}
    for i in layer:
        s = set()
        for c in word[1:]:
            seen={tape[i]}
            i=(i+1)%n
            while tape[i]!=c:
                seen.add(tape[i])
                i=(i+1)%n
            s.add(len(seen))
        support[str(len(s))]+=1
    for c in word[1:]:
        layer={(i+d)%n for i in layer for d in range(1,105) if tape[(i+d)%n]==c}
    return dict(states=n, max_multiplicity=peak, max_wait=longest,
                cases=[dict(reachable=int(bool(layer)), histogram=dict(support),
                            minimum=min(map(int,support)))])


def controls(exe):
    small=[]
    for tape in product(range(3),repeat=4):
        for word in product(range(3),repeat=3):
            if word[0]!=word[1]!=word[2] and set(word)<=set(tape):
                small.append((0,tape,[word]))
    for d in (104,105):
        small.append((0,[0]+[1]*(d-1)+[2],[(0,2)]))
    rows=batch(exe,small)
    for (_,tape,words), row in zip(small,rows):
        assert row==brute(tape,words[0])
    assert [z["cases"][0]["reachable"] for z in rows[-2:]]==[1,0]
    jobs=[]
    for mode, rule, text in product("FR",("eligible","raw","distinct"),(EN,FI)):
        src=scalar.Stream(82,mode,True)
        x=[" ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ".index(c) for c in text[:42]]
        w, k=scalar.encode(src,5,x,rule)
        v=[src[i] for i in range(k)]
        jobs.append((0,v,[w]))
    for (_,tape,words), r in zip(jobs,batch(exe,jobs)):
        assert r==brute(tape,words[0])
        assert r["cases"][0]["reachable"]
    return dict(cyclic=len(small)-2, boundary=2, bilingual=len(jobs))


def main():
    name=sys.argv[1]
    assert name in ("support","threads")
    before=perf_counter()
    exe=build(name)
    order()
    totals=controls(exe)
    print("verified", totals, flush=True)
    words=dict(setup(name=="threads"))
    names=("I","D9","D")
    patterns=[words["E3",chart,1] for chart in names]
    assert all(len(w)==121 for w in patterns)
    for j,sampler in enumerate("FR"):
        t=perf_counter()
        r,=batch(exe,[(j,[],patterns)])
        result=dict(charts=names, controls=totals, data=r, seconds=perf_counter()-t)
        save(name+sampler+".json", result)
        other=("threads" if name=="support" else "support")+sampler+".json"
        if (OUT/other).exists():
            assert json.loads((OUT/other).read_text())["data"]==r
        print(name,sampler,r["max_multiplicity"],r["max_wait"],
              [(c["minimum"],c["reachable"]) for c in r["cases"]],
              result["seconds"],flush=True)
    print("total",perf_counter()-before)


if __name__=="__main__":
    main()
