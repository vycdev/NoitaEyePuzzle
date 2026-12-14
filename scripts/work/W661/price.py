from time import perf_counter
from collections import Counter
import json
import subprocess
from packet import load,menu,shuffle
from replay import step_bits
from run import OUT

EXE = 'generated/work_W661/price'


def dimension(ends):
    dif = [v^ends[0] for v in ends[1:]]
    d = 0
    while max(dif):
        x = max(dif)
        dif = [min(y,y^x) for y in dif]
        d += 1
    return d


def measure(rows,full=False):
    arms = [(name,b) for name,b in menu(rows) if name[0]=='P' and 'rank' not in name]
    arg = ''.join('9 '+' '.join(b)+'\n' for name,b in arms)
    raw = subprocess.check_output([EXE],input=arg.encode())
    assert len(raw)==256*len(arms)
    scores = []
    for i,(name,bits) in enumerate(arms):
        for j in range(128):
            g = 257+2*j
            pos = 256*i+2*j
            r,s = raw[pos:pos+2]
            scores.append([r,name,g,s])
    best = min(scores)
    for r,name,g,s in (scores if full else [best]):
        bits = dict(arms)[name]
        ends = [step_bits(b,g,s) for b in bits]
        assert dimension(ends)==r
    return best,[e for e in scores if e[0]<=4]


if __name__=='__main__':
    start = perf_counter()
    _,rows = load()
    best,small = measure(rows,True)
    out = {'best':best,'small':small}
    for arm,k in [('N',1),('M',24)]:
        scores = [measure(shuffle(rows,i,k,arm))[0] for i in range(199)]
        out[arm] = dict(scores=scores,hist=Counter(x[0] for x in scores),
                        tails={r:(1+sum(x[0]<=r for x in scores))/200 for r in (3,4)})
        print(arm,out[arm]['hist'],out[arm]['tails'],flush=True)
    out['seconds'] = perf_counter()-start
    (OUT/'price.json').write_text(json.dumps(out,indent=2)+'\n')
