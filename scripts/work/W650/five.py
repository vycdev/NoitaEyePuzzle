from screen import inputs,KEY,OUT,SIZE,json,time,random,hashlib
from subprocess import check_output
start=time.monotonic()
rng=random.Random(int.from_bytes(hashlib.sha256(b'W650|five|1').digest(),'big'))
plant=[]
for n in SIZE:
    plant.append([(rng.randrange(30)+ord(KEY[j][1].split('/')[-1][d]))%83
                  for j in rng.sample(range(10),10) for d,_ in enumerate(range(j,n,10))])
s=' '.join(str(x) for r in [*inputs()[1],*plant] for x in [len(r),*r])
res=[list(map(int,l.split())) for l in check_output(['generated/work_W650/five'],input=s,text=True).splitlines()]
obj=dict(audit=res,seconds=time.monotonic()-start)
print(obj)
(OUT/'five.json').write_text(json.dumps(obj)+'\n')
