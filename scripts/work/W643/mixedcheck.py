from check import *

def opts(w,p):
    return [w,w[::-1],[66%p]+w,w[::-1]+[66%p]]

def verify(u,v,s,p):
    def read(lines):
        hits=[tuple(map(int,l.split()[1:])) for l in lines if l.startswith('fit')]
        counts=[list(map(int,l.split()[1:])) for l in lines if l.startswith('counts')]
        assert len(hits)==len(set(hits))==sum(l[-1] for l in counts)
        assert [l[1] for l in counts]==[2*p-2,p*(p-1),p*(p//2)*((p+1)*(p-1)+2)]
        return set(hits),counts
    a,one=read(u)
    b,two=read(v)
    assert a==b
    details=[]
    for key in sorted(a):
        k,*params,h,y=key
        if k==2:
            d,e,r,t,f,g=params
            init=(r+f,g-t,t+g,r-f)
            D=(d,-e,e,d)
        else:
            c,offset=params[:2]
            init=(offset,c,1,0) if k else (c,offset,0,1)
            D=(0,1,0,0)
        tab=table(p,init,D)
        valid=[[i for i,z in enumerate(opts(w,p)) if direct(z,tab,h)==y] for w in s]
        assert all(valid)
        details.append(dict(key=key,choices=valid))
    return a,dict(forward=one,back=two,matches=details)

def control(i,p=7):
    r=rng('mixed',i)
    branch=i%3
    opt=list(reps(p))
    for _ in range(500):
        k,label,A,D=r.choice([v for v in opt if v[0]==branch])
        tab=table(p,A,D)
        h,y=[r.randrange(p+int(k!=0)) for _ in range(2)]
        if tab[66%p][h]==h or tab[66%p][y]==y:continue
        s=[]
        for j in range(9):
            for attempt in range(300):
                w=[r.randrange(p) for _ in range(3+j%3)]
                choices=[z for z,u in enumerate(opts(w,p)) if direct(u,tab,h)==y]
                if choices==[j%4]:break
            else:break
            s.append(w)
        if len(s)==9:break
    else:raise ValueError
    expected=set()
    for k,arg,A,D in opt:
        tt=table(p,A,D)
        for x in range(p+int(k!=0)):
            common_y=set(range(p+1))
            for w in s:
                common_y.intersection_update(direct(z,tt,x) for z in opts(w,p))
                if not common_y:break
            expected.update((k,*arg,x,y0) for y0 in common_y)
    assert (branch,*label,h,y) in expected
    a,b=[subprocess.check_output([TMP/'mixed7']+args,input=common.wire(s),text=True).splitlines()
         for args in ([],['inverse'])]
    actual,_=verify(a,b,s,p)
    assert actual==expected
    return len(actual)

def main():
    t=time.monotonic()
    hits=[control(i) for i in range(6)]
    print(hits,flush=True)
    a,b=[(TMP/name).read_text().splitlines() for name in ('mix','mixback')]
    _,details=verify(a,b,frame(common.data(),2),83)
    details.update(tiny=hits,seconds=time.monotonic()-t)
    print(details)
    (OUT/'mixed.json').write_text(json.dumps(details,indent=2)+'\n')
if __name__=='__main__':main()
