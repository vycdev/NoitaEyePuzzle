"""Audit conditional harmony power on the fixed paired synthetic ablation."""
from time import perf_counter
import json
import numpy as np
from conditional import harmony
from replay import ROOT, code, draw, edges


def main():
    start = perf_counter()
    g = edges({i: str(i//25)+str(i//5%5)+str(i%5) for i in range(83)})
    cases = []
    for case,z in enumerate(json.loads((ROOT/"power.json").read_text())["cases"],24):
        count = np.bincount(sum([w[1:] for w in draw(case)],[]))
        pair = {}
        for arm in ("first","harmony-pos"):
            c = code((z[arm]["table"]*3)[:83])
            d = harmony(count,g,c)
            pair[arm] = dict(upper=d["upper"],ties=d["ties"],D=d["eye"]["D"],
                             call=d["upper"]<=28 and d["eye"]["numerator"]>0)
        cases.append(pair)
    calls = {a:sum(r[a]["call"] for r in cases) for a in cases[0]}
    result = dict(calls=calls,cases=cases,seconds=perf_counter()-start)
    print(calls,result["seconds"])
    (ROOT/"harmony_power.json").write_text(json.dumps(result,indent=2)+"\n")


if __name__=="__main__":
    main()
