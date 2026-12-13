from screen import *
def split(P,S,f):
    if f=='inner':
        return [[p[max(a,1):b] for a,b in cuts] for p,cuts in zip(P,S)]
    return pieces(P,S,f)

def main():
    s=Solver(); start=time.monotonic(); out={}
    for i in range(240):
        r=rng('width',i); n=r.randrange(2,10); k=r.randrange(4,9)
        E=[tuple(r.choices(range(n),k=k)) for _ in range(r.randrange(4*n+1))]
        for cap in (n,(n+1)//2):
            ok=any(max(Counter(x).values())<=cap and all(len({x[v] for v in e})==2 for e in E)
                   for x in itertools.product('01',repeat=n))
            assert (s(E,cap,n)[0]!='-')==ok==(verify(E,cap,n)[0]!='-')
    P,S=read()
    for f in (*frames,'inner'):
        parts=split(P,S,f)
        for cap in (83,42):
            for k in range(4,9):
                t=time.monotonic(); E=sum(clauses(parts,k),[])
                b,c=s(E,cap,lim=200000)
                if b not in '-?': check(parts,b,cap,k)
                key=f+'_'+str(cap)+'_'+str(k)
                out[key]=[len(E),c,('-' if b=='-' else '?' if b=='?' else '+'),time.monotonic()-t]
                print(key,out[key],flush=True)
                if b not in '-?': break
    out['seconds']=time.monotonic()-start
    (D/'threshold.json').write_text(json.dumps(out)+'\n')
if __name__=='__main__': main()
