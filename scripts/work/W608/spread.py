from draws import *
import subprocess,resource,time

def direct(x,w,a,j,y):
    # Every substitution at source position j changes just the rank j-a mod w.
    row=running.mix(x,(w,a))
    u=(j-a)%w
    assert row[u]==x[j]!=y
    row[u]=y
    back=audit.scan(row,w,a,True)
    assert running.mix(back,(w,a))==row
    n=len(x)//w*w
    return (sum(b!=c for b,c in zip(x,back)),x[n-w:n]!=back[n-w:n],x[n:]!=back[n:])

def reference(x,w,j,y):
    d=(j+1)*(y-x[j])
    errs=1
    last=False
    clip=False
    for i in range(w,len(x),w):
        part=x[i:i+w]
        rot=d%len(part)
        rival=part[-rot:]+part[:-rot]
        errs+=sum(u!=v for u,v in zip(part,rival))
        if len(part)==w:
            last=part!=rival
        else:
            clip=part!=rival
        d=rot*sum(part)-len(part)*sum(part[len(part)-rot:])
    return errs,last,clip

def check(lang,book,band):
    size=26 if lang=='EN' else 29
    data=''.join(str(k)+' '+''.join(chr(65+x) for x in book[k])+'\n' for k in band)
    r=subprocess.run([BULK/'spread',str(size)],input=data,text=True,capture_output=True,check=True)
    records=[]
    for line in r.stdout.splitlines():
        w,n,best,k,i,j,y,full,tail,revive,*hist=map(int,line.split())
        assert sum(hist)==sum(len(book[t])-n+1 for t in band)*w*(size-1)
        assert best==max(j for j,v in enumerate(hist) if v)
        x=list(book[k][i+1:i+n])
        for a in range(1,9):
            assert direct(x,w,a,j,y)==reference(x,w,j,y)
        assert reference(x,w,j,y)[0]==best
        records.append(dict(w=w,n=n,best=best,example=[k,i,j,y],full=full,tail=tail,
                            revive=revive,hist=hist))
    print(lang,band.start,len(records),flush=True)
    return dict(lang=lang,start=band.start,records=records)

if __name__=='__main__':
    start=time.process_time()
    books=samples.load_books()
    checks=0
    for c in generate(books,'development',False):
        for row in c['plain']:
            x=row[1:]
            for w in range(5,13):
                for a in range(1,9):
                    for d in range(1,w+1):
                        y=x[0]+d if x[0]+d<26 else x[0]+d-w*(1+(x[0]+d-26)//w)
                        if y==x[0]:y-=w
                        assert 0<=y<26 and y!=x[0] and (y-x[0])%w==d%w
                        assert direct(x,w,a,0,y)==reference(x,w,0,y)
                        checks+=1
    results=[check(lang,books[lang],band) for lang in books for band in DEVELOPMENT]
    write(OUT/'spread.json',dict(records=results,checks=checks,cpu=time.process_time()-start,
          native=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime))
