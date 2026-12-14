from screen import inputs,OUT,time,json,random,hashlib
from subprocess import check_output
from collections import Counter
start=time.monotonic()
rows=inputs()[1]
rng=random.Random(int.from_bytes(hashlib.sha256(b'W650|packing|1').digest(),'big'))
shifts=[[rng.randrange(83) for _ in range(14)] for j in range(10)]
stream=[]
pos=[[None]*9 for j in range(10)]
for i,r in enumerate(rows):
    plant=[]
    for j in rng.sample(range(10),10):
        pos[j][i]=len(plant)
        plant.extend((rng.randrange(30)+shifts[j][d])%83 for d,_ in enumerate(r[j::10]))
    stream.extend([len(r),*plant])
stream.extend(x for row in pos for x in row)
stream.extend(x for r in rows for x in [len(r),*r])
lines=check_output(['generated/work_W650/packing'],input=' '.join(map(str,stream)),text=True).splitlines()
res=[list(map(int,l.split())) for l in lines]
obj=dict(rows=res,seconds=time.monotonic()-start)
print(res[:3],len(res),obj['seconds'])
for k in (30,45):print(Counter((r[3],r[5]) for r in res[1:] if r[1]==k))
(OUT/'packing.json').write_text(json.dumps(obj)+'\n')
