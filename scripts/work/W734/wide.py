"""Supplied groups of every size with variable ends, no target calls."""
from common import core,build,line,pack,run,Random,perf_counter,save,Counter,corpus,encode,LENS
from itertools import product


def cases():
    rng=Random(734)
    decks=core.decks()
    for lang in (0,1):
        alpha,text=corpus(lang)
        for k,off,scatter in product(range(1,84),(0,1),(0,1)):
            b,seed=decks[core.STOPS[(k+lang+off+scatter)%3]]
            c=3 if (k+lang+off)%2 else 1
            prev=b.index(5) if c==3 else None
            if scatter:
                first=sorted(rng.sample(range(83),k))
            else:
                j=rng.randrange(84-k)
                first=list(range(j,j+k))
            groups=[first]
            if k<83:
                groups.append([x for x in range(83) if x not in first])
            source=[]
            for n in LENS:
                start=rng.randrange(len(text)-n)
                src=[]
                for x in text[start:start+n-c]:
                    assert x in alpha
                    a=int(k<83 and x not in 'AEIOUYÄÖÅ')
                    if len(groups[a])==1 and (src[-1]==a if src else prev==groups[a][0]):
                        a=1-a
                    src.append(a)
                source.append(src)
            stats=Counter()
            rows=encode(groups,seed,off,source,prev,stats)
            assert rows is not None
            truncated=[r[:rng.randrange(len(r)+1)] for r in rows]
            yield lang,groups,rows,truncated,prev,seed,off,stats


def main():
    start=perf_counter()
    d=Counter()
    tasks=[]
    truth=[]
    for lang,groups,rows,short,p,s,off,stats in cases():
        a=groups[0]
        d['packets']+=1
        d['FI' if lang else 'EN']+=1
        d['characters']+=sum(map(len,rows))
        d['unseen']+=83-len({x for r in rows for x in r})
        d['retry_total']+=stats['rejected']
        d['groups']+=len(groups)
        for r in (rows,short):
            front,wire=pack(r,p)
            tasks.append(line(front+[s,off,len(a)]+a+wire))
            truth.append((stats['rejected'],stats['max_draws']) if r is rows else None)
    raw=run(''.join(tasks),'wide')
    assert len(raw)==len(truth)
    for check,want in zip(raw,truth):
        visits,retries,draws=map(int,check.split())
        assert visits in (83,84)
        if want is not None:
            assert want==(retries,draws)
        d['prefixes']+=visits
        d['max_draws']=max(d['max_draws'],draws)
    d['seconds']=round(perf_counter()-start,6)
    print(d)
    save('wide',d)


if __name__=='__main__':
    build('wide')
    main()
