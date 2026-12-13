"""Both engines check all two-panel omission cases."""
import time,subprocess,sys,json
import crib as c
from replay import controls,raw
from strict import independent
arm=sys.argv[1]
start=time.monotonic()
rows,a,bs=controls(0,'E',raw())
x=c.eyes()
s=''.join(' '.join(map(str,[len(y)]+y))+'\n' for y in x)+'\n'.join(a+b for b in bs)+'\n'
cmd=['generated/work_W615/defect']+([] if arm=='index' else ['tuple'])
out={}
pairs=set()
result=subprocess.check_output(cmd,input=s,text=True,timeout=1190)
for line in result.splitlines():
    if line.startswith('done'):
        pairs.add(line)
        continue
    u,v,h,i,j,*w=map(int,line.split())
    key=f'{c.NAMES[u]}{c.NAMES[v]}_{h}_{i}_{j}'
    t=''.join(z for k,z in enumerate(a+bs[h]) if k not in (i,j))
    y=x[u]+x[v]
    if w:
        assert len(w)==len(set(w))==len(t) and sorted(w)==w
        assert c.code(t)==c.code([y[k] for k in w])
    out[key]=w
assert len(pairs)==72
print(arm,len(out),sum(bool(w) for w in out.values()),time.monotonic()-start,flush=True)
d=dict(hits=out,seconds=time.monotonic()-start)
(c.OUT/('defect_'+arm+'.json')).write_text(json.dumps(d,indent=1)+'\n')
