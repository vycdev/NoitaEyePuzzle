"""Look for transmitted links alone, independently of other constraints."""
import time,io,json,itertools,subprocess
from collections import Counter
from signs import base,OUT,placements,menu,null,wordmap


def emit(buf,i,xs,patterns):
    print(i,len(xs),len(patterns),file=buf)
    for x in xs:
        print(len(x),*x,file=buf)
    for _,t,spans in patterns:
        print(t,spans[-1][0],file=buf)


def modes(t,m,y):
    prior = set(zip(t[:m],y[:m]))
    bits = [i for i in range(m,len(t)) if (t[i],y[i]) in prior]
    def feasible(s):
        return all((t[i]==t[j])==(y[i]==y[j]) for i,j in itertools.combinations(s,2))
    opt = next(q for n in range(len(bits),-1,-1) for q in itertools.combinations(bits,n) if feasible(q))
    # Every linked token/rank pair retained in the ending has at least one
    # identical training cell. Choose one as a witness per token.
    check = list(opt)+[next(j for j in range(m) if t[i]==t[j] and y[i]==y[j]) for i in opt]
    assert feasible(check)
    multi = all(len({t[i] for i,v in enumerate(y) if v==c})==1 for c in set(y))
    collide = all(len({y[i] for i,v in enumerate(t) if v==c})==1 for c in set(t))
    return len(bits),len(opt),multi,collide,bits


if __name__=='__main__':
    start = time.monotonic()
    xs = base.inputs()
    buf = io.StringIO()
    patterns = list(menu())
    emit(buf,0,xs,patterns)
    hist = Counter()
    best = []
    top = 0
    for key,t,spans in patterns:
        m = spans[-1][0]
        for p,i,x in placements(xs,len(t)):
            a,b,u,v,positions = modes(t,m,x)
            hist[a,b,u,v]+=1
            if a>top:
                top = a
                best.clear()
            if a==top:
                best.append([key,base.names[p],i,positions,b,u,v])
    key,t,spans = patterns[0]
    m = spans[-1][0]
    for n,letters in [(3,'RO'),(4,'ROU')]:
        y = base.code(t)
        for i in range(m):
            if t[i] not in letters:
                y[i]=50+i
        assert modes(t,m,y)[:3]==(n,n,True)
        emit(buf,1000+n,[[66]+y],[patterns[0]])
    for i in range(1,1000):
        emit(buf,i,null(xs,i),patterns)
        emit(buf,-i,xs,list(menu(wordmap(i))))
    raw = subprocess.check_output(['generated/work_W601/links'],input=buf.getvalue(),text=True)
    data = {}
    for line in raw.splitlines():
        i,*z = map(int,line.split())
        data[i]=z
    assert data.pop(1003)==[0,0,0,0] and data.pop(1004)==[1,1,1,0]
    assert data[0]==[sum(n for (a,b,u,v),n in hist.items() if cond(a,b,u,v)) for cond in (
        lambda a,b,u,v:a>=4,lambda a,b,u,v:b>=4,lambda a,b,u,v:u and a>=4,lambda a,b,u,v:v and a>=4)]
    print(data[0],hist,len(best))
    tails = []
    for j in (1,-1):
        controls = [data[i*j] for i in range(1,1000)]
        tails.append([sum(z[k]>=1 for z in controls) for k in range(4)])
    print(tails,time.monotonic()-start)
    (OUT/'links.json').write_text(json.dumps(dict(hist=sorted(hist.items()),top=top,best=best,draws=data)))
