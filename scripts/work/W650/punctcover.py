from screen import inputs,OUT,time,json,random,hashlib
from subprocess import Popen,PIPE
start=time.monotonic()
rows=inputs()[1]
rng=random.Random(int.from_bytes(hashlib.sha256(b'W650|punctcover|1').digest(),'big'))
shifts=[[rng.randrange(83) for _ in range(14)] for j in range(10)]
palette=json.loads((OUT/'punctuation.json').read_text())['palettes'][0]
assert len(palette)==39
stream=[39,*palette]
pos=[[None]*9 for j in range(10)]
for i,r in enumerate(rows):
    plant=[]
    for j in rng.sample(range(10),10):
        pos[j][i]=len(plant)
        plant.extend((rng.choice(palette)+shifts[j][d])%83 for d,_ in enumerate(r[j::10]))
    stream.extend([len(r),*plant])
stream.extend(x for row in pos for x in row)
stream.extend(x for r in rows for x in [len(r),*r])
proc=Popen(['generated/work_W650/punctcover'],stdin=PIPE,stdout=PIPE,text=True)
proc.stdin.write(' '.join(map(str,stream))+'\n');proc.stdin.close()
res=[]
for l in proc.stdout:
    row=list(map(int,l.split()))
    res.append(row)
    print(row,round(time.monotonic()-start,2),flush=True)
assert proc.wait()==0
obj=dict(rows=res,seconds=time.monotonic()-start)
(OUT/'punctcover.json').write_text(json.dumps(obj)+'\n')
