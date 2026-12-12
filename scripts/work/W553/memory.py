"""Private state threshold and unions. Run from repository root after build.sh catalog."""
from main import *
import subprocess
from collections import defaultdict

BIN = Path('generated/work_W553')
ORDER = [4,5,6,2,7,8,1,3,0]


def rows_for(row, code, p=0):
    state,word=0,''
    for i,x in enumerate(row):
        j=2*state+(x in row[:i])
        state=int(code[2*j])
        word+=code[2*j+1]
    return [(l,h,p,t,a) for l,h,_,t,a in w539.piles([row],word)]


def rooted(m):
    # Number of labelled tables whose root reaches every state, modulo renamings.
    a=[0]
    for j in range(1,m+1):
        a.append(j**(2*j)-sum(math.comb(j-1,k-1)*a[k]*j**(2*(j-k)) for k in range(1,j)))
    return a[-1]//math.factorial(m-1)


def run(row,m,rev,limit=30):
    t=time.monotonic()
    proc=subprocess.run([BIN/'catalog',str(m),str(rev),str(limit)],check=True,text=True,
                        input=' '.join(map(str,[len(row)]+list(row))),stdout=subprocess.PIPE)
    lines=proc.stdout.splitlines()
    num,r,f,rwin,win,n=lines[0].split()
    assert int(num)==rooted(m)
    hist,masks={},{}
    for line in lines[1:]:
        kind,a,b,c=line.split()
        if kind=='M':
            masks[(int(a)<<64)+int(b)]=c
        else:
            hist[int(a),int(b)]=int(c)
    assert sum(hist.values())==int(num)*4**m and len(masks)==int(n)
    for code,field,cost in [(rwin,'returns',r),(win,'complete',f)]:
        assert certificate(rows_for(row,code))[field]==int(cost)
    summary=dict(rooted=int(num)*4**m,returns=int(r),complete=int(f),masks=len(masks),
                 passes=[sum(v for (a,b),v in hist.items() if 0<=b<=k) for k in [27,30]],
                 mask_digest=hashlib.sha256(''.join(f'{x:021x}' for x in masks).encode()).hexdigest())
    return summary, hist, masks, [rwin,win],time.monotonic()-t


def catalogue(row,m,tag):
    a=run(row,m,0)
    b=run(row,m,1)
    assert a[:2]==b[:2] and a[2].keys()==b[2].keys()
    report=dict(**a[0],wins=[a[3],b[3]],seconds=[a[4],b[4]],
                hist=[[x,y,v] for (x,y),v in sorted(a[1].items())])
    if tag is not None:
        print(tag,m,report['returns'],report['complete'],report['passes'],report['masks'],report['seconds'],flush=True)
        (OUT/f'cat_{tag}_{m}.json').write_text(json.dumps(report)+'\n')
        (BIN/f'masks_{tag}_{m}.txt').write_text(''.join(f'{x} {y}\n' for x,y in a[2].items()))
    return report,a[2]


def test():
    count=0
    for i in range(24):
        packet,_,table,starts,bank=plant(i)
        p=i%9
        row=packet[p]
        masks=set()
        for m in (1,2):
            c,b=catalogue(row,m,None)
            masks.update(b)
        known=set()
        for t,s in it.product(TABLES,range(2)):
            rows,_=scan(row,t,s)
            mask=reduce_rows(rows)[0]
            if pop(mask)<=30:known.add(mask)
        assert masks==known
        d=scan(row,table,starts[p])[0]
        assert reduce_rows(d)[0] in masks
        assert certificate(d)['complete']<=len(bank)
        count+=1
    print('validated',count,flush=True)


def private():
    packet=w539.eyes()
    for p in ORDER:
        for m in range(1,6):
            c,_=catalogue(packet[p],m,p)
            if c['complete']<=27 and p not in [4,5]:
                break


if __name__=='__main__':
    test()
    private()
