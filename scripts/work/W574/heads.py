"""Development head ambiguity with the certified generating coefficients."""
from collections import Counter
import math,time
from draws import *


def status(head,winners):
    return 'tie' if len(winners)>1 else 'exact' if head in winners else 'other'


def trial(language,band):
    starts=samples.Starts(books[language],band)
    size=running.PALETTES[language]
    memo={}
    def one(row):
        q=tuple(row[1:4])
        if q not in memo:
            v=[running.term((h,*q),size,tables[language]) for h in range(29)]
            memo[q]=[h for h,z in enumerate(v) if z==max(v)]
        return status(row[0],memo[q])
    exact=Counter()
    for head in range(29):
        for k,pos in starts.eligible(head,136):
            exact[one(books[language][k][pos:pos+4])]+=1
    outcomes,repeat,proposals_used=Counter(),Counter(),Counter()
    checks=[]
    examples=set()
    failures=[]
    for i in range(4096):
        seed=['W574','heads',language,band.start,i]
        rng=rng_for(*seed,'seeds')
        a,b=rng.randint(1,8),rng.randint(1,8)
        try:
            for c in proposals(starts,seed):
                plain=c['plain']
                head=plain[0][0]
                key=[a,b,head]
                wire=emit(plain,key)
                if samples.full(wire):
                    break
            else:
                raise samples.Exhausted('support')
        except samples.Exhausted as e:
            failures.append([i,str(e)])
            continue
        proposals_used[c['proposal']]+=1
        packet_shape(wire)
        assert audit.invert(wire,key)==plain
        repeat[one(plain[0])]+=1
        scores={}
        for l,n in running.PALETTES.items():
            table=tables[l]
            fixed=[running.term(q,n,table) for r in plain for q in zip(r[1:],r[2:],r[3:],r[4:])]
            for h in range(29):
                scores[h,l]=math.fsum(fixed+[running.term((h,*r[1:4]),n,table)
                                               for r in plain])/1000
        high=max(scores.values())
        winners=sorted({h for (h,l),v in scores.items() if v==high})
        which=status(head,winners)
        model='EN' if scores[winners[0],'EN']==high else 'FI'
        outcomes[which]+=1
        if model!=language:
            outcomes['language_miss']+=1
        tag={which}
        if model!=language:
            tag.add('language_miss')
        if i<2 or tag-examples:
            out=running.solve(wire,tables)
            audit.verify(wire,out,replay)
            assert out['winners']==[[a,b,h] for h in winners] and out['best']==high
            checks.append(dict(index=i,key=key,winners=winners,model=model))
            examples.update(tag)
    return dict(language=language,band=band.start,outcomes=outcomes,repeat=repeat,
                eligible136=exact,proposals=proposals_used,checks=checks,failures=failures)


if __name__=='__main__':
    start=time.process_time()
    books,counts,replay=sources()
    tables=running.tables_for(counts)
    results=[]
    for l in ['EN','FI']:
        for band in DEVELOPMENT:
            result=trial(l,band)
            print(l,band,result['outcomes'],result['repeat'],len(result['failures']),flush=True)
            results.append(result)
    write(OUT/'heads.json',dict(rows=results,cpu=time.process_time()-start))
