"""Additional implementation check, no extra node budget or reclassification."""
from fast import run
from local import candidates, by_tuples, by_values, OUT
import time, json
from collections import Counter

def main():
    start=time.monotonic()
    cases=[case for j,i,t,case in candidates()]
    counts=Counter()
    for case,(x,n,y,m) in zip(cases,run(cases)):
        if max(n,m)>50:
            continue
        assert by_tuples(case)==(bool(x),n)
        assert by_values(case)==(bool(y),m)
        counts[str(bool(x))]+=1
    doc=dict(ceiling=50,matched=counts,seconds=time.monotonic()-start)
    print(doc)
    (OUT/'compare.json').write_text(json.dumps(doc,indent=2)+'\n')

if __name__=='__main__':main()
