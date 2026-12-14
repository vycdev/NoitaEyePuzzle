from screen import inputs,OUT,time,json,random,hashlib
from subprocess import Popen,PIPE
start=time.monotonic()
rows=inputs()[1]
rng=random.Random(int.from_bytes(hashlib.sha256(b'W650|boundary|1').digest(),'big'))
shifts=[[rng.randrange(83) for _ in range(14)] for j in range(10)]
stream=[]
for r in rows:
    pos=[None]*10
    plant=[]
    for j in rng.sample(range(10),10):
        pos[j]=len(plant)
        plant.extend((rng.randrange(45)+shifts[j][d])*pow(31,-1,83)%83 for d,_ in enumerate(r[j::10]))
    stream.extend([len(r),*plant,*pos])
stream.extend(x for r in rows for x in [len(r),*r])
proc=Popen(['generated/work_W650/boundary'],stdin=PIPE,stdout=PIPE,text=True)
proc.stdin.write(' '.join(map(str,stream))+'\n')
proc.stdin.close()
res=[];excluded={}
for l in proc.stdout:
    row=list(map(int,l.split()))
    res.append(row)
    if row[2]==8 and len(res)>=7:
        a,b=row[:2]
        seq=res[-7:]
        if all(r[:2]==[a,b] and r[3:5]==[0,0] for r in seq):
            assert [r[2] for r in seq]==[0,1,2,5,6,7,8]
            excluded[a]=b
            print(a,b,len(res),round(time.monotonic()-start,2),flush=True)
assert proc.wait()==0
obj=dict(rows=res,excluded=excluded,seconds=time.monotonic()-start)
print(len(excluded),len(res),sum(-1 in r for r in res),obj['seconds'])
(OUT/'boundary.json').write_text(json.dumps(obj)+'\n')
