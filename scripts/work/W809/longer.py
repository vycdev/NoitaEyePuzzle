"""Variable letter values across a keyword and every longer period through 13."""
from decide import Pair, normalized,valid
from domain import C,W,L,rng,old,prior,packets,tape,trace,save
from practice809 import cases
from collections import Counter
import itertools
import time

def strongest(ev,word,n=82):
    classes={c:[] for c in word}
    for x,y,t in ev:classes[word[x%len(word)]].append((x,y,t))
    codes=sorted(classes,key=lambda k:-len(classes[k]))
    index=[codes.index(word[x%len(word)]) for x in range(n+1)]
    assert [codes[i] for i in index]==list(itertools.islice(itertools.cycle(word),n+1))
    return codes,index

def checks(p):
    r=rng('extension')
    stats=Counter()
    for j in range(72):
        n=4+j%3
        dr=tape(j%3);s='RF'[j%2]
        ev=[(r.randrange(n+1),r.randrange(n),r.randrange(7)) for _ in range(r.randint(2,20))]
        word=[r.randrange(3) for _ in range(5)]
        codes,index=strongest(ev,word,n)
        books=list(old.partitions(n))
        A=r.randint(1,n)
        truth=False
        for perm in itertools.product(range(n),repeat=len(codes)):
            w=[perm[codes.index(c)] for c in word]
            for b in books:
                if len(set(b))==A:
                    truth |= valid(ev,dr,s,w,b)
                    stats['products']+=1
        z=p.trial(ev,dr,s,len(codes),A,n=n,index=index)
        assert z['status']==('YES' if truth else 'NO')
        stats[z['status']]+=1
    for arm,lang in itertools.product(('literal','free'),range(2)):
        for ev,i,f,s,w,book in cases(arm,lang):
            codes,index=strongest(ev,w)
            a,b=normalized(codes,book)
            assert p.trial(ev,tape(i),s,len(a),len(set(book)),index=index,given=(a,b))['status']=='YES'
            stats['supplied']+=1
    return stats

def main():
    p=Pair()
    start=time.monotonic()
    stats=checks(p)
    print(stats,p.totals(),flush=True)
    for name,ws,D in packets():
        tag='eye' if name=='eye' else 'control'
        rows=[];hist=Counter()
        for i,f,s in C.SETTINGS:
            ev=trace(ws,D[L.NAMED[i][0]],f)
            if ev is None:
                rows.append([i,f,s,'deleted'])
                continue
            for j,w in enumerate(W.KEYWORDS+tuple(tuple(range(l)) for l in range(9,14))):
                codes,index=strongest(ev,w)
                cap=5 if tag=='eye' else 0.30
                z=p.trial(ev,tape(i),s,len(codes),(27,37),index=index,group=tag,limit=cap)
                hist[z['status']]+=1
                rows.append([i,f,s,j,z])
        print(name,hist,p.totals(),flush=True)
        save('longer_'+name,dict(packet=name,rows=rows,practice=stats,elapsed=time.monotonic()-start,cumulative=p.totals()))
    p.close()

if __name__=='__main__':main()
