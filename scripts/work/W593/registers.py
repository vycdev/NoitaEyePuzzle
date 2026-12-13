"""Matrix-register extension. State outputs are compared in full."""
from run import OUT,read,arms,F,rng,json,time
from checks import combine,register
from poly import ONE,shift


def residuals(rows):
    n=len(rows[0])
    diff={len(t)-n:F.sub(tuple(t[::-1]),tuple(rows[0][::-1])) for t in rows[1:]}
    q=F.sub(shift(diff[3],1),diff[4])
    return [F.add(a,F.mul(q,(1,)*j)) for j,a in diff.items()]


def independently(rows):
    # Work from the opposite end of the record using left-to-right Horner updates.
    base=rows[0]
    def symbol(i,d):
        return rows[i][-1-d] if 0<=d<len(rows[i]) else 0
    def coeff(i,d):
        return symbol(i,d)-symbol(0,d)
    polynomials=[]
    for i,t in enumerate(rows[1:],1):
        gap=len(t)-len(base)
        # Through degree max(n0+j-1,n0+3+j-1).
        v=[]
        for d in reversed(range(len(t)+3)):
            c=coeff(i,d)+sum(coeff(3,d-k-1)-coeff(1,d-k) for k in range(gap))
            v.append(c%83)
        polynomials.append(tuple(reversed(v)))
    return polynomials


def verify(rows):
    eq=residuals(rows)
    h,w=F.ideal(eq,True)
    check=independently(rows)
    assert h and all(combine((1,b,0))==a for a,b in zip(eq,check))
    assert all(not register(t[::-1],h,(),83) for t in check)
    terms=[(c,check[i],k) for i,v in w.items() for k,c in enumerate(v)]
    assert combine(*terms)==h
    order=min(k for t in check for k,c in enumerate(t) if c)
    assert h[order]!=0 and not any(h[:order])
    return dict(H=h,weights=w,order=order)


def trajectory(t,T,v,w,b):
    for c in t:
        v=tuple((sum(a*z for a,z in zip(row,v))+u*c+d)%83 for row,u,d in zip(T,w,b))
    return v


def nilpotent(rows,k):
    T=[[int(i==j+1) for j in range(k)] for i in range(k)]
    values=[trajectory(t,T,[17]*k,[1]+[0]*(k-1),[3]*k) for t in rows]
    return len(set(values))==1


def plants():
    R=rng('matrix',0)
    lengths=[98,102,117,101,136,123,118,119,113]
    rows=[[R.randrange(83) for _ in range(n)] for n in lengths]
    T=[[1,1,0,0],[0,1,0,0],[0,0,2,0],[0,0,0,2]]
    params=(T,[0,5,4,0],[1,0,0,0],[3,0,-4,0])
    for t in rows:t[-1]=(19-sum(t[:-1])-8*len(t))%83
    assert {trajectory(t,*params) for t in rows}=={(19,5,4,0)}
    assert verify(rows)['H']==(82,1)
    rows[-1][-1]=(rows[-1][-1]+1)%83
    assert trajectory(rows[-1],*params)!=(19,5,4,0)
    assert verify(rows)['H']==ONE
    for t in rows:t[-3:]=[7,19,4]
    assert nilpotent(rows,3) and verify(rows)['H']==shift(ONE,3)
    rows[-1][-1]=5
    assert not nilpotent(rows,3) and verify(rows)['H']==ONE


def main():
    start=time.perf_counter()
    plants()
    data,_=read()
    out={}
    for name,rows,free in arms(data):
        if not free:continue
        z=verify(rows)
        k=z['order']
        if z['H']==shift(ONE,k):
            # Directly test the sharp example including a bias independent of the input.
            if k: z['attained']=nilpotent(rows,k)
            assert not nilpotent(rows,k+1)
        out[name]=z
        print(name,z['H'],z.get('attained'))
    out.update(seconds=time.perf_counter()-start)
    (OUT/'registers.json').write_text(json.dumps(out)+'\n')


if __name__=='__main__':main()
