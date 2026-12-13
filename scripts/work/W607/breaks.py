from trial import OUT
from audit import wire
import subprocess,json,time
tic=time.perf_counter()
F=json.loads((OUT/'rare.json').read_text())['fronts']
H=json.loads((OUT/'edits.json').read_text())['broken']
s=[]
for f,h,y in zip(F,H,wire()[1]):
    assert all(v<=h[k] for k,v in enumerate(f))
    s.extend([len(f),*f,len(h),*h,len(y),*y])
out=subprocess.check_output(['generated/work_W607/breaks'],input=' '.join(map(str,s)),text=True)
v=[list(map(int,l.split())) for l in out.splitlines()]
print(v[:15],len(v),time.perf_counter()-tic)
(OUT/'breaks.json').write_text(json.dumps(v))
