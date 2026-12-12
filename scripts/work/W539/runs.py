"""Audit the full run-limited tree by counting pruned legal completions."""
from order import fib
from screen import OUT, demands, eyes, it, json, plant, time
import subprocess
import sys


def run(x,order,k,reverse):
    inputs = [reverse,len(order),k,len(x),*order]
    for row in x:
        inputs.extend([len(row),*row])
    proc = subprocess.run(['generated/work_W539/runs'],text=True,capture_output=True,
                          input=' '.join(map(str,inputs))+'\n',timeout=1660 if len(order)==112 else 1210,check=True)
    if proc.stdout.strip()=='TIMEOUT':
        return None
    data = [list(map(int,row.split())) for row in proc.stdout.splitlines()]
    assert len(data)==len(order)
    for n,(a,b,live,*_) in enumerate(data,1):
        assert sorted(order[:n])==list(range(a,b+1))
        total = live
        for l,r,_,*groups in data[:n]:
            # Extend each end by alternating or repeating its existing run.
            # No rejection at depth 1, so left and right extensions are independent.
            for j,count in enumerate(groups):
                if count:
                    assert l<r
                    total += count*fib(l-a+2-(j&1))*fib(b-r+2-(j>>1))
        assert total==fib(n+1),(total,n,fib(n+1))
    return data


def controls(reverse):
    checks = []
    for k,w in [(27,'FBF'),(30,'FFBB')]:
        x,_ = plant(k,w,0)
        order = [22,23,21,24,20,19,25,26,18,17,27,28,29,30]
        y = [r[17:32] for r in x]
        scores = []
        for v in it.product('FB',repeat=len(order)):
            seq = ''.join(v)
            if 'FFF' not in seq and 'BBB' not in seq:
                ds = demands(y,seq)
                scores.append(len({a for a,b,i,t,j in ds if j>=0}))
        assert len(scores)==2*fib(len(order)+1)
        for limit in sorted(set(scores)):
            live = run(x,order,limit,reverse)[-1][2]
            assert 2*live==sum(s<=limit for s in scores)
        assert run(x,list(range(24)),k,reverse)[-1][2]>0
        checks.append([len(scores),min(scores),max(scores)])
    return checks


if __name__=='__main__':
    rev = int(sys.argv[1])
    start = time.perf_counter()
    checks = controls(rev)
    prefix = "suffix_" if "--suffix" in sys.argv else ""
    order = json.loads((OUT/(prefix+"order.json")).read_text())['order']
    print(checks,order[:64],flush=True)
    t = time.perf_counter()
    counts = run(eyes(),order,30,rev)
    elapsed = time.perf_counter()-t
    if counts:
        stop = next((i for i,row in enumerate(counts,1) if not row[2]),None)
        print(stop,counts[45:stop],elapsed,flush=True)
    else:
        stop = None
    (OUT/f'{prefix}runs{rev}.json').write_text(json.dumps(dict(seconds=time.perf_counter()-start,
                      search=elapsed,controls=checks,stop=stop,counts=counts))+'\n')
