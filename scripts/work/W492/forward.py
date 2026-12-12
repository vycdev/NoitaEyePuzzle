from controls import OUT,WORK,t,stream,reverse
from pathlib import Path
import subprocess,json
toys=json.loads((OUT/'toys.json').read_text())
hy=json.loads((OUT/'hybrid.json').read_text())
ids=[k for k in hy if toys[k]['joint']['status']=='UNSAT' and toys[k]['split']['status']=='SAT']
assert len(ids)==9
jobs=dict(t.toy_jobs())
subprocess.run(['clang++','-O3','-std=c++17',Path(__file__).with_suffix('.cpp'),'-o',WORK/'forward'],check=True)
out={}
for k in ids:
    checks=[]
    for j in (jobs[k],reverse(jobs[k])):
        sat,num,second,cpu=subprocess.check_output([WORK/'forward'],input=stream([j]),text=True).split()
        assert bool(int(sat))==bool(hy[k]['moves']['signatures'])
        assert int(sat) or int(num)==6*176**2
        assert float(cpu)<60
        checks.append(dict(sat=bool(int(sat)),first=int(num),second=int(second),cpu=float(cpu)))
    out[k]=checks
(OUT/'forward.json').write_text(json.dumps(out,indent=1)+'\n')
