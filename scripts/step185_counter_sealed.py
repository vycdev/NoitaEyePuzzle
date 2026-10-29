"""Independent partial-bijection maximal-window scanner; step 185."""
def windows(a,b,cut_a=0,cut_b=0,self_lag=None,minlen=24):
    found=[]
    starts=((i,i+self_lag) for i in range(cut_a,len(a)-self_lag)) if self_lag is not None else ((i,j) for i in range(cut_a,len(a)) for j in range(cut_b,len(b)))
    for i,j in starts:
        f={}; r={}; k=0; eq=0
        while i+k<len(a) and j+k<len(b):
            x,y=a[i+k],b[j+k]
            if (x in f and f[x]!=y) or (y in r and r[y]!=x): break
            f[x]=y; r[y]=x; eq+=x==y; k+=1
        if k<minlen or k-len(f)<3 or 4*eq>k: continue
        if i>cut_a and j>cut_b:
            x,y=a[i-1],b[j-1]
            if (x not in f or f[x]==y) and (y not in r or r[y]==x): continue
        found.append((i,j,k,k-len(f),eq))
    return found

def graph(bodies,cuts):
    parents={(b,i):(b,i) for b,s in enumerate(bodies) for i in range(len(s))}
    def root(x):
        while parents[x]!=x:
            parents[x]=parents[parents[x]]; x=parents[x]
        return x
    for b in range(len(bodies)):
        for c in range(b+1,len(bodies)):
            for i,j,n,_,_ in windows(bodies[b],bodies[c],cuts[b],cuts[c]):
                for k in range(n):
                    x,y=root((b,i+k)),root((c,j+k)); parents[x]=y
    return root

def scan(bodies,cuts):
    root=graph(bodies,cuts); out=[]
    for b,s in enumerate(bodies):
        for lag in range(1,len(s)):
            for i,j,n,strength,eq in windows(s,s,cuts[b],cuts[b],lag):
                linked=sum(root((b,i+k))==root((b,j+k)) for k in range(n))
                out.append((b,lag,i,j,n,strength,eq,linked))
    return out
