"""Anonymous necessary support tests. No candidate maps are built on E."""
import hashlib
import itertools
import json
import random
import time
from collections import Counter, defaultdict

from screen import LENGTHS, OUT, book, physical

CLOCKS=(3,20,-33,33)


def support(rows,c):
    groups=defaultdict(list)
    for w in rows:
        for t in range(1,len(w)):
            groups[(w[t]-c*t)%83].append(w[t-1])
    counts=sorted(map(len,groups.values()),reverse=True)
    total=sum(counts)
    result=[sum(counts[59:])]
    for width in (30,45):
        loss=0
        for group in groups.values():
            v=sorted(group)
            v+=[x+83 for x in v]
            j=best=0
            for i in range(len(group)):
                while j<len(v) and v[j]<v[i]+width:
                    j+=1
                best=max(best,j-i)
            loss+=len(group)-best
        result.append(loss)
    assert total==sum(len(w)-1 for w in rows)
    return result


def direct(rows,c):
    # Histograms of incoming edges per de-clocked rank.
    cells=[[0]*83 for _ in range(83)]
    for w in rows:
        for t,(left,right) in enumerate(zip(w,w[1:]),1):
            cells[(right+83-t*c)%83][left]+=1
    answer=[sum(sorted(map(sum,cells))[:24])]
    for width in (30,45):
        loss=0
        for cell in cells:
            if sum(cell)<2:
                continue
            prefix=list(itertools.accumulate(cell*2,initial=0))
            loss+=min(prefix[j+83]-prefix[j+width] for j in range(83))
        answer.append(loss)
    return answer


def controls():
    tested=0
    for lang in ['EN','FI']:
        sections=list(book(lang))
        for i in range(24):
            rng=random.Random(int(hashlib.sha256(f'W625|F|{i}'.encode()).hexdigest(),16))
            table=list(range(83))
            rng.shuffle(table)
            c=CLOCKS[i%4]
            for f in 'PC':
                clean=[]
                altered=[]
                for j,n in enumerate(LENGTHS):
                    p=rng.randrange(83)
                    row=[]
                    for t,x in enumerate(sections[(9*i+j)%50][:n-1]):
                        y=(table[(x-p)%83]+t*c)%83
                        p=x if f=='P' else y
                        row.append(y)
                    clean.append(row)
                    bad=row.copy()
                    index=rng.randrange(len(bad))
                    bad[index]=(bad[index]+rng.randrange(1,83))%83
                    altered.append(bad)
                for k,packet in enumerate([clean,altered]):
                    z=support(packet,c)
                    assert z==direct(packet,c)
                    assert (z[0]<=9*k if f=='P' else max(z[1:])<=18*k)
                    tested+=1
    return tested


def main():
    start=time.monotonic()
    report={'controls':controls()}
    eyes=physical()[0]
    triples=list(itertools.combinations(range(9),3))
    assert len(triples)==84
    for c in CLOCKS:
        values=[]
        for indices in triples+[range(9)]:
            packet=[eyes[i] for i in indices]
            counts=support(packet,c)
            assert counts==direct(packet,c)
            slack=sum(len(r)//10 for r in packet)
            values.append(counts+[slack])
        print(c,'all',values[-1])
        summary={}
        for name,col,penalty,other in [('P30',0,1,False),('C30',1,2,False),('C45',2,2,False),
                                       ('C30_90',1,2,True),('C45_90',2,2,True)]:
            def deficit(v):
                return max(0,v[col]-(v[-1] if other else 0))
            bounds=[(deficit(v)+penalty-1)//penalty for v in values]
            summary[name]=dict(all_min_required=bounds[-1],triple_min=min(bounds[:-1]),
                               triple_max=max(bounds[:-1]),survive=sum(b<=3 for b in bounds[:-1]))
            print(name,summary[name])
        report[c]=dict(counts=values,summary=summary)
    report['seconds']=time.monotonic()-start
    print(report['seconds'])
    (OUT/'bounds.json').write_text(json.dumps(report)+'\n')


if __name__=='__main__':
    main()
