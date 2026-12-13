import time,subprocess,json
from collections import Counter
import crib as c
start=time.monotonic()
rows=dict(zip(c.NAMES,c.eyes()))
a,bs=c.texts()
b=bs[2]
t=''.join(v[0] if v in a and v in b and (j>=11 or a.index(v)==j) else '-' for j,v in enumerate(a+b))
missing=[i for i,v in enumerate(t) if v=='-']
out={}
for k,l in [('E1','W2'),('E4','E3')]:
    y=rows[k]+rows[l]
    result=subprocess.check_output(['generated/work_W615/spacers'],input=' '.join(map(str,[len(y)]+y+[t])),text=True).strip()
    assert len(result)==32768
    out[k+l]=dict(counts=Counter(bin(i).count('1') for i,z in enumerate(result) if z=='1'),
                  single=[j for i,j in enumerate(missing) if result[1<<i]=='0'])
    print(k+l,out[k+l],flush=True)
    file=c.OUT/'restore.json'
    if file.exists():
        d=json.loads(file.read_text())[k+l]
        for i,z in enumerate(result):
            ids={j for h,j in enumerate(missing) if i>>h&1}
            assert (z=='1')==any(ids<=set(s) for s in d['maximal'])
            assert (z=='0')==any(set(s)<=ids for s in d['breaks'])
out['seconds']=time.monotonic()-start
(c.OUT/'spacers.json').write_text(json.dumps(out,indent=1)+'\n')
