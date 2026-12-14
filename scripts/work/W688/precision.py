"""Exact rational margins, widened arithmetic and an independent direct scan."""
from collections import defaultdict
import json
import time
from replay import A,P,S,pick,f32,ii,save,R
from census import cut

D=10**19
CNUM=4656612875
ONE=1<<94
# 53 or 64 significand bits including the leading one, all numbers normal.
def rounded(q,r,d):
    return q+int(2*r>d or (2*r==d and q%2))


def constant(b):
    h=b+30
    q,r=divmod(CNUM<<h,D)
    return rounded(q,r,D)<<(94-h)


def wide(s,i,kind,cm,ub,b,fused):
    u=ii.rn(constant(cm)*s,ub)
    if kind=='T':
        return ii.rn((i+1)*u,b)>>94
    prod=u*i
    if not fused:
        prod=ii.rn(prod,b)
    return ii.rn(prod+ONE//2,b)>>94


def v06(s,i):
    # W677 first rounds the integer arguments, then converts to binary64,
    # adds 1/2 before narrowing. Check against integer emulation.
    a=int(f32((f32(s)/f32(P))*i+0.5))
    assert a==ii.rn(ii.rn(s,24)*i+(1<<30),24)>>31
    return a


def split(i,j):
    lo,hi=1,P
    while lo<hi:
        m=(lo+hi)//2
        if v06(m,i)<j:
            lo=m+1
        else:
            hi=m
    return lo


def math_audit():
    rows=[]
    for rule in ['R','T']:
        least=(D,None)
        checked=0
        differences=0
        for i in range(83):
            for j in range(1,i+2):
                v=i if rule=='R' else i+1
                gap=j*D-(D//2 if rule=='R' else 0)
                edge=min(P,(gap+v*CNUM-1)//(v*CNUM)) if v else P
                assert edge==cut(i,j,rule)
                for s in (edge-1,edge):
                    if not 1<=s<P:
                        continue
                    delta=abs(v*s*CNUM-gap)
                    if delta<least[0]:
                        least=(delta,[s,i,j])
                    expected=j-int(s<edge)
                    assert pick(s,i,rule)==expected
                    for cm in [53,64]:
                        for ub in [53,64]:
                            for b in [53,64]:
                                for fused in ([True,False] if rule=='R' else [False]):
                                    checked+=1
                                    differences+=wide(s,i,rule,cm,ub,b,fused)!=expected
        # Conservative error budget for four normal, rounded operations.
        bound=84*((1<<53)+1)**4-84*(1<<212)
        assert least[0]*(1<<212)>D*bound and not differences
        rows.append(dict(rule=rule,min_numerator=least[0],denominator=D,at=least[1],
                         lower_margin=least[0]/D,error_bound=bound/(1<<212),cases=checked,fail=differences))
    return rows


def compare_float():
    total=0
    diff=[]
    for i in range(1,83):
        for j in range(1,i+1):
            t=cut(i,j,'F')
            v=split(i,j)
            for x in {t-1,t,v-1,v}:
                assert v06(x,i)==j-int(x<v)
                assert ii.pick(x,i,'F')==j-int(x<t)
            if t!=v:
                total+=abs(v-t)
                diff.append([i,j,t,v])
    rows=[]
    for f in (lambda j: cut(82,j,'F'),lambda j:split(82,j)):
        rows.append([f(33),f(34),f(34)-f(33)])
    s=S
    mismatch=[]
    for i in range(82,0,-1):
        s=ii.advance(s)
        if v06(s,i)!=pick(s,i,'F'):
            mismatch.append(i)
    return dict(bin33=rows,changes=len(diff),pairs=total,examples=diff[:6],at_S=mismatch)


def direct():
    report=json.loads((R/'future.json').read_text())
    out=[]
    for v in report['runs']:
        rule,base=v['adapter'],v['ref']
        states=defaultdict(list)
        for i in range(1,83):
            for j in range(1,i+1):
                a=cut(i,j,rule)
                b=cut(i,j,base)
                for s in range(min(a,b),max(a,b)):
                    assert ii.pick(s,i,rule)!=ii.pick(s,i,base)
                    states[s].append(i+1)
        assert len(states)==v['post_states']
        x=S
        first=0
        while x not in states:
            x=x*A%P
            first+=1
            assert first<P
        assert first>83
        for hit in v['earliest']:
            if hit['period']==0:
                assert first==hit['stop']+hit['after'] and x==hit['post']
                assert hit['width']==min(states[x])
        out.append(dict(rule=rule,first=first,post=x,widths=states[x]))
    return out


if __name__=='__main__':
    a=time.monotonic()
    report=dict(margins=math_audit(),w677=compare_float(),scan=direct(),elapsed_s=time.monotonic()-a)
    print(report)
    save('precision.json',report)
