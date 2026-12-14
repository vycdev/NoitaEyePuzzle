from screen import KEY, OUT, inputs, SIZE, json, time, random, hashlib
from subprocess import check_output
start=time.monotonic()
paths=[[a,b,a.split('/')[-1],b.split('/')[-1]] for a,b,_ in KEY]
rows=list(inputs()[1])
for f in range(4):
    rng=random.Random(int.from_bytes(hashlib.sha256(f'W650|phase|{f}'.encode()).digest(),'big'))
    for mode in range(4):
        n=SIZE[2*f+mode%2]
        row=[]
        for j in rng.sample(range(10),10):
            h=len(range(j,n,10))
            key=paths[j][f]
            phase=[0,len(key)-h,rng.randrange(len(key)),rng.randrange(len(key))][mode]
            d,s=(rng.choice([-1,1]),rng.choice([-1,1])) if mode==3 else (1,1)
            row.extend((rng.randrange(30)+s*ord(key[(phase+d*y)%len(key)]))%83 for y in range(h))
        rows.append(row)
stream=' '.join(k for r in paths for k in r)+'\n'+'\n'.join(' '.join(map(str,[len(row),*row])) for row in rows)
lines=check_output(['generated/work_W650/phase'],input=stream,text=True).splitlines()
assert len(lines)==len(rows)
data=[list(map(int,l.split())) for l in lines]
for i,r in enumerate(data[9:]):
    assert r[2*i:2*i+2]==[0,0] and r[32:]==[0]*4
obj=dict(costs=data[:9],positive=len(data)-9,seconds=time.monotonic()-start)
print(obj['seconds'])
for i,(a,b) in enumerate(zip(*[iter(zip(*data[:9]))]*2)):
    print(i,sum(a),sum(b),a.count(0),b.count(0))
(OUT/'phase.json').write_text(json.dumps(obj)+'\n')
