from common import *
def inverse(p):
    q=[0]*len(p)
    for i,v in enumerate(p):q[v]=i
    return q
def codec(k,seq,decode):
    n=len(k['deck']);R=k['read'];A=len(R);loc=inverse(k['deck']);U=[inverse(u) for u in k['actions']]
    spare=min(set(range(n))-set(R));last=-1;h=[0]*k.get('H',0);out=[]
    assert k['id'] in ['CG8','IS8','K0','LF4']
    for v in seq:
        sites=R[:] if k['id']!='LF4' else [R[(sum(h)-a)%A] for a in range(A)]
        p=loc[:]
        if last>=0 and loc[last] in sites:
            other=loc.index(spare);p[last],p[other]=spare,loc[last]
        a=sites.index(p[v]) if decode else v;c=v if decode else p.index(sites[a]);assert c!=last
        out.append(a if decode else c);last=c;loc=[U[a][p] for p in loc]
        if k['id']=='LF4':h=h[1:]+[a]
    return out
def verify(q):
    k=q['key'];n=len(k['deck']);assert sorted(k['deck'])==list(range(n))
    assert all(sorted(u)==list(range(n)) for u in k['actions'])
    for pt,ct in zip(q['pt'],q['S']):assert codec(k,pt,False)==ct and codec(k,ct,True)==pt
    return sum(map(len,q['pt']))
