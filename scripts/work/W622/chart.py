import json,sys,time,hashlib
from common import OUT,TMP,LENGTHS,rng,data,wire
from main import invoke

def val(x,A,B):
    if A==-2:return x
    if A==-1:return x**2+B*x
    return x**3+A*x**2+B*x

def scan(name,s,p,A):
    rows,t=invoke(name,f'{p} {A}\n'+wire(s))
    assert len(rows)==(p-1)*(1 if A==-2 else p)
    assert all(v[0]==p*p and v==sorted(v,reverse=True) and len(v)==9 for v in rows)
    return rows,t

def direct(s,p,A):
    for B in range(1 if A==-2 else p):
        for c in range(1,p):
            row=[0]*9
            for b in range(p):
                for h in range(p):
                    for j,v in enumerate(s):
                        y=h
                        for x in v:y=(c*y**3+val(x,A,B)+b)%p
                        if j==0:target=y
                        if y!=target:break
                        row[j]+=1
            yield row

def controls():
    small=0
    for p in (5,11):
        r=rng('chartTiny',p)
        s=[[r.randrange(p) for x in range(j+1)] for j in range(9)]
        for A in range(-2,p):
            expected=list(direct(s,p,A))
            for name in ('chart','chartcheck'):
                assert scan(name,s,p,A)[0]==expected
            small+=sum(v[0] for v in expected)
    hits=[]
    for i in range(24):
        r=rng('chartPlant',i)
        A=[-2,-1,r.randrange(83)][i%3]
        B=0 if A==-2 else r.randrange(83)
        c=r.randrange(1,83)
        b,h,y=[r.randrange(83) for _ in range(3)]
        s=[]
        for n in LENGTHS:
            while True:
                z=h
                seq=[]
                while len(seq)<n-2:
                    x=r.randrange(83)
                    if x!=(seq[-1] if seq else 66):
                        seq.append(x)
                        z=(c*z**3+val(x,A,B)+b)%83
                ok=[x for x in range(83) if x!=seq[-1] and (c*z**3+val(x,A,B)+b)%83==y]
                if ok:break
            s.append(seq+[ok[0]])
        # Limit the expensive systematic tests to the planted chart by
        # supplying its evaluated signs to the linear-input branch.
        transformed=[[val(x,A,B)%83 for x in v] for v in s]
        f,t=scan('chart',transformed,83,-2)
        g,w=scan('chartcheck',transformed,83,-2)
        assert f==g and f[c-1][-1]
        hits.append([len({val(x,A,B)%83 for x in range(83)}),f[c-1][-1]])
    return dict(small=small,hits=hits)

def main():
    name=sys.argv[1]
    start=time.monotonic()
    if name=='controls':
        info=controls()
    else:
        rev=int(sys.argv[2])
        s=[v[1:][::(-1 if rev else 1)] for v in data()]
        raw=bytearray()
        totals=[]
        times=[]
        for A in range(-2,83):
            rows,t=scan(name,s,83,A)
            times.append(t)
            sub=list(map(sum,zip(*rows)))
            totals.append(sub)
            for row in rows:
                for v in row:raw.extend(v.to_bytes(2,'little'))
            if (A+2)%10==0 or sub[-1]:print(name,rev,A,t,sub,flush=True)
        name+=str(rev)
        (TMP/(name+'.bin')).write_bytes(raw)
        info=dict(times=times,sha256=hashlib.sha256(raw).hexdigest(),
                  size=len(raw),totals=totals,overall=list(map(sum,zip(*totals))))
        assert info['overall'][0]==3939033754
    info['seconds']=time.monotonic()-start
    print(info.get('overall',info),info['seconds'])
    (OUT/('chart_'+name+'.json')).write_text(json.dumps(info,indent=1)+'\n')

if __name__=='__main__':main()
