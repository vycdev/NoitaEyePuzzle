"""Integer coefficient replay of third-digit ceiling and supplied-digit trials."""
from math import comb,log,prod
from time import perf_counter
from random import Random
from hashlib import sha256
from replay_frame import OUT,read,json

C=comb(83,41)


def regenerate(f,b,d,k,arm):
    rng=Random(int(sha256(('W476|%s|%d'%(arm,k)).encode()).hexdigest(),16))
    labels=list(range(9)) if arm=='independent2' else [v//(25,5,1)[d]%5 for v in f]
    weights={}
    for v in sorted(set(labels)):
        half=sorted(rng.sample(range(83),41))
        weights[v]=list(range(83))+half+half
    out=[]
    for y,x in zip(labels,b):
        tail=x[:24]
        while len(tail)<len(x):
            z=weights[y][rng.randrange(165)]
            if z!=tail[-1]:
                tail.append(z)
        out.append(tail)
    return out


def factors(b,w):
    # For each observed transition multiply by 3 on arrival, by 82/81 on departure.
    # A reset has ratio 3*81/82. Keep the denominator factors even if cancellable.
    out=[]
    for row,(a,c) in zip(b,w):
        yes=[1]*83
        no=[1]*83
        retained={23,*a,*c}
        for t in a+c:
            if t-1 in retained:
                yes[row[t-1]]*=82
                no[row[t-1]]*=81
                yes[row[t]]*=3
            else:
                yes[row[t]]*=243
                no[row[t]]*=82
        out.append(list(zip(no,yes)))
    return out


def coeff(rows):
    a=[1]
    neutral=0
    for part in zip(*rows):
        x=y=1
        for low,high in part:
            x*=low
            y*=high
        if x==y==1:
            neutral+=1
        else:
            a=[x*a[0]]+[x*i+y*j for i,j in zip(a[1:42],a[:41])]+([y*a[-1]] if len(a)<42 else [])
    return sum(v*comb(neutral,41-i) for i,v in enumerate(a))


def ratio(f,d,fac,solo):
    groups={}
    for i,x in enumerate(f):
        groups.setdefault(x//(25,5,1)[d]%5,[]).append(i)
    active=[g for g in groups.values() if len(g)>1]
    num=prod(coeff([fac[i] for i in g])*C**(len(g)-1) for g in active)
    den=prod(solo[i] for g in active for i in g)
    return num,den


def main():
    start=perf_counter()
    f,b,w=read()
    output={}
    ref=json.loads((OUT/"lr.json").read_text())["oracle"][2]
    # Conservative upper contribution rounded up to 12 decimals and
    # inflation by 1+1e-20 for masked gaps (bound in report).
    unit=10**12
    inflate=10**20
    total=0
    for j in range(4096):
        x=regenerate(f,b,2,3*j+2,"ceiling")
        fac=factors(x,w)
        num,den=ratio(f,2,fac,[coeff([r]) for r in fac])
        total+=max(0,unit-(4*den*inflate*unit)//(num*(inflate+1)))
    mean=total/(unit*4096)
    upper=.2+mean+(log(3000)/8192)**.5
    assert abs(upper-ref["bound"])<1e-10
    output.update(ceiling=upper,mean=mean)
    print(output,flush=True)
    data=json.loads((OUT/"confirm.json").read_text())["rows"]
    for arm in ("confirm","independent2"):
        hits=[0]*3
        for j in range(6144 if arm=="confirm" else 4096):
            x=regenerate(f,b,j%3,j,arm)
            fac=factors(x,w)
            solo=[coeff([r]) for r in fac]
            for d in ([j%3] if arm=="confirm" else range(3)):
                num,den=ratio(f,d,fac,solo)
                assert abs(num-4*den)*inflate>num
                hits[d]+=num>4*den
        assert hits==[r["alt" if arm=="confirm" else "null"] for r in data]
        output[arm]=hits
        print(arm,hits,flush=True)
    output["seconds"]=perf_counter()-start
    (OUT/"exact_lr.json").write_text(json.dumps(output,indent=2)+"\n")


if __name__=="__main__":
    main()
