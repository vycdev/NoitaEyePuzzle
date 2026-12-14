"""G. Each central target is forced by the maximum extent of the two ends."""
import json
import subprocess
import sys
from time import perf_counter

from cycle import build, order, scan, controls, setup
from screen import OUT, save, scalar


def middle(alt):
    outer = json.loads((OUT/"breaks.json").read_text())["panels"]
    limits = {r["panel"]:r for r in outer}
    words = []
    for key,w in setup(alt):
        panel, chart, sign = key
        r = limits[panel]
        assert len(w)==r["n"]
        if not alt:
            v = w[::sign]
            middle = v[r["prefix"]:len(v)-r["suffix"]][::sign]
        else:
            left,right = r["prefix"],r["suffix"]
            if sign < 0:
                left,right = right,left
            middle = tuple(x for j,x in enumerate(w) if j>=left and len(w)-j>right)
        assert len(middle)==r["exempt_at_least"]>0
        words.append((key,middle))
    return words


def main():
    name = sys.argv[1]
    assert name in ("orbit","reverse")
    t = perf_counter()
    exe = build(name)
    cert = order()
    totals,jobs = controls()
    subprocess.run([exe], input=jobs, text=True, check=True)
    print("verified", totals, flush=True)
    alt = name=="reverse"
    assert middle(False)==middle(True)
    keys,words = zip(*middle(alt))
    for mode,sampler in enumerate("FR"):
        actual = [w[::-1] if alt else w for w in words]
        report = scan(exe, keys, actual, mode)
        report.update(order=cert, controls=totals, unique=len(set(actual)))
        save(name+"Middle"+sampler+".json",report)
        print(name,sampler,report["gap"],report["seconds"],
              sum(c["depth"]==c["length"] for c in report["cases"]),flush=True)
    print("total",perf_counter()-t)


if __name__=="__main__":
    main()
