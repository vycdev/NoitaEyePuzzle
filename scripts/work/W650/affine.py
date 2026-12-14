from screen import inputs,OUT,time,json,random,hashlib
from subprocess import Popen,PIPE
from collections import Counter
start=time.monotonic()
rows=inputs()[1]
rng=random.Random(int.from_bytes(hashlib.sha256(b'W650|affine|1').digest(),'big'))
shifts=[[rng.randrange(83) for _ in range(14)] for j in range(10)]
palette=json.loads((OUT/'punctuation.json').read_text())['palettes'][0]
assert len(palette)==39
stream=[39,*palette]
for r in rows:
    pos=[None]*10
    plant=[]
    for j in rng.sample(range(10),10):
        pos[j]=len(plant)
        plant.extend((rng.choice(palette)+shifts[j][d])*pow(67,-1,83)%83 for d,_ in enumerate(r[j::10]))
    stream.extend([len(r),*plant,*pos])
stream.extend(x for r in rows for x in [len(r),*r])
proc=Popen(['generated/work_W650/affine'],stdin=PIPE,stdout=PIPE,text=True)
proc.stdin.write(' '.join(map(str,stream))+'\n');proc.stdin.close()
res=[]
for l in proc.stdout:
    row=list(map(int,l.split()))
    res.append(row)
    if row[1]==1 or row[1]%10==0 or row[5]:print(row,round(time.monotonic()-start,2),flush=True)
assert proc.wait()==0
obj=dict(rows=res,seconds=time.monotonic()-start)
print(len(res),Counter((r[5],r[8]>0) for r in res[2:]),obj['seconds'])
(OUT/'affine.json').write_text(json.dumps(obj)+'\n')
