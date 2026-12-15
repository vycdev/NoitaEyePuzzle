"""Printed-side bound. Two independent idealizations, neither is a claim of
independence for a deterministic multiplicative generator."""
from main import *
from fractions import Fraction
from itertools import permutations, product, combinations
import math

def weights(i,method):
    if not method:
        ends=[0]+[(M*(2*j+1))//(2*i) for j in range(i)]+[M-1]
        return [b-a for a,b in zip(ends,ends[1:])]
    # Find inclusive/exclusive boundaries of the actual integer sampler.
    def lower(j):
        a,b=1,M
        while a<b:
            k=(a+b)//2
            if (i*k+M//2)//M<j:a=k+1
            else:b=k
        return a
    return [lower(j+1)-lower(j) for j in range(i+1)]

def compute(n):
    T=M-1
    # Propagate all initial card masses together. A position i that is
    # finished can never change, so scale it to the common denominator.
    mat=[[int(i==j) for j in range(n)] for i in range(n)]
    for i in range(n-1,0,-1):
        probs=weights(i,0)
        assert probs==weights(i,1) and sum(probs)==T
        acc=[0]*n
        x=mat[i]
        for j,p in enumerate(probs):
            row=mat[j]
            for z,c in enumerate(row):acc[z]+=c*p
            if j<i:
                mat[j]=[c*(T-p)+h*p for c,h in zip(row,x)]
        mat[i]=[c*T**(i-1) for c in acc]
    denom=T**(n-1)
    assert all(sum(x)==denom for x in mat)
    # Backtrack one output slot at a time through the swaps in reverse.
    q=[None]+[weights(i,1) for i in range(1,n)]
    for x in range(n):
        pos=[int(j==x) for j in range(n)]
        for i in range(1,n):
            old=pos
            pos=[v*T for v in old]
            for j in range(i):
                delta=q[i][j]*(old[i]-old[j])
                pos[j]+=delta
                pos[i]-=delta
        assert pos==mat[x]
    m=max(map(max,mat))
    arg=[(i,j) for i,row in enumerate(mat) for j,v in enumerate(row) if v==m]
    return Fraction(m,denom),arg,mat

def toy():
    # Three ranks, four cards. Rows at clocks 4 and 5 affect overlapping
    # histories. Test positions 1..3 vs 2..4 and 4..6 vs 5..7.
    m,arg,mat=compute(3)
    x=[0,1,1,2,2,1,0]
    y=[0,2,0,1,2,0,1]
    result=[]
    for uniform,inv in product([True,False],range(2)):
        rows=Counter()
        for a,b in product(range(3),range(2)):
            q=[0,1,2]
            q[2],q[a]=q[a],q[2]
            q[1],q[b]=q[b],q[1]
            if inv:q=[q.index(i) for i in range(3)]
            rows[tuple(q)]+=1 if uniform else weights(2,0)[a]*weights(1,0)[b]
        T=sum(rows.values())
        for i,j in product(range(3),repeat=2):
            assert sum(v for row,v in rows.items() if row[i]==j)==(2 if uniform else mat[j][i] if inv else mat[i][j])
        def nextcard(prev,z):return z+int(z>=prev)
        # Exact enumeration of all 6^7 row sequences, merging identical
        # printed prefixes (without assuming panel independence).
        state={((0,),(0,)):1}
        for u,v in zip(x,y):
            new=Counter()
            for (s,t),mass in state.items():
                for h,weight in rows.items():
                    new[(s+(nextcard(s[-1],h[u]),),t+(nextcard(t[-1],h[v]),))]+=mass*weight
            state=new
        single=double=0
        for (s,t),v in state.items():
            first=s[1]==s[3] and t[2]==t[4]
            second=s[4]==s[6] and t[5]==t[7]
            single+=first*v
            double+=(first and second)*v
        assert sum(state.values())==T**7
        p=Fraction(1,3) if uniform else m
        a,b=Fraction(single,T**7),Fraction(double,T**7)
        assert 0<b<=p*p and 0<a<=p
        result.append([uniform,inv,float(p),float(a),float(b)])
    return result

def counts():
    # Group by later start clock. Then count again by choosing that panel
    # first, with the early panel starting at a strictly smaller clock.
    by=Counter()
    for p,q in combinations(range(9),2):
        for a in range(1,L[p]-23):
            for b in range(1,L[q]-23):
                if a!=b:by[max(a,b)]+=1
    check={t:sum(min(t-1,L[p]-24) for p in range(9) for q in range(9)
                 if p!=q and L[q]>=t+24) for t in range(2,N-23)}
    assert by==check
    one=sum(by.values())
    assert one==sum((u-24)*(v-24)-(min(u,v)-24) for u,v in combinations(L,2))
    two=sum(by[t]*by[u] for t,u in product(by,repeat=2) if t+25<=u)
    assert two==sum(check[t]*sum(check.get(i,0) for i in range(2,t-24)) for t in check)
    return one,two

def analysis():
    m,arg,mat=compute(82)
    one,two=counts()
    printed=find([bytes(r[1:]) for r in I.E])[1]
    spans=[(max(a,b),max(a,b)+n-1) for p,a,q,b,n,r in printed if r>=7]
    assert len(spans)==2 and spans[0][1]<spans[1][0]
    limits={law:dict(marginal=float(p),one=float(one*p**7),two=float(two*p**14))
            for law,p in [('uniform',Fraction(1,82)),('rounded',m)]}
    return dict(toy=toy(),exact=str(m),arg=arg,starts=one,pairs=two,bounds=limits,
                printed_late=spans,threshold=(.01/two)**(1/14))

def fresh_masks(r,law):
    out=[]
    for t in range(N):
        m=list(range(82))
        if law=='uniform':r.shuffle(m)
        else:
            for i in range(81,0,-1):
                k=(2*i*r.randrange(1,M)+M)//(2*M)
                m[i],m[k]=m[k],m[i]
        out.append(bytes(m))
    return out

def check_print(lists0,q,inv):
    g=literal(lists0,D,q,inv)
    assert literal(g,D,q,1-inv)==lists0
    perms=q if not inv else [bytes(x.index(i) for i in range(82)) for x in q]
    assert list(map(bytes,K.print_cards(W.D,1,lists0,82,perms)))==g
    return g

def collect(meta):
    data={}
    for lang,law in C.CELLS:
        vals={}
        for i in range(100):
            rec=sample(lang,law,i,'W819-ideal')
            source_check(lang,law,i,rec,'W819-ideal')
            z=rec[4]
            s=MENU[i%4]
            inv=s[1]
            u=meta['arg'][0][inv]
            worst=[bytes(K.s.sd_encode(W.D,[u]*n,D[0])) for n in L]
            for name in ('uniform','rounded','generator'):
                q=masks(BASE,s[0])[1] if name=='generator' else fresh_masks(rng('ideal',lang,law,i,name),name)
                for tag,rows in [('interrupted',z),('constant',worst)]:
                    g=check_print(rows,q,inv)
                    n,hits=find(g)
                    k=name+'-'+tag
                    if k not in vals:vals[k]=[Counter(),Counter()]
                    vals[k][0][n]+=1
                    vals[k][1][max([0]+[v[5] for v in hits])]+=1
        data[lang+'-'+law]=vals
        print(lang,law,vals,flush=True)
    return data

if __name__=='__main__':
    t=time.perf_counter()
    meta=analysis()
    print({k:v for k,v in meta.items() if k!='exact'},flush=True)
    meta['practice']=collect(meta)
    meta['seconds']=time.perf_counter()-t
    save('ideal.json',meta)
