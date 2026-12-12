"""Fresh unselected W534 panels vs two controls. Invoke with EN or FI."""
import sys
import hashlib
from statistics import mean, stdev
from main import (Panel, FREE, Counter, replay, rng, parameters, design, emit,
                  save, time, legal)

def generate(lang,i,block,par):
    r=rng('natural-'+lang+'-source',i)
    for k in range(10000):
        state=r.getstate()
        chapter=r.randrange(len(block))+31
        r.setstate(state)
        words,banks=design(r,block,'scaled',par)
        wires=[emit(r,w,b) for w,b in zip(words,banks)]
        if len(set(b''.join(wires)))==83:
            assert all(map(legal,wires))
            return wires,chapter,k+1
    raise RuntimeError('source cap')

def measure(wires,lang,i):
    pr,ra,rb=[rng('natural-'+lang+'-'+arm,i) for arm in ['plant','N','low']]
    marks=0
    data=[[],[],[]]
    refs=[[0]*199,[0]*199]
    sums=[]
    proposals=[0,0]
    for j,(w,f) in enumerate(zip(wires,FREE)):
        a,b=Panel(w,f,False),Panel(w,f,True)
        marks+=sum(a.mark[w[t]] for t in f)
        pos=max((b.draw(pr) for _ in range(64)),key=b.score)
        neg=b.draw(pr)
        for group,v in zip(data,(w,pos,neg)):
            s=b.check(v)
            assert replay(v,j)==s
            group.append(s)
            # Same inventory and fixed labels, so the two conditional laws are unchanged.
            assert all(v[t]==w[t] for t in range(len(v)) if t not in f or w.count(w[t])>=4)
        for ix,(p,r) in enumerate(((a,ra),(b,rb))):
            before=p.tries
            ss=0
            pooled=refs[ix]
            for k in range(199):
                shuffled=p.draw(r)
                y=p.score(shuffled)
                if k==0 or k==198: assert replay(shuffled,j)==y
                pooled[k]+=y
                ss+=y
            proposals[ix]+=p.tries-before
            if ix==0: sums.append(ss)
    rows=[]
    for scores in data:
        total=sum(scores)
        breadth=sum(s*199>m for s,m in zip(scores,sums))
        u,v=[1+sum(y>=total for y in dist) for dist in refs]
        call=breadth>=5 and min(u,v)<=5 and max(u,v)<=10
        rows.append([total,breadth,u,v,int(call)])
    return [marks,*rows,sum(refs[0]),sum(refs[1]),*proposals]

def run(lang):
    t=time.perf_counter()
    texts,par=parameters(lang)
    rows=[]
    digest=hashlib.sha256()
    for i in range(1024):
        wires,chapter,attempts=generate(lang,i,texts[14:],par)
        digest.update(b''.join(wires))
        rows.append([chapter,attempts,*measure(wires,lang,i)])
        if (i+1)%64==0: print(lang,i+1,time.perf_counter()-t,flush=True)
    paired=[r[3][0]-r[5][0] for r in rows]
    summary=dict(chapters=dict(sorted(Counter(r[0] for r in rows).items())),
                 attempts=sum(r[1] for r in rows),marks=mean(r[2] for r in rows),
                 edges=[mean(r[j][0] for r in rows) for j in (3,4,5)],
                 refs=[mean(r[j]/199 for r in rows) for j in (6,7)],
                 proposals=[sum(r[j] for r in rows) for j in (8,9)],
                 first24=[sum(r[j][4] for r in rows[:24]) for j in (3,4,5)],
                 calls=[sum(r[j][4] for r in rows) for j in (3,4,5)],
                 difference=mean(paired),se=stdev(paired)/len(rows)**.5,
                 digest=digest.hexdigest(),seconds=time.perf_counter()-t)
    print(lang,summary,flush=True)
    save('natural_'+lang,dict(summary=summary,rows=rows,
                              fields='runo attempts marks original positive negative Nsum lowsum Ntries lowtries',
                              triple='edges breadth Nnumerator lowNumerator call'))
if __name__=='__main__': run(sys.argv[1])
