from draws import *
import subprocess,time,resource
P=[(w,a) for w,a in running.PAIRS if a<=w]
def check(lang,book,band,n):
    data=''.join(str(k)+' '+''.join(chr(65+x) for x in book[k])+'\n' for k in band)
    r=subprocess.run([BULK/'groups',str(n)],input=data,text=True,capture_output=True,check=True)
    name=lang+str(band.start)+'-'+str(n)
    (BULK/name).write_text(r.stdout)
    def inverse(g,h,k,i):
        row=list(book[k][i+1:i+98])
        rotated=running.mix(row,P[g])
        assert rotated==audit.scan(row,*P[g],False)
        restored=running.restore(rotated,P[h])
        assert restored==audit.scan(rotated,*P[h],True)
        return sum(a!=b for a,b in zip(row[:n],restored))
    for line in r.stderr.splitlines():
        g,h,k,i,d=map(int,line.split())
        assert inverse(g,h,k,i)==d<=2
    rows=[list(map(int,s.split())) for s in r.stdout.splitlines()]
    assert len(rows)==3306 and len(r.stderr.splitlines())==sum(s[-1] for s in rows)
    for g,h,d,k,i,l,f,j,num in rows:
        assert inverse(g,h,k,i)==d
        if l:
            x=list(book[f][j+1:j+98])
            z=[running.mix(x,P[p]) for p in (g,h)]
            assert next((t for t in range(86) if z[0][t]!=z[1][t]),86)==l
    best=min(rows,key=lambda b:b[2])
    longest=max(rows,key=lambda b:b[5])
    print(name,best,longest,flush=True)
    return dict(name=name,starts=sum(len(book[k])-97 for k in band),
         minimum=best,longest=longest,survivors=len(r.stderr.splitlines()),bulk=pin(BULK/name),
         minima=[r[2] for r in rows],maxima=[r[5] for r in rows])

if __name__=='__main__':
    start=time.process_time()
    books=samples.load_books()
    records=[check(lang,books[lang],band,n) for lang in books for band in DEVELOPMENT for n in (80,86)]
    write(OUT/'groups.json',dict(records=records,cpu=time.process_time()-start,
          native=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime,groups=P))
