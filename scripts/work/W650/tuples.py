from screen import inputs,OUT,time,json,random,hashlib
from subprocess import check_output
start=time.monotonic()
rows=inputs()[1]
rng=random.Random(int.from_bytes(hashlib.sha256(b'W650|tuples|1').digest(),'big'))
shifts=[[rng.randrange(83) for _ in range(14)] for j in range(10)]
stream=[x for r in rows for x in [len(r),*r,*([-1]*10)]]
for r in rows:
    pos=[None]*10
    plant=[]
    for j in rng.sample(range(10),10):
        pos[j]=len(plant)
        plant.extend((rng.randrange(30)+shifts[j][d])%83 for d,_ in enumerate(r[j::10]))
    stream.extend([len(r),*plant,*pos])
lines=check_output(['generated/work_W650/cover'],input=' '.join(map(str,stream)),text=True).splitlines()
res=[list(map(int,l.split())) for l in lines]
assert len(res)==32
obj=dict(rows=res,seconds=time.monotonic()-start)
print(*res,sep='\n');print(obj['seconds'])
(OUT/'cover.json').write_text(json.dumps(obj)+'\n')
