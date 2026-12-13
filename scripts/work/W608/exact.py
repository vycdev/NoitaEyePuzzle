"""Tail-only exact likelihood ratios in the source language."""
import time,math
from collections import Counter
from draws import *
import certificate

def maximum(plain,table):
    best=0,1
    winners=[]
    for h in range(29):
        n,d=certificate.likelihood([bytes([h])+b[1:4] for b in plain],table)
        test=n*best[1]-d*best[0]
        if test>0:
            winners=[]
            best=n,d
        if test>=0:winners.append(h)
    return winners

def verify(data):
    lang=data['lang']
    band=next(s for s in DEVELOPMENT if s.start==data['start'])
    starts=samples.Starts(books[lang],band)
    table=tables[lang]
    heads=Counter()
    hist=[Counter() for _ in arms]
    over=[]
    failures=[]
    for rep in range(2048):
        try:
            c=next(proposals(starts,['W608','risk',lang,band.start,rep]))
        except samples.Exhausted:
            failures.append(rep)
            continue
        plain=list(map(bytes,c['plain']))
        h=plain[0][0]
        winners=maximum(plain,table)
        heads['tie' if len(winners)>1 else 'right' if winners==[h] else 'wrong']+=1
        for arm,(w,d) in enumerate(arms):
            old=[]
            new=[]
            alt=[]
            errors=0
            for b in plain:
                cut=1+(len(b)-1)//w*w
                part=b[cut:]
                rotated=bytes(part[(i-d)%len(part)] for i in range(len(part)))
                errors+=sum(x!=y for x,y in zip(part,rotated))
                old.append(b[cut-3:])
                new.append(b[cut-3:cut]+rotated)
                alt.append([winners[0],*b[1:cut],*rotated])
            n1,d1=certificate.likelihood(old,table)
            n2,d2=certificate.likelihood(new,table)
            delta=n2*d1-n1*d2
            tie=len(winners)>1 or (errors>0 and delta==0)
            wrong=(errors if delta>0 else 0)+9*(winners!=[h])
            hh=hist[arm]
            hh['tail_wins']+=delta>0
            hh['aliases']+=errors==0
            hh['ties']+=tie
            hh['over20']+=not tie and wrong>20
            if not tie and wrong>20:
                k=[w,max(1,1-d),h]
                q=[w,k[1]+d,winners[0]]
                z=audit.forward(c['plain'],k)
                assert audit.forward(alt,q)==z==emit(alt,q)
                assert hamming(c['plain'],alt)==wrong
                over.append(dict(rep=rep,key=k,rival=q,errors=wrong,supported=samples.full(z),
                        numerator=str(n2*d1),denominator=str(n1*d2)))
    assert failures==data['failures'] and dict(heads)==data['heads']
    for old,new in zip(data['hist'],hist):
        assert all(old[k]==v for k,v in new.items())
    return dict(lang=lang,start=band.start,hist=hist,over=over,heads=heads)

if __name__=='__main__':
    start=time.process_time()
    books=samples.audit_books()
    tables={t[0]:t for t in certificate.arguments(books)}
    risk=read(OUT/'risk.json')
    arms=risk['arms']
    rows=[verify(b) for b in risk['records']]
    write(OUT/'exact.json',dict(records=rows,cpu=time.process_time()-start))
