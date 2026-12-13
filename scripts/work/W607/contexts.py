from trial import OUT
from audit import wire
import time,subprocess,json
tic=time.perf_counter()
s=[x for y in wire()[1] for x in [len(y)]+y]
lines=subprocess.check_output(['generated/work_W607/contexts'],input=' '.join(map(str,s)),text=True)
v=[{str(i):n for i,n in enumerate(map(int,l.split())) if n} for l in lines.splitlines()]
assert v[0]==json.loads((OUT/'lag.json').read_text())[0]
assert [sum(n for i,n in r.items() if int(i)<=20) for r in v[2:]]==[w[0] for w in json.loads((OUT/'states.json').read_text())[:2]]
print([(min(map(int,r)),max(map(int,r)),sum(n for i,n in r.items() if int(i)<=20)) for r in v],time.perf_counter()-tic)
(OUT/'contexts.json').write_text(json.dumps(v))
