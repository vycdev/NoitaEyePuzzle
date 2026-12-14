from check import *

def classify(p):
    # Compare characteristic conditions directly to all conjugates, over F5.
    matrices=list(product(range(p),repeat=4))
    gl=[m for m in matrices if det(m,p)!=0 and norm(m,p)==m]
    admissible=set()
    for d in matrices:
        for e in matrices[1:]:
            a,b,c,f=d
            u,v,w,z=e
            if (a+f)%p or (det(d,p)+u+z)%p or (a*z+f*u-b*w-c*v)%p or det(e,p):continue
            admissible.add((d,e))
    def change(h,m):
        k=pow(det(h,p),-1,p)
        return tuple(v*k%p for v in mul(mul(h,m,p),adj(h),p))
    reps=[((0,s,0,0),(0,1,0,0)) for s in range(p)]
    reps.extend(((0,1,t,0),(t,0,0,0)) for t in range(1,p))
    orbit={(change(g,d),change(g,e)) for g in gl for d,e in reps}
    assert admissible==orbit
    return gl,len(orbit)

def action(m,h,p):
    a,b,c,d=m
    u,v=(a,c) if h==p else (a*h+b,c*h+d)
    return u*pow(v,-1,p)%p if v%p else p

def steps(t,m,p):
    return [[action(mul((1+t*x*x,x,t*x,1),m,p),h,p) for h in range(p+1)] for x in range(p)]

def parse(lines,s,p,r):
    assert len(lines)==1+int(lines[-1].split()[-1])
    counts=list(map(int,lines[-1].split()))
    assert counts[0]==(p-1)*p*(p*p-1)*(p+1)
    hits=set()
    for row in lines[:-1]:
        t,a,b,c,d,h,y=map(int,row.split()[1:])
        m=norm((a,b,c,d),p)
        tab=steps(t,m,p)
        assert all(direct(w[::1-2*r],tab,h)==y for w in s)
        hits.add((t,m,h,y))
    assert len(hits)==counts[-1]
    return counts,hits

def control(i,tables,p=5):
    r=rng('double',i)
    for _ in range(300):
        key=r.choice(list(tables))
        h,y=r.randrange(p+1),r.randrange(p+1)
        s=[]
        for j in range(9):
            for attempt in range(100):
                w=[r.randrange(p) for _ in range(4+j%4)]
                if direct(w,tables[key],h)==y:break
            else:break
            s.append(w[::1-2*(i%2)])
        if len(s)==9:break
    else:raise ValueError
    for rev in range(2):
        words=[w[::1-2*rev] for w in s]
        expect=set()
        for (t,m),tab in tables.items():
            for x in range(p+1):
                end=direct(words[0],tab,x)
                if all(direct(w,tab,x)==end for w in words[1:]):
                    expect.add((t,m,x,end))
        lines=subprocess.check_output([TMP/'double5']+['inverse']*rev,
                                      text=True,input=common.wire(s)).splitlines()
        counts,actual=parse(lines,s,p,rev)
        assert actual==expect
        if rev==i%2:assert (*key,h,y) in actual
    return len(actual)

def affine(s):
    out=[]
    for rev in range(2):
        words=[w[::1-2*rev] for w in s]
        hist=[0]*9
        check=[0]*9
        for c in range(1,83):
            terms=[]
            for w in words:
                coef=[pow(c,j,83) for j in range(len(w))][::-1]
                terms.append((pow(c,len(w),83),sum(coef)%83,sum(x*y for x,y in zip(w,coef))%83,
                              sum(x*x*y for x,y in zip(w,coef))%83))
            for a in range(83):
                for b in range(83 if c==1 else 1):
                    starts=set(range(83))
                    for j,(scale,offset,u,v) in enumerate(terms):
                        z=(offset*b+u*a+v)%83
                        if not j:ref=[(scale*h+z)%83 for h in range(83)]
                        else:starts={h for h in starts if ref[h]==(scale*h+z)%83}
                        hist[j]+=len(starts)
                        if not starts:break
                    ends=set(range(83))
                    for j,w in enumerate(words):
                        fac,shift=1,0
                        for x in reversed(w):
                            fac=fac*pow(c,-1,83)%83
                            shift=(shift-x*x-a*x-b)*pow(c,-1,83)%83
                        if not j:inv=[(fac*y+shift)%83 for y in range(83)]
                        else:ends={y for y in ends if inv[y]==(fac*y+shift)%83}
                        check[j]+=len(ends)
                        if not ends:break
        assert hist==check
        out.append(hist)
    return out

def main():
    t=time.monotonic()
    gl,n=classify(5)
    tables={(j,m):steps(j,m,5) for j in range(1,5) for m in gl}
    tiny=[control(i,tables) for i in range(12)]
    s=frame(common.data(),2)
    a=affine(s)
    print(n,tiny,a,flush=True)
    records=[parse((TMP/name).read_text().splitlines(),s,83,r) for r,name in enumerate(('dbl','dblback'))]
    assert records[0][0]==records[1][0]
    out=dict(leading_pairs=n,tiny=tiny,affine=a,counts=records[0][0],
             hits=[sorted(z[1]) for z in records],seconds=time.monotonic()-t)
    print(out)
    (OUT/'double.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
