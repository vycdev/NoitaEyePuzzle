from screen import inputs,OUT,time,json
from subprocess import Popen,PIPE
start=time.monotonic()
rows=inputs()[1]
s=' '.join(str(x) for r in rows for x in [len(r),*r])
proc=Popen(['generated/work_W650/deficit'],stdin=PIPE,stdout=PIPE,text=True)
proc.stdin.write(s+'\n');proc.stdin.close()
res=[]
for l in proc.stdout:
    row=list(map(int,l.split()))
    res.append(row)
    if row[2] or row[4] or row[0]==8:print(row,round(time.monotonic()-start,2),flush=True)
assert proc.wait()==0
obj=dict(rows=res,seconds=time.monotonic()-start)
print(obj['seconds'])
(OUT/'deficit.json').write_text(json.dumps(obj)+'\n')
