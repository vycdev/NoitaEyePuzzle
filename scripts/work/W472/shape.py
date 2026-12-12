"""Mechanism specificity, training and evaluation separated by runo."""
from challenge import m,seed,packet,table,calc,ARMS
from collections import Counter
import math
import time

VAR=['V','DV']
ALL=[a for a in ARMS if a not in VAR]


def rates(records):
    res={}
    for a in ARMS:
        counts=[t[a] for t in records]
        res[a]=[(1+sum(x[j] for x in counts))/(1+sum(x[j+5] for x in counts)/99)
                for j in range(5)]
    return res


def scores(x,model):
    obs=x[:5]
    expected=[k/99 for k in x[5:]]
    table1={}
    table2={}
    for a,v in model.items():
        table1[a]=sum(y*math.log(r)-mu*r for y,r,mu in zip(obs,v,expected))
        table2[a]=sum((y*math.log(y/(r*mu)) if y else 0)+r*mu-y
                      for y,r,mu in zip(obs,v,expected))
    S=sum(w*(n-99*k) for w,k,n in zip(m.W,obs,x[5:]))
    assert S==sum((7-j)*x[j+3] for j in range(2,7))-99*sum((7-j)*obs[j-2] for j in range(2,7))
    out=[S,S]
    for rivals in ['AD',ALL]:
        val=max(table1[a] for a in VAR)-max(table1[a] for a in rivals)
        other=min(table2[a] for a in rivals)-min(table2[a] for a in VAR)
        assert abs(val-other)<1e-8
        out.append(val)
    return out


def evaluate(cal,validation,model):
    bars=[]
    measures=['S2','S7','shape2','shape7']
    calibration={a:[scores(t[a],model) for t in cal] for a in ARMS}
    for j,key in enumerate(measures):
        rivals='AD' if key.endswith('2') else ALL
        bars.append(max(sorted(t[j] for t in calibration[a])[121] for a in rivals))
    hits={}
    for a in ARMS:
        fresh=[scores(t[a],model) for t in validation]
        hits[a]=[]
        for j,key in enumerate(measures):
            rivals='AD' if key.endswith('2') else ALL
            cutoff=max(sorted([t[j] for t in calibration[b]],reverse=True)[6] for b in rivals)
            assert cutoff==bars[j]
            n=sum(t[j]>cutoff for t in fresh)
            assert n==sum(all(sum(x[j]<t[j] for x in calibration[b])>=122 for b in rivals) for t in fresh)
            hits[a].append(n)
    return dict(order=measures,bars=bars,hits=hits)


def run():
    start=time.perf_counter()
    for lang in ['EN','FI']:
        meta,src=m.plants.source(lang)
        bounds=[0]+[len(src)-len(m.plants.words(lang,split)[1]) for split in [24,33]]+[len(src)]
        groups=[]
        for j,n in enumerate([256,128,256]):
            phase='shape'+lang+str(j)
            words=src[bounds[j]:bounds[j+1]]
            reject=Counter()
            peak=0
            data=[]
            for i in range(n):
                arms=packet(words,meta['top'],phase,i,reject)
                rec={}
                for a,(raw,parent,base) in arms.items():
                    buf,tries=table(raw,seed(phase+'N'+a,i),0)
                    peak=max(peak,tries)
                    _,_,delta,obs=calc(buf)
                    rec[a]=obs+[x+99*y for x,y in zip(delta,obs)]
                data.append(rec)
            m.save(phase,dict(wordRange=bounds[j:j+2],rejections=reject,peak=peak,counts=data))
            groups.append(data)
            print(phase,n,reject,peak,time.perf_counter()-start,flush=True)
        model=rates(groups[0])
        res=evaluate(groups[1],groups[2],model)
        print(lang,res,time.perf_counter()-start,flush=True)
        m.save('shape'+lang,dict(model=model,**res))


if __name__=='__main__':
    run()
