from edit import *

def scan2(x,runs):
    data=' '.join(map(str,[len(x)-1,len(runs),*x]))+'\n'+'\n'.join(runs)+'\n'
    out=subprocess.check_output([str(D/'two')],input=data,text=True)
    lines=out.splitlines()
    hits={r[2:]:int(r[0]) for r in lines[1:]}
    assert len(hits)==int(lines[0])
    return hits

def tiny(x,s):
    n=len(x)-1
    out={}
    for left in range(len(s)):
        for end in range(left+n-2,min(len(s),left+n+2)+1):
            u=s[left:end]
            for w in range(3):
                for blank in it.combinations(range(n),w):
                    for drop in it.combinations(range(len(u)),len(u)-n+w) if len(u)>=n-w else []:
                        # extra source letters may substitute for wildcards
                        keep=iter(c for i,c in enumerate(u) if i not in drop)
                        v=''.join('?' if i in blank else next(keep) for i in range(n))
                        # count minimum via DP, wildcard consumes 0 or 1 for cost 1
                        costs=[0]+list(range(1,len(u)+1))
                        for c in v:
                            new=[costs[0]+(1 if c=='?' else 100)]
                            for j,b in enumerate(u):
                                new.append(min(new[-1]+1,costs[j]+(0 if c==b else 1 if c=='?' else 100),costs[j+1]+(1 if c=='?' else 100)))
                            costs=new
                        t=[z for z in triples(x,v) if z[0]!='?']
                        if costs[-1]<=2 and sorted_check(t)[0][0]==len(t):
                            out[v]=min(out.get(v,3),costs[-1])
    return out

def main():
    start=time.monotonic()
    for k in range(24):
        g=rng('two',k)
        x=g.choices(range(4),k=6)
        s=''.join(g.choices('ABC',k=7))
        assert scan2(x,[s])==tiny(x,s)
        n=lens[4+k%3]
        s=''.join(g.choices('ABCDEFGHIJKLM',k=n))
        key=dict(zip(sorted(set(s)),g.sample(range(1,83),len(set(s)))))
        x=list(it.accumulate((key[c] for c in s),lambda u,d:(u+d)%83,initial=66))
        i,j=(0,n-1) if k<9 else sorted(g.sample(range(n),2))
        u=v=s
        for pos,d in [(j,k%3),(i,(k//3)%3)]:
            if d==2:u=u[:pos]+'Z'+u[pos:]
            else:
                u=u[:pos]+('Z' if d else '')+u[pos+1:]
                v=v[:pos]+'?'+v[pos+1:]
        # Leading/trailing deletion may disappear when selecting the substring.
        assert scan2(x,[u])[v]<=2
    runs=[''.join(t for _,t in r) for l,c in [('EN',False),('FI',False),('EN',True)] for r in book(l,c)]
    alphabet=sorted(set(''.join(runs)))
    encoded=[s.translate(str.maketrans(''.join(alphabet),''.join(chr(65+i) for i in range(len(alphabet))))) for s in runs]
    xs=paths()
    report={'tiny':24,'plants':24}
    for p in (4,5,6):
        x=xs[p]
        hits=scan2(x,encoded)
        old=(D/(names[p]+'.pool')).read_text().splitlines()
        n,c0,c1,*rest=map(int,old[0].split())
        assert rest==x
        assert {k:v for k,v in hits.items() if v<2}=={s:int(i>=c0) for i,s in enumerate(old[1:])}
        keys=sorted(s for s in hits if hits[s]==2)
        print(names[p],len(keys),flush=True)
        with (D/(names[p]+'.two')).open('w') as f:
            print(n,len(keys),0,*x,file=f)
            for s in keys:print(s,file=f)
        report[names[p]]=[c0,c1,len(keys)]
        report['seconds']=time.monotonic()-start
        (O/'two.json').write_text(json.dumps(report)+'\n')
if __name__=='__main__':main()
