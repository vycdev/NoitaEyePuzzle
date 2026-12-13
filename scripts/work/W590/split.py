"""Score same axes separately on the eight full squares and seven remainders."""
from sequence import lexicons,vector
from trial import *


def blocks(w):
    return [w[i][:100] for i in range(1,9)], [v[100:] for v in w if len(v)>100]


def main():
    start=time.perf_counter()
    books=audit_books()
    d=lexicons(books)
    e=load()[2]
    cases=[('E',0,e,'axes')]
    for i in range(24):
        p=plant(i,books)
        cases.append(('plant',i,p,f'seq-plant-{i}-axes'))
        cases.append(('negative',i,shuffle(p,'negative',i),f'seq-negative-{i}-axes'))
    result={}
    for tag,i,w,label in cases:
        for name,part in zip(('full','tail'),blocks(w)):
            v=vector(part,PAIR,d)
            m=max(v)
            assert all(inverse(x,PAIR,a)==inverse(y,PAIR,a)[100:] for a in ARMS
                       for x,y in zip(blocks(w)[1],(x for x in w if len(x)>100)))
            numerator=1+sum(max(vector(part,axes(label,j),d))>=m for j in range(199))
            record=dict(scores=v,numerator=numerator,tie=v.count(m)>1,
                        correct=v.index(m)==2*(i%4)+(i//4%2) if tag!='E' else None)
            result.setdefault(name+'_'+tag,[]).append(record)
    for k,rows in result.items():
        print(k,rows if len(rows)==1 else [sum(x['numerator']<=10 for x in rows),
               sum(x['tie'] for x in rows),sum(x['correct'] for x in rows),
               min(max(x['scores']) for x in rows),max(max(x['scores']) for x in rows)])
    result['seconds']=time.perf_counter()-start
    print(result['seconds'])
    (OUT/'split.json').write_text(json.dumps(result,indent=1)+'\n')


if __name__=='__main__':
    main()
