"""Both-chart degree filter on synthetic permutations with only fixed sorted margins."""
from collections import Counter
from native import compile_helper
import subprocess
import time
import trial
import audit
from support import signed_index


def main():
    start=time.perf_counter()
    target = compile_helper('wide')
    packet=[r[2:] for r in audit.carriers()]
    edges={(a,b) for r in packet for a,b in zip(r[::2],r[1::2])}
    targets=[sorted(sum(t[j]==rank for t in edges) for rank in range(83)) for j in (0,1)]
    assert [t.count(0) for t in targets]==[1,0] and [t.count(1) for t in targets]==[0,2]
    totals=[Counter(),Counter()]
    work=[Counter(),Counter()]
    printed={signed_index('D',k) for k in (5555,4649,-4649,9194,-9194)}
    result=dict(targets=targets,printed={})
    count=0
    with subprocess.Popen([str(target)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        proc.stdin.write(' '.join(map(str,sum(targets,[])))+'\n')
        proc.stdin.close()
        result['tiny']=int(proc.stdout.readline())
        for line in proc.stdout:
            k,*data=map(int,line.split())
            assert k==count and len(data)==12
            count+=1
            if k in printed:
                result['printed'][k]=data
            for j in range(2):
                a,sa,va,b,sb,vb=data[6*j:6*j+6]
                if max(a,b)<3:
                    assert (a==2)==(b==2)
                    if k in printed:
                        assert a!=2
                totals[j][str(a)+str(b)]+=1
                work[j].update(states=sa+sb,nodes=va+vb)
            if count%250==0:
                print(count,totals,round(time.perf_counter()-start,2),flush=True)
    assert proc.returncode==0
    result.update(count=count,totals=totals,work=work,seconds=time.perf_counter()-start)
    trial.save(trial.OUT/'wide.json',result)
    print(result)


if __name__=='__main__':
    main()
