from rotor import OUT,cells,ABC,S,product,wire,emit,feasible,subprocess,json,time,rng
def upper(y,a,choices,p):
    assert len(p)==len(y) and min(p)>=0
    score=sum(p)
    for i,r in enumerate(y):
        if r>=80 and choices.get(i)!=0:score+=4096-p[i]
    for c in ABC:
        dp=[0]*4
        for i in reversed(range(len(y))):
            x,v=cells[a][y[i]]
            if choices.get(i)==1:
                if x==c:
                    old=dp[(v+1)%4]
                    if old is None:return -1
                    dp=[None]*4
                    dp[v]=old+4096-p[i]
            else:
                h=dp[:]
                for s in range(4):
                    w=dp[(s+1)%4]
                    if w is None:continue
                    z=w-p[i]+4096*(x==c and s==v and choices.get(i)!=0)
                    if h[s] is None or h[s]<z:h[s]=z
                dp=h
        if dp[0] is None:return -1
        score+=dp[0]
    return score
def solve(y,a,t,p,program="branch"):
    q=[len(y),int(a=='B'),t,*y,*p]
    s=subprocess.check_output(["generated/work_W607/"+program],input=' '.join(map(str,q)),text=True)
    lines=s.splitlines()
    info=lines.pop().split()
    if lines==['CAP']:return None,info,None
    if lines[0].startswith('W'):
        keep=list(map(int,lines[0].split()[1]))
        assert len(keep)==len(y) and sum(keep)>=t and feasible(y,a,keep)
        return True,info,lines
    it=iter(lines)
    def visit(choices):
        kind,*args=next(it).split()
        if kind=='L':
            assert upper(y,a,choices,list(map(int,args)))<4096*t
        elif kind=='S':
            j=int(args[0])
            assert 0<=j<len(y) and j not in choices
            for b in (1,0):visit({**choices,j:b})
        else:
            assert kind=='F' and len(choices)==len(y)
            assert sum(choices.values())<t or not feasible(y,a,[choices[i] for i in range(len(y))])
    visit({})
    assert next(it,None) is None
    return False,info,lines
def controls():
    for a in 'AB':
        allz=[emit(t,a+'C') for t in product(ABC+S,repeat=3)]
        for i in range(1,13):
            y=rng('short',i).choices(range(83),k=3)
            masks={tuple(int(r==w) for r,w in zip(y,z)) for z in allz}
            m=max(map(sum,masks))
            for t in [m,m+1]:
                v,_,_=solve(y,a,t,[0]*3)
                assert v==(t==m)
            for z in product([-1,0,1],repeat=3):
                chosen={j:v for j,v in enumerate(z) if v!=-1}
                price=rng('price',i).choices(range(4097),k=3)
                true=max((sum(bit for j,bit in enumerate(mask) if z[j]!=0)
                           for mask in masks if all(mask[j] for j in chosen if z[j]==1)),default=-1)
                assert upper(y,a,chosen,price)>=4096*true
if __name__=='__main__':
    tic=time.perf_counter()
    controls()
    print('checks pass',flush=True)
    D=json.loads((OUT/'rotor.json').read_text())
    out={}
    for a in 'AB':
        for j,(w,y) in enumerate(zip(D[a],wire()[1])):
            l,u=w['bound']
            if l==u:continue
            assert l+1==u
            v,info,cert=solve(y,a,len(y)-l,w['prices'])
            print(a,j,v,info,flush=True)
            out[a+str(j)]=dict(cost=None if v is None else l if v else u,info=info,proof=cert)
    (OUT/'branch.json').write_text(json.dumps(out))
    print(time.perf_counter()-tic)
