"""Cross conditional inventory and frequency-based allocation."""
from challenge import m,seed,c,lib,I,U,A,V,encode,split,table,calc,BARS
from collections import Counter
import itertools
import time

panel=c.CDLL('generated/work_W472/inventory.dylib').paneldeal
panel.argtypes=lib.deal.argtypes
LABELS=['original','proportional']
SCOPES=['global','panel']


def allocate(key,base,rng):
    letter={x:k for k,row in key.items() for x in row}
    lines=[''.join(letter[x] for x in r) for r in base]
    counts=Counter(''.join(lines))
    size={x:1+int(any(x+x in row for row in lines)) for x in counts}
    assert all(size[x]==1 for x in size if x.isupper())
    while sum(size.values())<83:
        x=min((x for x in size if x.islower()),key=lambda x:(-counts[x]/(size[x]+1),x))
        size[x]+=1
    for _ in range(256):
        ranks=rng.sample(range(83),83)
        pools={x:[ranks.pop() for _ in range(n)] for x,n in size.items()}
        sources={x:itertools.cycle(p) for x,p in pools.items()}
        rows=[[next(sources[x]) for x in line] for line in lines]
        if all(m.legal([66]+r) for r in rows):
            return pools,rows
    raise RuntimeError('rank seam cap')


def generate(phase,i,src,top,log,parents=None):
    rng=m.stream(phase+'source',i)
    labels=m.stream(phase+'pools',i)
    for trial in range(4096):
        result=m.plants.draw(rng,src,top)
        if isinstance(result,str):
            log[result]+=1
            continue
        meta,cyclic=result
        data={}
        for law in LABELS:
            for k,arms in [(2,'AV'),(0,'D')]:
                key,rows=meta['keys'][k],cyclic[k]
                if law=='proportional':
                    key,rows=allocate(key,rows,labels)
                parent=encode(key)
                base=bytes(sum(rows,[]))
                assert len(set(base))==83
                for scope in SCOPES:
                    for a in arms:
                        name=law+scope+a
                        buf=c.create_string_buffer(1027)
                        f=(I*5)(*(V if a=='V' else A))
                        s=seed(phase+name+'draw'+str(trial),i)
                        retries=(lib.deal(s,parent,base,f,buf)-1 if scope=='global'
                                 else panel(s,parent,base,f,buf))
                        if retries<0:
                            log[name+'replace']+=1
                            continue
                        log[name+'restart']+=retries
                        raw=buf.raw
                        assert Counter(raw)==Counter(base)
                        assert all(parent[x]==parent[y] for x,y in zip(raw,base))
                        assert all(m.legal([66]+r) for r in split(raw))
                        if scope=='panel':
                            assert list(map(Counter,rows))==list(map(Counter,split(raw)))
                        data[name]=raw
                        if parents is not None:
                            parents[name]=parent
        if len(data)==12:
            return data
    raise RuntimeError('cap')


def collision(raw):
    return sum(n*(n-1) for n in Counter(raw).values())/(len(raw)*(len(raw)-1))


def run():
    start=time.perf_counter()
    report={}
    for lang in BARS:
        meta,src=m.plants.source(lang)
        report[lang]={}
        for stage,n in [('train',128),('fresh',256)]:
            phase='inv'+lang+stage
            log=Counter()
            data=[]
            peak=0
            for i in range(n):
                packet=generate(phase,i,src,meta['top'],log)
                case={}
                for name,raw in packet.items():
                    buf,tries=table(raw,seed(phase+'N'+name,i),0)
                    peak=max(tries,peak)
                    halves,rank,dif,obs=calc(buf)
                    case[name]=[sum(halves),sum(halves)-5*dif[0],rank,min(halves),
                                round(collision(raw)*1e7)]
                data.append(case)
                if (i+1)%64==0:
                    print(phase,i+1,time.perf_counter()-start,flush=True)
            m.save(phase,dict(rows=data,reject=log,maxTries=peak))
            for law in LABELS:
                for scope in SCOPES:
                    name=law+scope
                    if stage=='train':
                        report[lang][name]=dict(bars=[
                            max(sorted(t[name+a][z] for t in data)[121] for a in 'AD') for z in [0,1]])
                    else:
                        rec=report[lang][name]
                        for a in 'ADV':
                            v=[t[name+a] for t in data]
                            rec[a]=dict(primary=sum(x[0]>BARS[lang]['full'] for x in v),
                                joint=sum(x[0]>max(b['full'] for b in BARS.values()) and x[2]<=5 and
                                          x[3]>0 for x in v),
                                calibrated=[sum(x[z]>rec['bars'][z] for x in v) for z in [0,1]],
                                collision=sum(x[4] for x in v)/n/1e7)
                        print(lang,name,rec,flush=True)
    report['eyeCollision']=collision([x for row in m.eye() for x in row[1:]])
    m.save('inventory',report)
    print(time.perf_counter()-start)


if __name__=='__main__':
    run()
