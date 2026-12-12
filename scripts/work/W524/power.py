"""Near-threshold swap controls."""
from screen import *
from fractions import Fraction
import replay
def change(p,g,v,t,rng):
    def hits(): return sum(p[i][:H[i]].count(v) for i in g)
    path=[]
    while hits()!=t:
        up=hits()<t
        choices=[]
        for i in g:
            x=p[i]
            for j in range(H[i]):
                for k in range(H[i],len(x)):
                    a,b=(j,k) if up else (k,j)
                    if x[b]!=v or x[a] in (60,66): continue
                    x[j],x[k]=x[k],x[j]
                    if legal(i,x): choices.append((i,j,k))
                    x[j],x[k]=x[k],x[j]
        if not choices: break
        i,j,k=rng.choice(choices)
        p[i][j],p[i][k]=p[i][k],p[i][j]
        path.append((i,j,k))
    return hits()==t,path

def trial(arm,case):
    r=seed('edge',case)
    p=draw(r)
    if arm=='weak': r=seed(arm,case)
    ok=True; path=[]
    for g,t,z in zip(groups,[1,2],[0,int(arm=='weak')]):
        for v,n in [(66,t),(60,z)]:
            done,moves=change(p,g,v,n,r)
            ok &= done
            path+=moves
    full=[b.copy() for b in B]
    for i,x in enumerate(p):
        for j,y in zip(F[i],x): full[i][j]=y
        assert sorted(full[i])==sorted(B[i]) and all(a!=b for a,b in zip(full[i],full[i][1:]))
    s,u,w,y,z,m=score(p)
    a,rs,q=replay.score(full)
    assert a==s and list(map(float,rs))==[u,w,y,z] and math.isclose(m,float(q))
    tail=sum(score(draw(r))[-1]>=m for _ in range(1999))
    return dict(case=case,ok=ok,path=path,s=s,ratios=[u,w,y,z],tail=tail,
                detect=ok and u>1>w and y>=3 and z<1 and tail<=99)
def table():
    ref=json.load(open(out/'replay.json'))['law']
    table={}
    for t in sorted(set(T[1][v] for v in menu)):
        for a in range(t+1):
            z=Fraction((2*a+1)*179,(2*(t-a)+1)*47)
            if z>=1: continue
            row=[]
            for h in range(2,5):
                m=min(1/z,replay.rate(1,66,h))
                row.append(1+sum(n for v,n in ref.items() if Fraction(v)>=m))
            table[f'{a}/{t}']=row
    print(table,flush=True)
    return table
if __name__=='__main__':
    data={'p_numerator':table()}
    t=time.monotonic()
    for arm in ['edge','weak']:
        cases=[trial(arm,i) for i in range(24)]
        print(arm,sum(c['detect'] for c in cases),sum(c['ok'] for c in cases),time.monotonic()-t,flush=True)
        data[arm]=cases
    (out/'power.json').write_text(json.dumps(data))
