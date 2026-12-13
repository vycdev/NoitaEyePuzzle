"""Maximum length allowing internal omissions outside SILM."""
from replay import windows,read,prefix,tokens,source,OUT
from anchor import candidates
from screen import rng
from pathlib import Path
import sys,json,itertools as it,subprocess,resource,time
exe=Path('generated/work_W637/omit')

def verify(t,x,path):
    a,b,c=[[s[j] for j in v] for s,v in zip(t,path)]
    z=[1,2,3,4]
    labels=a+z+b+z+c
    signs=x[0][:len(a)]+z+x[1][:len(b)]+z+x[2][:len(c)]
    assert prefix(labels,signs)==len(labels)
    outside=set(a+[t[1][k] for k in path[1] if k>=2])
    assert sum(t[2][k] in outside for k in path[2] if k>=2)>=2
    assert all(v==sorted(set(v)) for v in path)
    return len(labels)

def brute(t,x):
    seq=[[] for _ in range(3)]
    for h in range(3):
        for size in range(len(t[h])+1):
            for ix in it.combinations(range(len(t[h])),size):
                z=[t[h][k] for k in ix]
                if len(set(zip(z,x[h])))==len(set(z))==len(set(x[h][:size])):
                    seq[h].append((z,[t[h][k] for k in ix if h==0 or k>=2]))
    best=-1
    for (a,l),(b,r),(c,s) in it.product(*seq):
        if sum(v in l+r for v in s)<2:continue
        pairs=list(zip(a,x[0]))+list(zip(b,x[1]))+list(zip(c,x[2]))+[(j,j) for j in range(1,5)]
        if len(set(pairs))==len(set(k for k,v in pairs))==len(set(v for k,v in pairs)):
            best=max(best,len(pairs)+4)
    return best

def run(reverse,independent=False):
    def cap():resource.setrlimit(resource.RLIMIT_CPU,(600,600))
    cmd=[exe.with_name('verify_omit')] if independent else [exe]+(['reverse'] if reverse else [])
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,preexec_fn=cap)
    def solve(t,x,minimum):
        data=[0,max([4]+sum(t,[])),2,minimum]
        for s,z in zip(t,x):data+= [len(s)]+s+[len(z)]+z
        print(*data,file=p.stdin,flush=True)
        b,n,k,v,*tail=map(int,p.stdout.readline().split())
        path=[]
        if b>minimum:
            for _ in range(3):
                path.append(tail[1:tail[0]+1]);tail=tail[tail[0]+1:]
            assert verify(t,x,path)==b and not tail
        return b,[n,k,v],path
    for i in range(1,151):
        r=rng('short-tiny',i)
        t=[r.choices(range(1,8),k=n) for n in (3,4,5)]
        x=[r.choices(range(1,8),k=len(z)) for z in t]
        if i%2==0:x=[z[:] for z in t]
        assert solve(t,x,-1)[0]==brute(t,x)
    rows=read()
    X=windows(rows,4)
    entries=[z for z in candidates(X,X) if len(set(z[-1]))==4]
    entries.sort(key=lambda z:-min(z[1],12)-min(len(rows[z[2]])-z[3],39))
    out=[]
    for mode in range(2):
        a,b=[tokens(w,mode) for w in source()]
        assert a[12:16]==b[:4]
        codes={}
        def code(s):return [codes.setdefault(c,len(codes)+1) for c in s]
        code(b[:4])
        t=[code(a[:12][::-1]),code(a[16:]),code(b[4:])]
        for i in range(1,25):
            r=rng('delete'+str(mode),i)
            x=[u[:] for u in t]
            for u in x:
                for _ in range(3):u.pop(r.randrange(len(u)))
            assert solve(t,x,68)[0]==69
        best=-1;example=None;counts=[0]*3
        for num,(h,i,q,j,s) in enumerate(entries[::-1] if reverse else entries):
            codes={}
            code(s[:4])
            x=[code(rows[h][:i][::-1][:12]),code(rows[h][i+4:i+23]),code(rows[q][j+4:j+43])]
            result,stats,path=solve(t,x,best)
            counts=[a+b for a,b in zip(counts,stats)]
            if result>best:
                best=result;l,r,bp=path
                ai=sorted([11-k for k in l])+list(range(12,16))+[k+16 for k in r]
                bi=list(range(4))+[k+4 for k in bp]
                lo=i-len(l)
                w=rows[h][lo:lo+len(ai)]+rows[q][j:j+len(bi)]
                assert prefix([a[k] for k in ai]+[b[k] for k in bi],w)==len(w)==best
                example=[h,lo,ai,q,j,bi]
                print(reverse,mode,num,best,flush=True)
        out.append(dict(best=best,first=example,counts=counts,anchors=len(entries)))
    p.stdin.close();assert p.wait()==0
    return out

if __name__=='__main__':
    start=time.monotonic()
    if '--backward' in sys.argv:
        print(run(True));sys.exit(0)
    f=run(False);g=run(True,True)
    assert [z['best'] for z in f]==[z['best'] for z in g]
    d=dict(forward=f,independent=g,seconds=time.monotonic()-start)
    (OUT/'omit.json').write_text(json.dumps(d,indent=1)+'\n')
    print(d)
