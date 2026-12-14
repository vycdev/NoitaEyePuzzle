from test import (physical, load_books, menu, replay, LENGTHS, BULK, OUT)
from itertools import product
import random, hashlib, subprocess, json

def checks():
    cases=[]
    def add(w,a,b,s,y,expected):
        cases.append((' '.join(map(str,[w,len(y),s,*a,*b,*y])),expected))
    for book in load_books().values():
        for name,(u,v,s,h) in menu():
            for i,n in enumerate(LENGTHS,1):
                y=replay(book[i][:n],name,False)
                add(30,u,v,s,y,(h,0,60))
    rng=random.Random(int(hashlib.sha256(b'W644|tiny|1').hexdigest(),16))
    for _ in range(500):
        w=rng.choice([2,3,4])
        n=rng.randrange(3,8)
        a,b=([rng.randrange(3) for j in range(5)] for k in range(2))
        s=rng.choice([-1,1])
        y=[rng.choice([0,1,2,3,4,5,80,81,82]) for i in range(n)]
        def possible(l,r,h):
            for x in product(range(w),repeat=r-l):
                hist=x if h=='x' else y[l:r]
                for i in range(l,r):
                    p=i-1-a[i%5]-l
                    q=i-1-b[i%5]-l
                    if min(p,q)>=0 and (x[i-l]+hist[p]+s*hist[q])%83!=y[i]:
                        break
                else:
                    return True
            return False
        for h in 'xy':
            length=0
            cnt=0
            start=0
            for i in range(n):
                for j in range(i+1,n+1):
                    if not possible(i,j,h):
                        if i==start:
                            cnt+=1
                            start=j
                        break
                    length=max(length,j-i)
            add(w,a,b,s,y,(h,cnt,length))
    rows=subprocess.check_output([BULK/'bound','check'],input='\n'.join(c[0] for c in cases),text=True)
    assert len(rows.splitlines())==len(cases)
    slack=0
    for line,(case,(h,c,m)) in zip(rows.splitlines(),cases):
        v=list(map(int,line.split()))
        d,l=v[:2] if h=='x' else v[2:]
        assert d<=c and l>=m,(case,line,h,c,m)
        slack+=int(d<c or l>m)
    return len(cases),slack

def summarize(path):
    table=[list(map(int,l.split())) for l in path.read_text().splitlines()]
    assert len(table)==61*121*3 and all(len(r)==36 for r in table)
    result={'hash':hashlib.sha256(path.read_bytes()).hexdigest(),'size':path.stat().st_size}
    for hist,i in [('plain',0),('wire',2)]:
        counts=[r[i::4] for r in table]
        lengths=[r[i+1::4] for r in table]
        result[hist]=dict(minima=list(map(min,zip(*counts))),maxima=list(map(max,zip(*lengths))),
                          total_min=min(map(sum,counts)),third=max(sorted(r)[-3] for r in lengths),
                          surviving={n:[sum(sum(v>=n for v in r)>=k for r in lengths)
                                        for k in (1,3,9)] for n in range(20,61,10)})
    return result

def main():
    ctrl=checks()
    pkt,_,_=physical()
    src=''.join(' '.join(map(str,[len(p),*p]))+'\n' for p in pkt)
    path=BULK/'table.txt'
    with path.open('w') as f:
        run=subprocess.run([BULK/'bound'],input=src,text=True,stdout=f,stderr=subprocess.PIPE,check=True)
    report=summarize(path)
    report.update(controls=ctrl,runtime=run.stderr.strip())
    (OUT/'bounds.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)
if __name__=='__main__':
    main()
