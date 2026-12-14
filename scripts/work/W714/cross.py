from verify import build
from inputs import OUT,TMP,cells,save
import time,subprocess,json

exe = build('cross')
start = time.perf_counter()
prior = json.loads((OUT/'two.json').read_text())['cells']
rows = {}
proc = subprocess.Popen([exe,'1'],cwd=TMP,stdout=subprocess.PIPE,text=True)
for line in proc.stdout:
    l,c,p,v,z,s,*ways = map(int,line.split())
    name = list(cells())[c].name+'-'+('EN','FI')[l]
    assert ways==prior[name][('E1','E4')[p]]
    if p:
        assert v==prior[name]['visits'] and (not prior[name]['found'] or s)
        rows[name] = dict(visits=v,joins=z,weaker_support=s)
    print(name,p,v,z,s,flush=True)
assert proc.wait()==0 and len(rows)==24
save('cross',dict(cells=rows,checks=128*64,seconds=time.perf_counter()-start))
