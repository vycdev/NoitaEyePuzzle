"""Use unspent CPU to resolve only capped 64-clock proof branches."""
import json
import subprocess
from prefix import inputs
from shared import *

def renew(which):
    start=limit()
    info=json.loads((OUT/f'prefix{which}.json').read_text())
    stream=''.join(info['prefix'])
    todo=[]
    for i in range(1681*12):
        req=sum(1<<j for j in range(5) if stream[i*5+j]=='2')
        if req:todo.append((i,req))
    left=1460-info['child_cpu_s']-info['cpu_s']
    out=list(stream)
    stats=[]
    if todo and left>0:
        data=eyes()
        assert list(data)==info['order']
        run=subprocess.run([TMP/('prefix'+which),'64','5000000000',str(left)],
                     input=inputs(data.values(),todo),capture_output=True,text=True)
        assert run.returncode in (0,2)
        for row in run.stdout.splitlines():
            i,code,large,small,cpu=row.split()
            i=int(i)
            for k in range(5):
                s=(int(code)>>(2*k))&3
                if s!=3:
                    assert out[5*i+k]=='2'
                    out[5*i+k]=str(s)
            stats.append(dict(group=i,code=int(code),projected_cumulative=int(large),
                              exact_cumulative=int(small),cpu_cpp_cumulative=float(cpu)))
    print(which,todo,stats,flush=True)
    save('renew'+which,dict(request=todo,rows=stats,status=[''.join(out[t*8405:(t+1)*8405]) for t in range(12)]),start)

if __name__=='__main__': renew(sys.argv[1])
