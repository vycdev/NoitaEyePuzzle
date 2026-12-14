"""Global arc capacity certificates for supplied pairs. No fitting."""
from common import *
from assign import pop


def prepare(p,s):
    code,sizes=domains(p,s)
    assert (code,sizes)==domains(p,s,True) and code==3
    fixed=[set() for _ in range(p.A)]
    req=[[] for _ in range(p.A)]
    for x,a,b,q in p.events(s):
        req[x].append((a,b,q));fixed[x].add(b)
    spare=sorted(set(range(p.n))-set.union(*fixed))
    slack=p.n-sum(map(min,sizes))
    possible=[[m for m in o if m<=min(o)+slack] for o in sizes]
    return fixed,req,spare,possible,slack


def minimum(p,fixed,rows,spare,m):
    """Minimum in each (cyclic) interval. Eliminate all fixed bits."""
    L=len(spare)
    at=[sum(i<v for i in spare) for v in range(p.n+1)]
    d=[[max(0,j-i) for j in range(L+1)] for i in range(L+1)]
    d[0][L]=m-len(fixed);d[L][0]=len(fixed)-m
    for a,b,q in rows:
        cnt=q[m]-sum((v-a)%p.n<(b-a)%p.n for v in fixed)-(m-len(fixed))*(a>b)
        i,j=at[a],at[b]
        d[i][j]=min(d[i][j],cnt);d[j][i]=min(d[j][i],-cnt)
    for k,row in enumerate(d):
        for i,col in enumerate(d):
            c=col[k]
            for j,u in enumerate(row):
                if col[j]>c+u:col[j]=c+u
    assert all(r[j]==0 for j,r in enumerate(d))
    return {(i,j):(m-len(fixed))*(j<i)-d[j][i] for i in range(L) for j in range(L) if i!=j}


def cap_ok(n,rows,own,blocked,m,lo,hi,upper):
    """Separate exact check of a bound using all physical entries."""
    edges=[(n,0,-m),(0,n,m)]
    for i in range(n):
        edges.extend([(i,i+1,int(i not in blocked)),(i+1,i,-int(i in own))])
    for a,b,q in rows:
        c=q[m]-(m if a>b else 0)
        edges.extend([(a,b,c),(b,a,-c)])
    count=sum(lo<=j<hi if lo<hi else (j>=lo or j<hi) for j in own)
    edges.append((lo,hi,upper+count-(m if lo>hi else 0)))
    d=[0]*(n+1)
    for step in range(n+1):
        changed=False
        for a,b,c in edges:
            if d[b]>d[a]+c:
                d[b]=d[a]+c;changed=True
        if not changed:return True
    return False


def certificate(p,s):
    fixed,req,spare,possible,slack=prepare(p,s)
    options=[]
    for x in range(p.A):
        options.append([minimum(p,fixed[x],req[x],spare,m) for m in possible[x]])
    L=len(spare)
    best=None
    for i in range(L):
        for j in range(L):
            if i==j:continue
            costs=[0]+[999]*slack
            for x,domain in enumerate(possible):
                baseline=domain[0]
                costs=[min(c[i,j]+costs[u+baseline-m] for m,c in zip(domain,options[x]) if m<=baseline+u)
                       for u in range(slack+1)]
            need=costs[slack];width=(j-i)%L
            if best is None or need-width>best[0]:best=need-width,i,j,need
    if not best or best[0]<=0:return None
    diff,i,j,need=best
    # Verify each endpoint bound and the size budget independently.
    dp={0:0}
    for x,domain in enumerate(possible):
        values={}
        others=set.union(*fixed)-fixed[x]
        for m,c in zip(domain,options[x]):
            v=c[i,j]
            assert v>=0
            assert not cap_ok(p.n,req[x],fixed[x],others,m,spare[i],spare[j],v-1)
            assert cap_ok(p.n,req[x],fixed[x],others,m,spare[i],spare[j],v)
            for total,count in dp.items():
                values[total+m]=min(values.get(total+m,999),count+v)
        dp=values
    assert dp[p.n]==need
    return dict(slack=slack,start=spare[i],stop=spare[j],free=(j-i)%L,need=need)


if __name__=='__main__':
    from widen import all_data
    wires,_=inputs()
    d=json.loads((OUT/'widen.json').read_text())
    for st,r in zip(settings(),d['cells']):
        if not r['remaining']:continue
        gs=[w[st.start:st.start+a] for a,w in zip((24,20),wires)]
        p,q=[packet(st,g,True) for g in gs]
        src=all_data(st.lang)
        for md,i,j in r['remaining']:
            a,b=divmod(md,2)
            s=src[a][i:i+24]+src[b][j:j+20]
            z=p.pair(q)._replace(A=p.A-int(a==b==1))
            print(label(st),md,certificate(z,s),flush=True)
