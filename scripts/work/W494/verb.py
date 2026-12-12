"""Run from repository root with python3 -B scripts/work/W494/verb.py."""
import json
import os
from pathlib import Path
import subprocess
import time
import trial as t
import support
from audit import OLD

work=Path('generated/work_W494').resolve()
for name in ('tmp','cache'):
    (work/name).mkdir(parents=True,exist_ok=True)
os.environ['TMPDIR']=str(work/'tmp')
os.environ['CLANG_MODULE_CACHE_PATH']=str(work/'cache')
exe=work/'census'
compiler=os.environ.get('CXX','/Library/Developer/CommandLineTools/usr/bin/clang++')
subprocess.run([compiler,'-O3','-std=c++17','scripts/work/W494/verb.cpp','-o',str(exe)],check=True)
cases=[]
prefix=t.B[:-5]
for text in t.verse():
    s=t.inverse(text,'AB+')
    cases.append(([s],t.B))
for n in range(6):
    cases.append(([list(range(83)),list(range(82,-1,-1))],prefix+'ÅÄÖZA'[:n]))
packet=[row[2:] for row in t.inputs()]
cases.extend([(packet,OLD),(packet,t.B)])
values=[t.ABC.index(c)+1 for c in prefix]+[len(cases)]
for rows,key in cases:
    values.extend([len(rows),len(key)]+[t.ABC.index(c)+1 for c in key[22:]])
    for s in rows:
        values.extend([len(s),*s])
    total=list(map(sum,zip(*(support.trace(s,key) for s in rows))))
    values.extend(total+support.measures(total)[1:])
start=time.perf_counter()
p=subprocess.Popen([str(exe)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
p.stdin.write(' '.join(map(str,values))+'\n')
p.stdin.close()
assert p.stdout.readline().strip()==f'controls {len(cases)}'
result=[]
for n in range(6):
    buckets=[]
    for j in range(6):
        a,b,*pairs=p.stdout.readline().split()
        assert (int(a),int(b))==(n,j)
        h=dict(tuple(map(int,pair.split('='))) for pair in pairs)
        assert sum(h.values())==29**n
        buckets.append(h)
    result.append(buckets)
    print(n,list(map(min,buckets)),round(time.perf_counter()-start,3),flush=True)
assert p.wait()==0
(t.OUT/'verb.json').write_text(json.dumps(dict(seconds=time.perf_counter()-start,buckets=result))+'\n')
exe.unlink()
