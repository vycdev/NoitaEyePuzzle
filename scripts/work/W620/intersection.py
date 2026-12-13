from check import *
import subprocess

start=time.monotonic()
rows={}
for k in (11,12):
    inp=[k]+[x for w in labels() for x in [len(w),*w]]
    s=subprocess.check_output([BULK/'intersection'],input=' '.join(map(str,inp)),text=True,timeout=1200)
    row=list(map(int,s.split()))
    assert row[1]==288*json.loads((OUT/'rank.json').read_text())['len'+str(k)][2]
    rows[str(k)]=row
    print(k,row,time.monotonic()-start)
rows['seconds']=time.monotonic()-start
(OUT/'intersection.json').write_text(json.dumps(rows)+'\n')
