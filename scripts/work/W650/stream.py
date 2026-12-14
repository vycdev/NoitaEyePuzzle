from screen import KEY, inputs, OUT, time, json, SIZE, load_books, random, hashlib
from subprocess import check_output
start=time.monotonic()
rows=list(inputs()[1])
for k,books in enumerate(load_books().values(),1):
    rng=random.Random(int.from_bytes(hashlib.sha256(f'W650|stream|{k}'.encode()).digest(),'big'))
    masks=[[rng.randrange(83) for _ in range(14)] for j in range(10)]
    order=rng.sample(range(10),10)
    for i,n in enumerate(SIZE):
        cols=[list(books[i+1][j:n:10]) for j in range(10)]
        for col in cols:rng.shuffle(col)
        rows.append([(x+masks[j][d])%83 for j in order for d,x in enumerate(cols[j])])
s=' '.join(map(str,sorted(range(10),key=lambda j:KEY[j][2])))+'\n'+' '.join(str(x) for r in rows for x in [len(r),*r])
res=[list(map(int,l.split())) for l in check_output(['generated/work_W650/stream'],input=s,text=True).splitlines()]
assert len(res)==87 and all(x[-3:-1]==[0,0] and x[-1]<=30 for x in res[-2:])
obj=dict(rows=res,seconds=time.monotonic()-start)
print(res[-3:],obj['seconds'])
for col in zip(*res[:-3]): print(min(col),max(col),col.count(0))
(OUT/'stream.json').write_text(json.dumps(obj)+'\n')
