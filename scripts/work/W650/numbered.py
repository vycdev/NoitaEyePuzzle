from screen import inputs,KEY,OUT,SIZE,json,time,random,hashlib
from subprocess import check_output
start=time.monotonic()
for i in [0,1]:
    for basename in [0,1]:
        masks=[r[i].split('/')[-1] if basename else r[i] for r in KEY[:9]]
        assert len(set(map(len,masks)))==1 and len(masks[0])>=15
        assert sum(len(set(x))>1 for x in zip(*masks))==1
rng=random.Random(int.from_bytes(hashlib.sha256(b'W650|numbered|1').digest(),'big'))
order=rng.sample(range(10),10)
plant=[]
for n in SIZE:
    plant.append([(rng.randrange(30)+ord(KEY[j][1].split('/')[-1][d]))%83
                  for j in order for d,_ in enumerate(range(j,n,10))])
s=' '.join(str(x) for r in [*inputs()[1],*plant] for x in [len(r),*r])
res=[list(map(int,l.split())) for l in check_output(['generated/work_W650/numbered'],input=s,text=True).splitlines()]
assert len(res)==2 and all(r[9]==3024000 for r in res)
assert res[1][3:5]==[0,0] and res[1][5]<=30
obj=dict(bounds=res,seconds=time.monotonic()-start)
print(obj)
(OUT/'numbered.json').write_text(json.dumps(obj)+'\n')
