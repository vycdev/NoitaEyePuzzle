from offsets import *
import subprocess
def emit(p,x,runs):
    yield ' '.join(map(str,[p,len(x)-1,len(runs),*x]))
    for r,s in enumerate(runs):yield f'{r} {s}'

def apply(s,n,a,d,q):
    u=s[a:a+n+d]
    if d==1:return u[:q]+u[q+1:]
    if q==n:return u
    return u[:q]+'?'+u[q+1+d:]

def run(data):
    lines=subprocess.check_output([str(D/'edit')],input='\n'.join(data)+'\n',text=True)
    return [tuple(map(int,s.split())) for s in lines.splitlines()]

def preflight():
    inp=[];expect=set()
    for k in range(24):
        g=rng('edit',k)
        n=lens[4+k%3]
        s=''.join(g.choices('ABCDEFGHIJKLM',k=n))
        key=dict(zip(sorted(set(s)),g.sample(range(1,83),len(set(s)))))
        x=list(it.accumulate((key[c] for c in s),lambda u,d:(u+d)%83,initial=66))
        runs=[]
        for d in (-1,0,1):
            q=[0,n-1+(d==1),g.randrange(n)][k%3]
            runs.append(s[:q]+('Z' if d>=0 else '')+s[q+(d!=1):])
            expect.add((k,d+1,0,d,q))
        inp.extend(emit(k,x,runs))
    got=run(inp)
    assert expect<=set(got)
    inp=[];exact=set()
    for k in range(60):
        g=rng('editTiny',k)
        n=g.randint(2,12)
        x=g.choices(range(5),k=n+1)
        s=''.join(g.choices('ABCD',k=n+3))
        inp.extend(emit(k,x,[s]))
        for d in (-1,0,1):
            for a in range(len(s)-n-d+1):
                for q in range(n+(d>=0)):
                    t=[z for z in triples(x,apply(s,n,a,d,q)) if z[0]!='?']
                    if sorted_check(t)[0][0]==len(t):exact.add((k,0,a,d,q))
    assert sorted(exact)==sorted(run(inp))
    return dict(plants=len(expect),tiny=60,tiny_hits=len(exact))

def pairs(x,y,aa,bb):
    # First method indexes every non-wildcard endpoint on the right.
    masks={}
    for i,b in enumerate(bb):
        for j,c in enumerate(b):
            if c!='?':masks[j,c]=masks.get((j,c),0)|(1<<i)
    rules=[(i,j) for i,(u,v) in enumerate(zip(x,x[1:])) for j,(w,z) in enumerate(zip(y,y[1:])) if (u==w)!=(v==z)]
    good=[]
    for a in aa:
        z=(1<<len(bb))-1
        for i,j in rules:
            z&=~masks.get((j,a[i]),0)
            if not z:break
        good.append(z)
    # Independent route indexes determinants on left, not position pairs.
    forbidden={}
    for i,a in enumerate(aa):
        for c,u,v in triples(x,a):
            if c=='?':continue
            for key in [(c,u,None),(c,None,v),(c,u,v)]:
                forbidden[key]=forbidden.get(key,0)|(1<<i)
    transpose=[0]*len(bb)
    for i,z in enumerate(good):
        for j in ones(z):transpose[j]|=1<<i
    for j,b in enumerate(bb):
        live=(1<<len(aa))-1
        for c,u,v in triples(y,b):
            live&=~((forbidden.get((c,u,None),0)|forbidden.get((c,None,v),0))&~forbidden.get((c,u,v),0))
            if not live:break
        assert live==transpose[j]
    return good

def main():
    start=time.monotonic()
    report={'controls':preflight()}
    runs=[''.join(t for _,t in r) for l,c in [('EN',False),('FI',False),('EN',True)] for r in book(l,c)]
    alphabet=sorted(set(''.join(runs)))
    encoded=[s.translate(str.maketrans(''.join(alphabet),''.join(chr(65+i) for i in range(len(alphabet))))) for s in runs]
    inp=[];xs=paths()
    for p in (4,5,6):inp.extend(emit(p,xs[p],encoded))
    rows=run(inp)
    menus={};report['panels']={}
    for p in (4,5,6):
        n=lens[p]
        data={}
        counts=Counter()
        for i,r,a,d,q in rows:
            if i!=p:continue
            s=apply(runs[r],n,a,d,q)
            data.setdefault(s,(r,a,d,q))
            counts[str((r//50,d if d or q<n else 'none'))]+=1
        menus[p]=list(data)
        for s in menus[p]:
            t=[z for z in triples(xs[p],s) if z[0]!='?']
            assert sorted_check(t)[0][0]==len(t)
        total={str(d):sum(len(s)-n-d+1 for s in runs)*(n+(d==1)) for d in (-1,0,1)}
        total['none']=sum(len(s)-n+1 for s in runs)
        report['panels'][p]=dict(total=total,hits=dict(counts),unique=len(data))
        (D/(names[p]+'.edits')).write_text(json.dumps(list(data.values())))
    adj={};report['pairs']=[]
    for a,b in it.combinations(menus,2):
        good=pairs(xs[a],xs[b],menus[a],menus[b])
        adj[a,b]=good
        report['pairs'].append([a,b,len(menus[a])*len(menus[b]),sum(bin(z).count('1') for z in good)])
    steps=0;ans=None
    for i,z in enumerate(adj[4,5]):
        for j in ones(z):
            steps+=1
            if steps>2000000:
                ans='cap';break
            ok=adj[4,6][i]&adj[5,6][j]
            if ok:
                ans=[i,j,next(ones(ok))]
                complete([z for p,k in zip(menus,ans) for z in triples(xs[p],menus[p][k]) if z[0]!='?'],0)
                break
        if ans:break
    report.update(steps=steps,answer=ans,seconds=time.monotonic()-start)
    print(report)
    (O/'edit.json').write_text(json.dumps(report)+'\n')
if __name__=='__main__':main()
