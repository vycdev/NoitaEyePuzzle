from screen import SIZE, OUT, time, json, random, hashlib
from subprocess import check_output
start=time.monotonic()
rng=random.Random(int.from_bytes(hashlib.sha256(b'W650|tuples|1').digest(),'big'))
shifts=[[rng.randrange(83) for _ in range(14)] for j in range(10)]
stream=[]
for n in SIZE:
    plant=[]
    for j in rng.sample(range(10),10):
        plant.extend((rng.randrange(30)+shifts[j][d])%83 for d,_ in enumerate(range(j,n,10)))
    stream.extend([n,*plant])
lines=check_output(['generated/work_W650/control'],input=' '.join(map(str,stream)),text=True).splitlines()
res=[list(map(int,l.split())) for l in lines]
orig=json.loads((OUT/'cover.json').read_text())['rows']
for i,k in enumerate([30,45]):
    assert res[3*i]==[r[4] for r in orig if r[0]==1 and r[1]==k and r[2]!=-1]
obj=dict(rows=res,seconds=time.monotonic()-start)
print(obj)
(OUT/'control.json').write_text(json.dumps(obj)+'\n')
