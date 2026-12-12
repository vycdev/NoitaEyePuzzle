"""Fresh increased-resolution reference; no changes to primary statistics."""
from collections import Counter
import json
import time
from screen import OUT, read, score, shuffle, rng, holm, FACT, IDEA


def main():
    start=time.monotonic()
    p=read()
    obs=score(p)
    assert obs==json.loads((OUT/'screen.json').read_text())['obs']
    h={k:[Counter() for _ in range(3)] for k in obs}
    for i in range(19999):
        for k,row in score(shuffle(p,rng('fine',i))).items():
            for n,c in zip(row,h[k]):
                c[n]+=1
    tails={k+'/'+o:(1+sum(v for z,v in counts.items() if z>=m))/20000
           for k,line in obs.items() for o,m,counts in zip((FACT,IDEA,'best'),line,h[k])}
    adj=holm(tails)
    print([(k,u,adj[k]) for k,u in tails.items() if u<.1])
    (OUT/'fine.json').write_text(json.dumps(dict(hist=h,p=tails,holm=adj),indent=2)+'\n')
    print(time.monotonic()-start)


if __name__=='__main__':
    main()
