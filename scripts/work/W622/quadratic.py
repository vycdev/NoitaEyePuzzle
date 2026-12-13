import json,sys,time,hashlib
from common import OUT,TMP,LENGTHS,rng,data,wire
from main import invoke

def scan(s,p,a,lo,hi,back):
    rows,t=invoke('quadratic',f'{p} {back} {a} {lo} {hi}\n'+wire(s))
    assert len(rows)==(p-1)*(hi-lo)
    assert all(v[0]==p*p and v==sorted(v,reverse=True) and len(v)==9 for v in rows)
    return rows,t

def direct(s,p,a,b,c):
    out=[0]*9
    for start in range(p):
        for z in range(p):
            for j,row in enumerate(s):
                h=start
                for x in row:h=(c*(h+x)**3+a*x*x+b*x+z)%p
                if j==0:y=h
                if h!=y:break
                out[j]+=1
    return out

def controls():
    small=0
    for p in (5,11):
        r=rng('quadTiny',p)
        s=[[r.randrange(p) for x in range(j+1)] for j in range(9)]
        for a in range(1,p):
            expected=[direct(s,p,a,b,c) for b in range(p) for c in range(1,p)]
            for back in (0,1):
                assert scan(s,p,a,0,p,back)[0]==expected
            small+=sum(v[0] for v in expected)
    hits=[]
    for i in range(24):
        r=rng('quadPlant',i)
        a,b,c=r.randrange(1,83),r.randrange(83),r.randrange(1,83)
        z,h,y=[r.randrange(83) for _ in range(3)]
        s=[]
        for n in LENGTHS:
            while True:
                k=h
                seq=[]
                while len(seq)<n-2:
                    x=r.randrange(83)
                    if x!=(seq[-1] if seq else 66):
                        seq.append(x)
                        k=(c*(k+x)**3+a*x*x+b*x+z)%83
                ok=[x for x in range(83) if x!=seq[-1] and (c*(k+x)**3+a*x*x+b*x+z)%83==y]
                if ok:break
            s.append(seq+[ok[0]])
        f,t=scan(s,83,a,b,b+1,0)
        g,w=scan(s,83,a,b,b+1,1)
        assert f==g and f[c-1][-1]
        hits.append(f[c-1][-1])
    return dict(small=small,hits=hits)

def main():
    name=sys.argv[1]
    start=time.monotonic()
    if name=='controls':
        info=controls()
    else:
        rev=int(name)
        s=[v[1:][::(-1 if rev else 1)] for v in data()]
        raw=bytearray()
        totals=[]
        times=[]
        for a in range(1,83):
            rows,t=scan(s,83,a,0,83,0)
            inv,u=scan(s,83,a,0,83,1)
            assert inv==rows
            times.append([t,u])
            sub=list(map(sum,zip(*rows)))
            totals.append(sub)
            for row in rows:
                for v in row:raw.extend(v.to_bytes(2,'little'))
            if a%10==1 or sub[-1]:print(rev,a,t,u,sub,flush=True)
        (TMP/('quad'+name+'.bin')).write_bytes(raw)
        info=dict(times=times,sha256=hashlib.sha256(raw).hexdigest(),
                  size=len(raw),totals=totals,overall=list(map(sum,zip(*totals))))
        assert info['overall'][0]==82*82*83**3
    info['seconds']=time.monotonic()-start
    print(info.get('overall',info),info['seconds'])
    (OUT/('quad'+name+'.json')).write_text(json.dumps(info,indent=1)+'\n')

if __name__=='__main__':main()
