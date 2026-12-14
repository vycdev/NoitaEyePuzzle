from screen import inputs,OUT,time,json,random,hashlib,KEY,SIZE,load_books
from subprocess import check_output
start=time.monotonic()
rows=inputs()[1]
paths=[[a,b,a.split('/')[-1],b.split('/')[-1]] for a,b,_ in KEY]
books=load_books()
for i in range(4):
    rng=random.Random(int.from_bytes(hashlib.sha256(f'W650|wrap|{i}'.encode()).digest(),'big'))
    p=books[['EN','FI'][i%2]][i+1][:SIZE[i]]
    out=[]
    for j in rng.sample(range(10),10):
        col=[(z+ord(paths[j][i][d]))%83 for d,z in enumerate(p[j::10])]
        r=rng.randrange(len(col))
        out+=col[r:]+col[:r]
    rows.append(out)
s=' '.join(k for r in paths for k in r)+'\n'+' '.join(str(x) for r in rows for x in [len(r),*r])
result=[list(map(int,l.split())) for l in check_output(['generated/work_W650/wrap'],input=s,text=True).splitlines()]
assert len(result)==13
for i,r in enumerate(result[9:]): assert r[6*i:6*i+6]==[0]*6
for old,new in zip(json.loads((OUT/'phase.json').read_text())['costs'],result):
    for j in range(4):
        assert all(new[6*j+k]<=old[8*j+z] for k,z in enumerate((0,1,4,5,6,7)))
obj=dict(rows=result,seconds=time.monotonic()-start)
print([sum(col) for col in zip(*result[:9])],[col.count(0) for col in zip(*result[:9])],obj['seconds'])
(OUT/'wrap.json').write_text(json.dumps(obj)+'\n')
