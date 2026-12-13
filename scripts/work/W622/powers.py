import json,sys,math,time,hashlib
from common import OUT,TMP,data,wire,LENGTHS,rng
from main import invoke

def exponents(p):
    units=[e for e in range(1,p-1) if math.gcd(e,p-1)==1]
    for e in units:
        d=pow(e,-1,p-1)
        assert all(pow(pow(x,e,p),d,p)==x for x in range(p))
    return units

def scan(name,s,p,es,ks):
    params=[p,min(es),max(es)+1,min(ks),max(ks)+1]
    rows,t=invoke(name,' '.join(map(str,params))+'\n'+wire(s))
    assert len(rows)==len(es)*len(ks)*(p-1)
    result={}
    for e in es:
        for k in ks:
            for c in range(1,p):
                row=rows[len(result)]
                assert len(row)==9 and row[0]==p*p and row==sorted(row,reverse=True)
                result[e,k,c]=row
    return result,t

def dual(key,p):
    e,k,c=key
    d=pow(e,-1,p-1)
    return d,k,pow(c,-d,p)

def brute(key,p,s):
    e,k,c=key
    counts=[0]*9
    for b in range(p):
        for h in range(p):
            for j,row in enumerate(s):
                y=h
                for x in row:y=(c*pow(y,e,p)+pow(x,k,p)+b)%p
                if j==0:end=y
                if y!=end:break
                counts[j]+=1
    return counts

def controls():
    small=0
    for p in (5,11):
        u=exponents(p)
        r=rng('powerTiny',p)
        s=[[r.randrange(p) for x in range(j+1)] for j in range(9)]
        f,t=scan('powers',s,p,u,u)
        b,w=scan('powercheck',s,p,u,u)
        for key,row in f.items():
            assert row==brute(key,p,s)==b[dual(key,p)]
            small+=row[0]
    u=exponents(83)
    hits=[]
    for i in range(24):
        r=rng('powerPlant',i)
        e,k=r.choice(u),r.choice(u)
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
                        z=(c*pow(z,e,83)+pow(x,k,83)+b)%83
                x=pow(y-c*pow(z,e,83)-b,pow(k,-1,82),83)
                if x!=seq[-1]:break
            s.append(seq+[x])
        f,t=scan('powers',s,83,[e],[k])
        d=pow(e,-1,82)
        b,w=scan('powercheck',s,83,[d],[k])
        assert all(b[dual(key,83)]==v for key,v in f.items())
        assert f[e,k,c][-1]
        hits.append(f[e,k,c][-1])
    return dict(small=small,hits=hits)

def main():
    name=sys.argv[1]
    start=time.monotonic()
    if name=='controls':
        info=controls()
    else:
        s=[v[1:] for v in data()]
        u=exponents(83)
        path=TMP/(name+'.bin')
        raw=bytearray()
        totals=[]
        times=[]
        for i,e in enumerate(u):
            d=e if name=='powers' else pow(e,-1,82)
            cells,t=scan(name,s,83,[d],u)
            times.append(t)
            sub=[0]*9
            for k in u:
                for c in range(1,83):
                    key=e,k,c
                    row=cells[key if name=='powers' else dual(key,83)]
                    sub=[x+y for x,y in zip(sub,row)]
                    for v in row:raw.extend(v.to_bytes(2,'little'))
            totals.append(sub)
            print(i,e,t,sub,flush=True)
        path.write_bytes(raw)
        info=dict(times=times,exponents=u,sha256=hashlib.sha256(raw).hexdigest(),
                  size=len(raw),totals=totals,overall=list(map(sum,zip(*totals))))
    info['seconds']=time.monotonic()-start
    print(info.get('overall',info),info['seconds'])
    (OUT/('power_'+name+'.json')).write_text(json.dumps(info,indent=1)+'\n')

if __name__=='__main__':main()
