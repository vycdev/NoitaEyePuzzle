"""Finite-difference and pair-correlation identity for W541 window votes."""
from screen import *
from itertools import product


def value(a,b,c):
    v=weights.get(int(a)+2*int(b)+4*int(c),0)
    assert v==a-2*b+c+a*b+b*c-2*a*c
    return v


def check():
    n=0
    for length in range(1,13):
        for s in product((0,1),repeat=length):
            u=(0,0,0)+s+(0,0,0)
            total=sum(value(u[t],u[t+1],u[t+3]) for t in range(length+3))
            assert total==sum(w*sum(a*b for a,b in zip(s,s[k:]))
                             for k,w in [(1,1),(2,1),(3,-2)])
            if all(s):
                assert total==[0,1,3][min(length-1,2)]
            n+=1
    return n


def analyze(row):
    cores=set()
    veto=set()
    actual={}
    for p,i,j,m in row['matrix']:
        actual[p,i,j]=m&7
        if m&8:
            veto.add((p,i,j))
        for bit,d in ((1,0),(2,1),(4,3)):
            if m&bit:
                cores.add((p,i+d,j+d))
    correlations=[sum((p,i+k,j+k) in cores for p,i,j in cores) for k in (1,2,3)]
    ideal=correlations[0]+correlations[1]-2*correlations[2]
    missing=0
    remote=0
    lost=0
    far_lost=0
    universe={(p,i-h,j-h) for p,i,j in cores for h in (0,1,3)}
    for p,i,j in universe:
        key=p,i,j
        a,b,c=((p,i+h,j+h) in cores for h in (0,1,3))
        v=value(a,b,c)
        if (i,j) not in G[p]:
            missing+=v
            continue
        assert actual[key]==a+2*b+4*c
        if G[p][i,j]>3:
            remote+=v
            far_lost+=v*(key in veto)
        elif key in veto:
            lost+=v
    n,f=ideal-missing-remote-lost,remote-far_lost
    assert row['score']==[n,f,n*far-f*near]
    return [*correlations,ideal,-missing,-remote,-lost,n,-far_lost,f]


if __name__=='__main__':
    start=time.monotonic()
    out={'checks':check()}
    print(out)
    for name in ('screen','placement','flanks'):
        data=json.loads((OUT/(name+'.json')).read_text())
        out[name]={}
        for arm in ('tail','center'):
            a=[analyze(r) for r in data[arm]]
            out[name][arm]=a
            print(name,arm,list(map(sum,zip(*a))))
            if name=='placement' and arm=='center':
                for i,r in enumerate(data[arm]):
                    if r['call']:
                        print(i,a[i])
    out['seconds']=time.monotonic()-start
    (OUT/'overlap.json').write_text(json.dumps(out,indent=2)+'\n')
