from intermediate import *

def expand(x,frame,i,r):
    g,p=events(x)
    k=max(p)[0]+i
    d=weight(x,frame,i)
    qs,core,allowed=eligible(g)
    total,cap,gains=exact_bound(x,d,True)
    slack=r*d['scale']-total+k*cap
    assert slack>=0
    deficit=len(qs)*(r+i-18)
    must=sum(1<<v for v in g if d['penalty'][v]>slack or sum(not(q>>v&1) for q in qs)>deficit)
    ws=[{int(v):z for v,z in row.items()} for row in d['weights']]
    panel=[events([s])[0] for s in x]
    @lru_cache(None)
    def opt(j,m):
        if not m:return 0,[(0,0)]
        u=m&-m
        v=u.bit_length()-1
        skip,sl=opt(j,m^u)
        take,tl=opt(j,m&~(u|panel[j][v]))
        take+=ws[j][v]
        best=max(skip,take)
        return best,[(s,z+best-skip) for s,z in sl if z+best-skip<=slack]+[(s|u,z+best-take) for s,z in tl if z+best-take<=slack]
    sets=[sum(1<<v for v in w) for w in ws]
    rows=[]
    for c,value in gains.items():
        if not c or cap-value>slack:continue
        miss=sum(not (c&q) for q in qs)
        if miss>deficit:continue
        gain=sum(d['scale']-d['penalty'][v] for v in bits(c))
        extras=[]
        for j in range(9):
            m=sets[j]&~c&~must
            for v in bits(c):
                m&=~panel[j].get(v,0)
                gain+=ws[j].get(v,0)
            z,choices=opt(j,m)
            gain+=z
            if j in (4,5):extras.append(choices)
        if cap-gain<=slack:
            for (l,a),(u,b) in product(*extras):
                loss=cap-gain+a+b
                if loss<=slack:
                    rows.append((0,loss,miss,c,l|(c&sets[4]),u|(c&sets[5])))
    for v in bits(((1<<83)-1)^must):
        rows.append((1,d['penalty'][v],sum(not(q>>v&1) for q in qs),1<<v,0,0))
    return k,slack,deficit,sets[4],sets[5],rows

if __name__=='__main__':
    for frame,t,rs in [('body',0,[19,17,15]),('payload',1,[20,17,16,14])]:
        for i,r in enumerate(rs,1):
            k,slack,deficit,l,u,rows=expand([s[t:] for s in inputs()],frame,i,r)
            print(frame,i,k,slack,deficit,size(l),size(u),len(rows),flush=True)
