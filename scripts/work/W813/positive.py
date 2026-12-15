"""Existence with no practice word or book sent to the native search."""
import subprocess,time,sys,json
from inputs import C,GEN,OUT,save
from controls import practice

def audit(rows,stop,samp,w,book,G):
    assert set(book)==set(range(G))
    # Reconstruct each rank by rotating the anonymous book physically.
    identical=0
    for row in rows:
        prev=0
        s=stop
        for t,y in enumerate(row):
            a=(prev+w[t%len(w)])%82
            s=C.nxt(s)
            order=book[a:]+book[:a]
            copies=[i for i,c in enumerate(order) if c==order[y]]
            q=C.rnd(s,len(copies)) if samp=='R' else (len(copies)*s)//C.M
            assert copies[q]==y
            prev=(a+copies[q])%82
            identical+=1
    return identical

def run(route,mode,tag):
    start=time.monotonic()
    lines=practice(return_inputs=True)
    proc=subprocess.Popen([GEN/'scan',str(route),'25' if mode==3 else '15'],text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    cells=[]
    for i,s in enumerate(lines):
        v=s.split()
        n,stop,samp,L,G=int(v[0]),int(v[1]),v[2],int(v[4]),int(v[6])
        offset=8;rows=[]
        for _ in range(9):
            k=int(v[offset])
            rows.append(list(map(int,v[offset+1:offset+1+k])))
            offset+=k+1
        assert n==82 and offset+L+n==len(v)
        true=tuple(map(int,v[offset:offset+L]))
        inp=v[:offset]
        inp[7]=str(mode)
        proc.stdin.write(' '.join(inp)+'\n');proc.stdin.flush()
        words=set()
        found=0;named=None
        while True:
            row=proc.stdout.readline().strip()
            if not row:
                save(tag+str(route),dict(status='UNKNOWN',at=i,cells=cells))
                raise RuntimeError(i,proc.wait())
            x=list(map(int,row.split()))
            if len(x)==19+3*L:
                assert x[0]==L and x[8]==len(words) and x[9]==int(found>0) and true in words
                break
            assert len(x) in (L,L+n)
            w=tuple(x[:L])
            assert w not in words
            words.add(w)
            if len(x)>L:
                assert not found
                found=audit(rows,stop,samp,w,x[L:],G)
                named=w==true
        counted=audit(rows,stop,samp,true,list(map(int,v[offset+L:])),G)
        assert counted==sum(map(len,rows)) and found in (counted,0)
        nodes=int(proc.stdout.readline().split()[1])
        sec=float(proc.stdout.readline().split()[1])
        cells.append([i,G,L,len(words),named,found,nodes,sec])
        if i%6==5:print(route,i,round(sum(c[-1] for c in cells),3),max(c[6] for c in cells),flush=True)
    proc.stdin.close()
    assert proc.wait()==0
    save(tag+str(route),dict(status='complete',cells=cells,elapsed=time.monotonic()-start,
         fields='case G L screening_leaves witness_uses_planted_word ranks_verified nodes cpu'))

def check(tag):
    a,b=[json.loads((OUT/(tag+str(i)+'.json')).read_text()) for i in [0,1]]
    assert a['status']==b['status']=='complete' and len(a['cells'])==len(b['cells'])==48
    for x,y in zip(a['cells'],b['cells']):assert x[:4]==y[:4]
    for v in [a,b]:
        print('elapsed',v['elapsed'],'sums',[sum(i or 0 for i in z) for z in zip(*v['cells'])][3:])
if __name__=='__main__':
    tag='active' if sys.argv[-1]=='active' else 'positive'
    if sys.argv[1]=='check':check(tag)
    else:run(int(sys.argv[1]),4 if tag=='active' else 3,tag)
