from verify import build
from inputs import OUT,TMP,save,cells
import time, json, subprocess

exe = build('certify')
r = json.loads((OUT/'frontier.json').read_text())['cells']
names = [c.name+'-'+lang for lang in ('EN','FI') for c in cells()]
start = time.perf_counter()
p = subprocess.Popen([exe],cwd=TMP,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
for k in names:
    assert not r[k]['cap']
    print(r[k]['joint'],r[k]['E1_with_20'],file=p.stdin)
p.stdin.close()
rows = {}
for row in p.stdout:
    l,c,j,f,v,n,blocks = map(int,row.split())
    k = names[l*12+c]
    print(k,j,f,v,n,blocks,flush=True)
    assert (j,f)==(r[k]['joint'],r[k]['E1_with_20'])
    rows[k] = dict(t=j,f=f,visits=v,joins=n,blocks=blocks)
assert p.wait()==0 and len(rows)==len(names)
save('certify',dict(cells=rows,seconds=time.perf_counter()-start))
