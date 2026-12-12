"""Unfiltered proposals, before any exact-tree conditioning."""
import math
import statistics
import time
from vacuous import runs
import json
from match import OUT, load_corpus, draw


def main():
    start=time.monotonic()
    rows=load_corpus()
    result={}
    expected=json.loads((OUT/"exact.json").read_text())
    for arm,n in [("N",999),("tree",10000)]:
        counts=[]
        for k in range(n):
            packet=draw(rows,arm,k)
            sizes=[len(runs(row[24:])) for row in packet]
            if arm=="N":
                assert sizes==[sum(len(set(row[j:j+30]))==30 for j in range(24,len(row)-29))
                               for row in packet]
            counts.append((sum(sizes)**2-sum(x*x for x in sizes))//2)
        mean=statistics.mean(counts)
        se=statistics.stdev(counts)/math.sqrt(n)
        if arm=="N":
            assert mean==expected["mean_draws"][-1]
        result[arm]=dict(mean=mean,se=se,maximum=max(counts),positive=sum(x>0 for x in counts))
    result["seconds"]=time.monotonic()-start
    print(result)
    (OUT/"dispersion.json").write_text(json.dumps(result)+"\n")


if __name__=="__main__":
    main()
