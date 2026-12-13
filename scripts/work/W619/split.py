"""Symmetric within-packet transfer with re-selection on each M sample."""
import json,sys,time,heapq
from transfer import K,D,PAIRS,L,SPANS,F,OUT,rng,verse,draw,packets,table,direct,aliases,select

def test(y,tag,i,keys):
    samples=[]
    baselines=[]
    for h in range(2):
        data=y[h::2]
        f=F[h::2]
        arm=tag+'-'+str(h)
        t=table(data,arm+'-base',i,f=f)
        v=table(data,arm+'-test',i,f=f)
        assert direct(data,SPANS[h::2])==t[0]==v[0]
        samples.append(v)
        baselines.append(list(map(sum,zip(*t[1:]))))
    totals=[]
    for j in range(200):
        r=[[199*x-b for x,b in zip(s[j],mu)] for s,mu in zip(samples,baselines)]
        top=[select(x) for x in r]
        score=sum(r[1-h][q] for h in range(2) for q in top[h])
        if j==0:
            joint=set(top[0])&set(top[1])
            hit=[sum(aliases0[q] for q in idx) for aliases0,idx in zip(map(aliases,keys),top)]
            true=sum(all(key[PAIRS[q][0]]==key[PAIRS[q][1]] for key in keys) for q in joint)
            assert all(top[h]==heapq.nsmallest(34,range(D),key=lambda q:(-r[h][q],PAIRS[q]))
                       for h in range(2))
            assert score==sum(199*sum(samples[1-h][0][q] for q in top[h])-
                              sum(baselines[1-h][q] for q in top[h]) for h in range(2))
        totals.append(score)
    return [sum(x>=totals[0] for x in totals[1:]),totals[0],*hit,len(joint),true]

def run(lang):
    start=time.monotonic()
    book=verse.book(lang)
    rows=[]
    for i in range(64):
        for tag,key,other,_,b,c in packets(lang,book,i,'split'):
            v=draw(b,F,rng(tag+'-twin',i))
            mixed=[x if j%2==0 else c[j] for j,x in enumerate(b)]
            row=dict(i=i,mode=tag.split('-')[-1])
            for name,y,k in [('shared',b,key),('changed',mixed,other),('twin',v,key)]:
                row[name]=test(y,tag+'-'+name,i,(key,k))
            rows.append(row)
        if (i+1)%8==0: print(lang,i+1,time.monotonic()-start,flush=True)
    (OUT/('split_'+lang+'.json')).write_text(json.dumps(dict(seconds=time.monotonic()-start,rows=rows))+'\n')

if __name__=='__main__':
    for lang in sys.argv[1:]:run(lang)
