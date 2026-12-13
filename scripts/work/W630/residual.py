"""Cross-check necessary overlap bounds on individual shifted glyph sets."""
from affine import vectors, G
from trial import SIZE, OUT, inputs, path
import subprocess, time, itertools, json, random
from collections import Counter

def classify(wire,delta,binary):
    assert len(wire)==len(delta)==sum(SIZE)
    groups={}
    start=0
    panel=False
    for n in SIZE:
        x=wire[start:start+n]
        d=delta[start:start+n]
        if binary:
            a=b=0
            for y,z in zip(x,d):
                a|=1<<y
                b|=1<<z
                groups[z]=groups.get(z,0)|(1<<y)
            panel|=bin(a).count('1')>30*bin(b).count('1')
        else:
            panel|=len(set(x))>30*len(set(d))
            for y,z in zip(x,d):
                groups.setdefault(z,set()).add(y)
        start+=n
    size=(lambda x:bin(x).count('1')) if binary else len
    high=[29]*83
    low=[0]*83
    for a,b in itertools.permutations(groups,2):
        i=(a-b)%83
        high[i]=min(high[i],60-size(groups[a]|groups[b]))
        low[i]=max(low[i],size(groups[a]&groups[b]))
    return (panel,max(map(size,groups.values()))>30,min(high)<0,
            min(h-l for h,l in zip(high,low))<0,sum(high[1:])<870,sum(low)>870)

def main():
    start=time.monotonic()
    rng=random.Random(630)
    wire=b''.join(inputs()[1])
    slopes=vectors()
    vec={}
    for (H,C),count in slopes.items():
        for r in range(83):
            v=bytes(33+(h*r+c)%83 for h,c in zip(H,C))
            vec[v]=vec.get(v,0)+count
    header=(str(len(wire))+' '+' '.join(map(str,wire))+'\n').encode()
    records=subprocess.run([G/'affine'],input=header+b'\n'.join(vec)+b'\n',capture_output=True,check=True)
    lines=records.stdout.splitlines()
    assert len(lines)==len(vec)
    left={v:vec[v] for v,line in zip(vec,lines) if int(line.split()[0])==1}
    assert len(left)==820 and sum(left.values())==2100
    counts=Counter()
    residual=set()
    for v,m in left.items():
        d=bytes(x-33 for x in v)
        flags=classify(wire,d,False)
        assert flags==classify(wire,d,True)
        source=rng.sample(range(83),30)
        chart=rng.sample(range(83),83)
        plant=bytes(chart[(rng.choice(source)+x)%83] for x in d)
        assert not any(classify(plant,d,False)) and not any(classify(plant,d,True))
        counts[''.join(str(int(x)) for x in flags)]+=1
        if not any(flags):
            residual.add(v)
    bywidth=Counter()
    remain=Counter()
    # Recover only aggregate counts by width, independently of aliases.
    for w in range(1,136):
        for a,s in itertools.product((0,1),(1,-1,0)):
            h,c=([y for n in SIZE for _,y in path(n,(w,a,s,law))] for law in (0,1))
            for r in range(83):
                origin=h[0]*r+c[0]
                v=bytes(33+(p*r+q-origin)%83 for p,q in zip(h,c))
                if v in left:
                    bywidth[w]+=1
                if v in residual:
                    remain[w]+=1
        path.cache_clear()
    assert sum(bywidth.values())==2100 and sum(remain.values())==sum(vec[v] for v in residual)
    summary=dict(seconds=time.monotonic()-start,flags=counts,remain=len(residual),widths=bywidth,remaining=remain)
    print(summary)
    (OUT/'residual.json').write_text(json.dumps(summary,indent=2))
if __name__=='__main__':
    main()
