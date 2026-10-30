"""Step 387 independent scorer; no producer imports."""
import itertools

def edges(S,H,physical=True):
    out=[]; seen=set()
    for n,h in enumerate(H):
        i,j,s,t,d=(h[k] for k in ('i','j','start','end','offset'))
        if i==j or not (0<=i<len(S) and 0<=j<len(S) and 0<=s<t<=len(S[i]) and 0<=s+d<t+d<=len(S[j])): raise ValueError('edge bounds')
        if 'other_start' in h and (h['other_start']!=s+d or h['other_end']!=t+d or h['length']!=t-s): raise ValueError('edge certificate')
        pairs=h['arrows']; m=dict(pairs)
        if len(m)!=len(pairs) or len(set(m.values()))!=len(m): raise ValueError('nonbijection')
        ident=(i,j,s,t,d)
        if ident in seen or (j,i,s+d,t+d,-d) in seen: raise ValueError('duplicate edge')
        seen.add(ident)
        for u in range(s,t):
            x=S[i][u]
            if x not in m: raise ValueError('missing arrow')
            if physical and m[x]!=S[j][u+d]: raise ValueError('invalid arrow')
        out.append((i,j,s,t,d,m,n,0)); out.append((j,i,s+d,t+d,-d,{v:k for k,v in m.items()},n,1))
    return out

def triangle(S,a,b,c):
    lo=max(a[2],c[2],b[2]-a[4]); hi=min(a[3],c[3],b[3]-a[4])
    if lo>=hi:return None
    agree=[]; fail=[]
    for x in sorted(set(S[a[0]][lo:hi])):
        if x not in a[5] or x not in c[5] or a[5][x] not in b[5]: raise ValueError('missing triangle arrow')
        (agree if b[5][a[5][x]]==c[5][x] else fail).append(x)
    return [a[0],a[1],b[1],a[6],a[7],b[6],b[7],c[6],c[7],lo,hi,len(agree),len(fail),agree,fail]

def indexed(S,E):
    by={}
    for e in E: by.setdefault((e[0],e[1],e[4]),[]).append(e)
    result=[]
    for a in E:
        for b in E:
            if b[0]!=a[1] or b[1]==a[0]:continue
            for c in by.get((a[0],b[1],a[4]+b[4]),[]):
                z=triangle(S,a,b,c)
                if z is not None:result.append(z)
    return sorted(result)

def oracle(S,E):
    result=[]
    for a,b,c in itertools.product(E,repeat=3):
        if a[1]!=b[0] or a[0]!=c[0] or b[1]!=c[1] or len({a[0],a[1],b[1]})!=3 or a[4]+b[4]!=c[4]:continue
        positions=[u for u in range(a[2],a[3]) if c[2]<=u<c[3] and b[2]<=u+a[4]<b[3]]
        if not positions:continue
        yes=[]; no=[]
        for x in sorted({S[a[0]][u] for u in positions}):
            try: y=a[5][x]; z=b[5][y]; direct=c[5][x]
            except KeyError: raise ValueError('missing triangle arrow')
            (yes if z==direct else no).append(x)
        result.append([a[0],a[1],b[1],a[6],a[7],b[6],b[7],c[6],c[7],positions[0],positions[-1]+1,len(yes),len(no),yes,no])
    return sorted(result)

def summary(T):
    support=max((v[11] for v in T),default=0); failures=sum(v[12] for v in T); overlap=max((v[10]-v[9] for v in T),default=0)
    return {'triangles_directed':len(T),'triangles_unordered':len(T)//6,'support':support,'failures':failures,'hit':support>=25 and failures==0,'max_overlap':overlap,'category':('no triangle' if not T else 'overlap<25' if overlap<25 else 'support<25' if support<25 else 'support>=25')}
