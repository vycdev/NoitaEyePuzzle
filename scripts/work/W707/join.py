"""Second trigger count. Preserve both runs on every control relabelling."""
import json
from itertools import product
from random import Random
from common import P,G,run,save,wires,decks,FB,OUT


def literal(p,g,s,fs,f,z,a,b):
    keys=sorted(set(a[:-1]+b[:-1]))
    result=[0]*(9+len(keys))
    for bits in product((0,1),repeat=len(keys)):
        skip={k for k,v in zip(keys,bits) if v}
        path=[]
        for w in (a,b):
            x=s
            seq=[None]*fs
            for c in w:
                u=x*g%p
                seq.append(u)
                x=(u+z[c]*g**f)%p
                if not x: break
                if c in skip: x=x*g%p
            else: path.append(seq)
        if len(path)!=2: continue
        x,y=path
        if x[38:]!=y[38:]: continue
        result[8+sum(bits)]+=1
        for i in (0,4):
            q=lambda v:round(81*v/p) if not i else v%82
            result[i]+=1
            for j in range(3):
                if q(x[30+j])!=q(y[30+j]): break
                result[i+j+1]+=1
    return result


def control():
    rng=Random(707)
    jobs=[]
    truth=[]
    for p,fs,f,j in product((89,167,251),(1,3),(0,1),range(6)):
        z=rng.sample(range(1,84),83)
        a=[rng.randrange(8) for _ in range(50)]
        b=a[:]
        if j: b[25:29]=[rng.randrange(8) for _ in range(4)]
        if j>1: b[33:37]=[rng.randrange(8) for _ in range(4)]
        arg=[p,rng.randrange(1,p),rng.randrange(1,p),fs,f]
        jobs.append(arg+z+a[fs:]+b[fs:])
        truth.append(literal(*arg,z,a[fs:],b[fs:]))
    got,_=run('join',jobs)
    assert got==truth
    return dict(cases=len(jobs),tables=sum(2**(len(v)-9) for v in truth))


def main():
    ctrl=control()
    print(ctrl,flush=True)
    data,_=wires()
    bank=decks()
    rng=Random(707)
    samples=[data]
    while len(samples)<3:
        key=rng.sample(range(83),83)
        if any(key[v[1]]==v[0] for v in data): continue
        samples.append([[v[0]]+[key[c] for c in v[1:]] for v in data])
    old=json.loads((OUT/'triggers.json').read_text())['settings']
    out={'controls':ctrl}
    for kind,sample in zip(('E1_W1','shuffle1','shuffle2'),samples):
        jobs={}
        for (name,(B,s)),fs,code,f in product(bank.items(),(1,3),('label','slot'),(0,1)):
            table=[1+(v if code=='label' else B.index(v)) for v in range(83)]
            a,b=sample[:2]
            jobs[f'{name}/c{fs}/{code}/{FB[f]}']=[P,G,s,fs,f]+table+a[fs:50]+b[fs:50]
        raw,t=run('join',jobs.values())
        if kind=='E1_W1':
            for key,vals in zip(jobs,raw):
                assert old[key]['by_weight']==vals[8:]
        for v in raw: assert v[0]==v[4]==sum(v[8:])
        counts={k:dict(R=v[:4],mod=v[4:8],weight=v[8:]) for k,v in zip(jobs,raw)}
        out[kind]=dict(counts=counts,seconds=t)
        print(kind,t,[sum(row[i] for row in raw) for i in range(8)],
              sum(bool(row[0]) for row in raw),min(row[0] for row in raw),max(row[0] for row in raw),flush=True)
    save('join',out)


if __name__=='__main__': main()
