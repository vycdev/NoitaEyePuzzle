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

def cuts_for(bodies):
    out=[]
    for i,s in enumerate(bodies):
        best=0
        for t in bodies[:i]:
            k=0
            while k<min(len(s),len(t)) and s[k]==t[k]: k+=1
            best=max(best,k)
        out.append(best)
    return out

def fast_windows(a,b,cut_a=0,cut_b=0,self_lag=None,minlen=24):
    out=[]
    offsets=[self_lag] if self_lag is not None else range(1-len(a),len(b))
    for off in offsets:
        lo=max(cut_a,cut_b-off,0,-off); hi=min(len(a),len(b)-off)
        if hi-lo<minlen: continue
        f={}; rev={}; count={}; e=lo; last=-1; eq=0
        for s in range(lo,hi):
            while e<hi:
                x,y=a[e],b[e+off]
                if (x in f and f[x]!=y) or (y in rev and rev[y]!=x): break
                if x not in f: f[x]=y; rev[y]=x; count[x]=0
                count[x]+=1; eq+=x==y; e+=1
            n=e-s
            if e>last and n>=minlen and n-len(f)>=3 and 4*eq<=n:
                out.append((s,s+off,n,n-len(f),eq))
            last=e
            x,y=a[s],b[s+off]
            count[x]-=1; eq-=x==y
            if count[x]==0: del count[x]; del f[x]; del rev[y]
    return sorted(out)

def fast_scan(bodies,cuts):
    parents={(b,i):(b,i) for b,s in enumerate(bodies) for i in range(len(s))}
    def root(x):
        while parents[x]!=x:
            parents[x]=parents[parents[x]]; x=parents[x]
        return x
    for b in range(len(bodies)):
        for c in range(b+1,len(bodies)):
            for i,j,n,_,_ in fast_windows(bodies[b],bodies[c],cuts[b],cuts[c]):
                for k in range(n):
                    x,y=root((b,i+k)),root((c,j+k)); parents[x]=y
    out=[]
    for b,s in enumerate(bodies):
        for lag in range(1,len(s)):
            for i,j,n,strength,eq in fast_windows(s,s,cuts[b],cuts[b],lag):
                linked=sum(root((b,i+k))==root((b,j+k)) for k in range(n))
                out.append((b,lag,i,j,n,strength,eq,linked))
    return sorted(out)
