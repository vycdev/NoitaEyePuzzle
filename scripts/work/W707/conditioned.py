"""Opening constraints if unrelated starts allow the c38 merger."""
import json
from random import Random
from math import prod
from common import P,G,DM,FB,OUT,decks,wires,zpair,run,save
from openings import relation
from masks import bands


def chunk(v):
    assert len(v)==192
    keys=('long_c1','long_c3','short_c1','short_c3')
    out={}
    for d,dm in enumerate(DM):
        row=v[d*96:(d+1)*96]
        out[dm]={k:row[i*24:(i+1)*24] for i,k in enumerate(keys)}
    return out


def literal(p,g,a,b):
    # Index literal paths from c2 by common final draw.
    def history(z):
        d={}
        for u in range(1,p):
            seq=[]
            for x in z:
                seq.append(u)
                u=(u*g*x)%p
            assert u not in d
            d[u]=seq
        return d
    left,right=history(a),history(b)
    result=chunk([0]*192)
    for x,u in left.items():
        v=right[x]
        for dm in DM:
            q=lambda y:round(81*y/p) if dm=='R' else y%82
            eq=''.join('1' if q(i)==q(j) else '0' for i,j in zip(u,v))
            for fs,j in [('c1',0),('c3',1)]:
                opening=eq[j:23]
                best=max(map(len,opening.split('0')))
                if best>=4: result[dm]['long_'+fs][best]+=1
                if eq[28:31]=='111': result[dm]['short_'+fs][opening.count('1')]+=1
    return result


def tiny():
    rng=Random(707)
    jobs=[]
    ref=[]
    for p in (89,167,251,409,1009,2039):
        for j in range(12):
            while True:
                g=rng.randint(1,p-1)
                a=[rng.randint(1,83) for _ in range(36)]
                b=a[:]
                b[23:27]=[rng.randint(1,83) for _ in range(4)]
                b[31:35]=[rng.randint(1,83) for _ in range(4)]
                if j%3==0:
                    g=1
                    a[:23]=b[:23]=[1]*23
                    a[28:31]=b[28:31]=[1]*3
                if all((prod(a[t:])-prod(b[t:]))%p for t in (0,28)):
                    break
            jobs.append([p,g]+a+b)
            ref.append(literal(p,g,a,b))
    got,_=run('conditioned',jobs)
    assert list(map(chunk,got))==ref
    assert sum(sum(x['R']['long_c1']) for x in ref)>0
    return len(ref)


def additive(e,w,fb):
    f=FB.index(fb)
    # From c2. Fixed difference conditional on the c38 merger.
    delta=sum((x-y)*pow(G,f-j,P) for j,(x,y) in enumerate(zip(e,w)))%P
    path=[delta]
    for x,y in zip(e,w):
        path.append(G*(path[-1]+G**f*(y-x))%P)
    assert not path[-1] and delta
    back=[0]
    for x,y in reversed(list(zip(e,w))):
        back.append((back[-1]*pow(G,-1,P)+(x-y)*G**f)%P)
    assert path==back[::-1]
    result={}
    for k,d in enumerate(DM):
        possible=[j+2 for j,u in enumerate(path[:23]) if list(bands(P,u,k))]
        result[d]=possible
    return result


def main():
    ctrl=tiny()
    bank=decks()
    data,_=wires()
    short=json.loads((OUT/'openings.json').read_text())['short']
    jobs={}
    added={}
    for code in ('label','D9','D'):
        B=None if code=='label' else bank[code][0]
        a,b=zpair(data,B,code,2,38)
        jobs[code]=[P,G]+a+b
        for fb in FB[:2]:
            added[code+'/'+fb]=additive(a,b,fb)
    results,dt=run('conditioned',jobs.values())
    table={}
    for code,row in zip(jobs,results):
        table[code]=chunk(row)
        for dm,v in table[code].items():
            for fs in ('c1','c3'):
                assert sum(v['short_'+fs])==short[code+'/mul'][dm]
            print(code,dm,{k:{i:u for i,u in enumerate(val) if u} for k,val in v.items()})
    print(ctrl,dt,added)
    save('conditioned',dict(tiny=ctrl,seconds=dt,additive_possible=added,mul=table))


if __name__=='__main__': main()
