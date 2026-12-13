"""Generate nulls and verify all threshold witnesses including backfilled holes."""
from screen import inputs,menu,null,shuffle,plants,OUT,pairs_ok
import subprocess,sys,time,json
from collections import Counter


def check(xs,a,b,f,p,q,path,limit,protect=True):
    src = f if p==q else a+b
    assert len(path)==len(src) and path.count(0)<=limit
    if protect:
        lock = set(range(14,21))|{a[:3].index('U')}|set(range(len(src)-7,len(src)))
        if p!=q:
            lock.update(range(21,28))
        assert all(path[i] for i in lock)
        bound = {c for c,j in zip(src[:-7],path) if j}
        assert sum(c in bound for c in src[-7:])>=4
    s,x = [],[]
    k = 0
    for i,(c,j) in enumerate(zip(src,path)):
        if p!=q and i==len(a):
            k=0
        y = xs[p if p==q or i<len(a) else q]
        if j:
            assert k<j<len(y)
            k=j
            s.append(c)
            x.append(y[j])
        else:
            k+=1
            assert k<len(y)
    assert pairs_ok(s,x)


def source(m):
    _,a,b,h=m[0]
    _,left,right,u=m[1]
    return a,b,left+right[u:]


def main():
    arm=sys.argv[1]
    start=time.monotonic()
    xs=inputs()
    m=list(menu())
    base=source(m)
    for k in ('split','fused','protected_split','protected_fused'):
        row=(OUT/(k+'.txt')).read_text().splitlines()[-1].split()
        assert row[0]=='found'
        limit,_,p,q,_,*path=map(int,row[1:])
        check(xs,*base,p,q,path,limit,k.startswith('protected'))
    d='generated/work_W596/'
    child=subprocess.Popen([d+'protected','1400' if arm=='text' else '1730'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    records=[]
    packets=[]
    plants(xs,packets)
    for i in range(-23,1000):
        y=packets[i+23] if i<=0 else null(xs,i) if arm=='N' else xs
        abc=source(list(menu(*shuffle(i)))) if i>0 and arm=='text' else base
        limit=0 if i<=0 else 6
        print(i,limit,file=child.stdin)
        for x in y:
            print(len(x)-1,*x[1:],file=child.stdin)
        print(*abc,file=child.stdin,flush=True)
        line=child.stdout.readline()
        if not line:
            break
        j,yes,n,*extra=map(int,line.split())
        assert i==j
        if yes:
            p,q,*path=extra
            check(y,*abc,p,q,path,limit)
        if i<=0:
            # Spaced plants can skip every space when projecting to stripped arms.
            assert yes
        else:
            records.append([i,yes,n,*extra])
        if i%50==0:
            print(arm,i,sum(z[1] for z in records),time.monotonic()-start,flush=True)
    child.stdin.close()
    assert child.wait()==0
    report=dict(arm=arm,elapsed=time.monotonic()-start,records=records,
                count=sum(z[1] for z in records),complete=len(records))
    print(report['count'],report['complete'],report['elapsed'])
    (OUT/('protected_'+arm+'.json')).write_text(json.dumps(report,separators=(',',':'))+'\n')


if __name__=='__main__':
    main()
