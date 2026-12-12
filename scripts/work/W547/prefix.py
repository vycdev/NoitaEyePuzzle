from base import *
from replay import windows,parse
from free import joined
from itertools import product
from time import perf_counter
import subprocess
start=perf_counter()
cases=list(windows())
path=D/'prefix.in'
with path.open('w') as f:
    print(len(cases),file=f)
    for p,j,shape,z in cases:
        lo=0
        for n in shape:
            print(n,*z[lo:lo+n],file=f)
            lo+=n
    for src in [parse(),joined()]:
        for l,k,v in product(LANG,[1,2],[0,1]):
            for lines in src[l]:
                cuts=list(accumulate(map(len,lines),initial=0))
                print(len(cuts),*cuts,file=f)
                seq=[w[:1]+'_'+w[-k:] for line in lines for w in (reversed(line) if v else line)]
                table={word:i for i,word in enumerate(sorted(set(seq)))}
                print(len(seq),*(table[t] for t in seq),file=f)
mixed=json.loads((O/'mixed.json').read_text())['stats']
stats={}
with path.open() as f:
    run=subprocess.Popen([D/'prefix'],stdin=f,stdout=subprocess.PIPE,text=True)
    for i,line in enumerate(run.stdout):
        key=list(mixed)[i]
        stats[key]=list(map(int,line.split()))
        assert stats[key][-1]==mixed[key][-1]
        if i%25==24:print(i,[sum(q[h] for q in list(stats.values())[-25:]) for h in range(3)],flush=True)
    assert run.wait()==0 and len(stats)==400
save('prefix.json',dict(stats=stats,bulk=receipt(path),seconds=perf_counter()-start))
