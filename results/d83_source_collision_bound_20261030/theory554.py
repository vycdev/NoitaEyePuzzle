"""Independent integer/permutation check of the D_p source-path identity."""
from common554 import *
import itertools, collections
def mul(g,h,p):return (g[0]*h[0],(g[1]+g[0]*h[1])%p)
def inv(g,p):return (g[0],(-g[0]*g[1])%p)
def act(g,x,p):return (g[0]*x+g[1])%p
def step(d,h,j,p):return mul(mul(inv(h,p),d,p),j,p)
def perm(g,p):return tuple(act(g,x,p) for x in range(p))
def pmul(g,h):return tuple(g[x] for x in h)
def pinv(g):return tuple(g.index(x) for x in range(len(g)))
def relative(read,H,x,y,p):
    d=(1,0);hits=[];lower=[];collided=H[x[0]]==H[y[0]]
    common=True
    for t,(a,b) in enumerate(zip(x,y)):
        hits.append(int(read[a]==act(d,read[b],p)))
        if t:common &= a==b
        lower.append(int(t>0 and collided and common))
        d=step(d,H[a],H[b],p)
    return hits,lower
def physical(read,H,x,y,p):
    g=j=tuple(range(p));out=[]
    for a,b in zip(x,y):
        out.append(int(g[read[a]]==j[read[b]]))
        g=pmul(g,perm(H[a],p));j=pmul(j,perm(H[b],p))
    return out
def nc(H):
    R=sum(s==1 and b!=0 for s,b in H);F=[b for s,b in H if s==-1];c=collections.Counter(F)
    return R*len(F)+(len(F)**2-sum(v*v for v in c.values()))//2
def run():
    clock('stage1_theory_before')
    proto=json.loads((D/'PROTOCOL.json').read_text());cases=[];witness=None
    for p in proto['theory_cases_before_execution']['primes']:
        group=list(itertools.product((1,-1),range(p)))
        gp=trans=word=0
        for g,h in itertools.product(group,repeat=2):
            assert perm(mul(g,h,p),p)==pmul(perm(g,p),perm(h,p));gp+=1
        for g in group:assert perm(inv(g,p),p)==pinv(perm(g,p))
        for A in proto['theory_cases_before_execution']['alphabets']:
            read=list(range(A));pools=[[h for h in group if a not in [act(h,b,p) for b in read]] for a in read]
            tuples=list(itertools.product(*pools));ids=sorted(set(i*(len(tuples)-1)//11 for i in range(12)))
            words=list(itertools.product(range(A),repeat=3));checks=0
            for idx in ids:
                H=tuples[idx]
                brute=sum(mul(h,j,p)!=mul(j,h,p) for h,j in itertools.combinations(H,2))
                assert nc(H)==brute
                for d in group:
                    for a,b in itertools.product(range(A),repeat=2):
                        # Independently compose permutations h_a^-1 d h_b.
                        got=pmul(pmul(pinv(perm(H[a],p)),perm(d,p)),perm(H[b],p))
                        assert perm(step(d,H[a],H[b],p),p)==got;trans+=1
                for x,y in itertools.product(words,repeat=2):
                    a,b=relative(read,H,x,y,p);expected=physical(read,H,x,y,p)
                    assert canonical(a)==canonical(expected)
                    if x[0]!=y[0]:assert all(l<=h for l,h in zip(b,a))
                    checks+=1
                if witness is None:
                    for x,y in itertools.product(words,repeat=2):
                        if x[0]==y[0]:continue
                        for J in (tuples[k] for k in ids):
                            if [h[0] for h in H]!=[h[0] for h in J]:continue
                            if [[u==v for v in H] for u in H]!=[[u==v for v in J] for u in J]:continue
                            u,_=relative(read,H,x,y,p);v,_=relative(read,J,x,y,p)
                            if sum(u[1:])!=sum(v[1:]):
                                witness=dict(p=p,A=A,read=read,H=H,J=J,x=x,y=y,rewards_H=u,rewards_J=v,identical_collision_partition=True,identical_letterwise_split=True);break
                        if witness:break
            cases.append(dict(p=p,A=A,legal_tuple_space=len(tuples),assignments=len(ids),ordered_word_pairs=checks,expected_discrepancies=0,actual_discrepancies=0))
    counter=[]
    for A in (27,30):
        read=list(range(A));H=[(-1,(A+2*a)%83) for a in read]
        assert all(read[a] not in [act(H[a],b,83) for b in read] for a in read)
        assert len(set(H))==A
        x=[0]+[2]*32;y=[1]+[2]*32
        got,_=relative(read,H,x,y,83);assert got==[0]*33 and physical(read,H,x,y,83)==got
        counter.append(dict(A=A,read=read,updates=H,unordered_noncommuting=nc(H),collision_mass=0,S2=0,source_x=x,source_y=y,scope='fork followed by common constant suffix; not asserted to be the nine-book natural law'))
    assert witness
    save('THEORY_CHECKS.json',dict(status='PASS',cases=cases,group_product_checks=gp,relative_transition_checks=trans,scalar_insufficiency_witness=witness,counterexample_family=counter,canonical_comparisons=True))
    clock('stage1_theory_check_checkpoint')
if __name__=='__main__':run()
