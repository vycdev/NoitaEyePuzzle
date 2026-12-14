from screen import KEY, inputs, OUT, time, json, load_books, encode
from subprocess import check_output
import itertools
start=time.monotonic()
keys=[[r[i] for r in KEY] for i in [0,1]]
keys+=[[x.split('/')[-1] for x in row] for row in keys]
order=sorted(range(10),key=lambda j:KEY[j][2])
books=load_books()
rows=inputs()[1]+[encode(books[lang][2][:97],k) for lang,k in [('EN','FOS'),('FI','FNI')]]
s=' '.join(k for r in keys for k in r)+'\n'+' '.join(map(str,order))+'\n'+' '.join(str(x) for r in rows for x in [len(r),*r])
res=[list(map(int,l.split())) for l in check_output(['generated/work_W650/local'],input=s,text=True).splitlines()]
assert len(res)==11 and all(len(r)==30 for r in res)
assert res[-2][0]==res[-1][1]==97
for i in [0,15]:
    for j in range(0,15,3):
        vec=[r[i+j:i+j+3] for r in res[:9]]
        print(i,j,vec,[sorted(d)[-3] for d in zip(*vec)])
# Directly compare maximum over every rotation with the capacity criterion.
for w in range(2,5):
    for n in range(w,3*w+1):
        for row in itertools.product((0,1),repeat=n):
            cols=[row[j::w] for j in range(w)]
            choices=[[col[d:]+col[:d] for d in range(len(col))] for col in cols]
            cap=[max(next((k for k,x in enumerate(r) if not x),len(r)) for r in rotations) for rotations in choices]
            best=0
            for cs in itertools.product(*choices):
                run=0
                for t in range(n):
                    run=run+1 if cs[t%w][t//w] else 0
                    best=max(best,run)
            assert best==max(min([n-r]+[w*v+(j-r)%w for j,v in enumerate(cap)]) for r in range(w))
obj=dict(rows=res,seconds=time.monotonic()-start)
print(obj['seconds'])
(OUT/'local.json').write_text(json.dumps(obj)+'\n')
