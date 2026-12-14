from test import OUT,BULK,physical,menu,replay,load_books,LENGTHS
from itertools import product
import subprocess,json,hashlib,random

def checks():
    cases=[]
    def add(a,b,s,y,xlim,ylim):
        cases.append((' '.join(map(str,[len(y),s,*a,*b,*y])),xlim,ylim))
    for book in load_books().values():
        for name,(u,v,s,h) in menu():
            for n in (97,135):
                for step in (0,11):
                    x=bytes(82 if step and i%step==0 else v for i,v in enumerate(book[1][:n]))
                    y=replay(x,name,False)
                    bound=sum(z>=30 for z in x)
                    add(u,v,s,y,bound if h=='x' else n,bound if h=='y' else n)
    rng=random.Random(int(hashlib.sha256(b'W644|pack|1').hexdigest(),16))
    for _ in range(120):
        a,b=([rng.randrange(2) for i in range(5)] for j in range(2))
        s=rng.choice([-1,1])
        y=[rng.randrange(83) for i in range(8)]
        free=[i for i in range(8) if max(a[i%5],b[i%5])>=i]
        def minimum(h):
            best=8
            for values in product(range(83),repeat=len(free)):
                x=list(values)
                for i in range(len(free),8):
                    seq=x if h=='x' else y
                    x.append((y[i]-seq[i-a[i%5]-1]-s*seq[i-b[i%5]-1])%83)
                best=min(best,sum(z>=30 for z in x))
            return best
        add(a,b,s,y,minimum('x'),minimum('y'))
    rows=subprocess.check_output([BULK/'pack','test'],input='\n'.join(c[0] for c in cases),text=True)
    assert len(rows.splitlines())==len(cases)
    for line,(_,m,n) in zip(rows.splitlines(),cases):
        x,y=map(int,line.split())
        assert x<=m and y<=n
    return len(cases)

def stats(t):
    return dict(per_panel=list(map(min,zip(*t))),pooled=min(map(sum,t)),
                min_third=min(sorted(v/n for v,n in zip(row,LENGTHS))[2] for row in t),
                surviving={p:dict(pooled=sum(sum(row)*100<=p*sum(LENGTHS) for row in t),
                                   three=sum(sum(v*100<=p*n for v,n in zip(row,LENGTHS))>=3 for row in t))
                           for p in (5,10)})

def main():
    ctrl=checks()
    pkt,_,_=physical()
    src=''.join(' '.join(map(str,[len(p),*p]))+'\n' for p in pkt)
    path=BULK/'packing.txt'
    with path.open('w') as f:
        run=subprocess.run([BULK/'pack'],input=src,text=True,stdout=f,stderr=subprocess.PIPE,check=True)
    intervals=[list(map(int,l.split()))[0::4] for l in (BULK/'table.txt').read_text().splitlines()]
    packed=[list(map(int,l.split())) for l in path.read_text().splitlines()]
    assert len(packed)==len(intervals)==22143 and all(len(r)==18 for r in packed)
    x=[[max(a,b) for a,b in zip(u,v[::2])] for u,v in zip(intervals,packed)]
    doc=dict(controls=ctrl,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),size=path.stat().st_size,
             runtime=run.stderr.strip(),plain=stats(x),wire=stats([r[1::2] for r in packed]),
             verified_sets=sum(sum(r[::2]) for r in packed))
    print(doc)
    (OUT/'packing.json').write_text(json.dumps(doc,indent=2)+'\n')
if __name__=='__main__':
    main()
