"""Compare the word-end relaxations with direct exhaustive finite decisions."""
import itertools,time
from collections import Counter
import powers as p
from base import rng,Model,old,save

def test():
    tic=time.process_time()
    p.WORDS=True
    rand=rng('boundary control')
    stats=Counter()
    for z in range(1200):
        n=rand.randint(3,9)
        a=rand.randint(2,min(n,5))
        s=list(range(n))
        while s==list(range(n)):
            s=rand.sample(range(n),n)
        b,q=[bytes(rand.sample(range(n),n)) for _ in range(2)]
        m=Model('',b,bytes(s),q,())
        t=bytes(rand.choices(range(a),k=rand.randint(3,14)))
        w=bytes(rand.choices(range(n),k=len(t)))
        u,v=[p.local(r,m,a,t,[0],w,time.process_time()+10)[:2] for r in (0,1)]
        assert u==v
        stats['possible' if u[0][0] else 'impossible']+=1
    # A prime-length single cycle makes the relaxed equations exact for
    # used letters with shared readers allowed, through the final space.
    for n in (2,3,5):
        a=2
        t=bytes([0,1,0,0,1])
        for repeat in range(2):
            b,q=[bytes(rand.sample(range(n),n)) for _ in range(2)]
            s=bytes(list(range(1,n))+[0])
            m=Model('',b,s,q,())
            admitted=set()
            for rx,rs,d,h,k in itertools.product(range(n),repeat=5):
                deck=b[h:]+b[:h]
                y=[]
                for x in t:
                    if x==0:
                        y.append(deck[rx])
                        deck=deck[d:]+deck[:d]
                    else:
                        y.append(deck[rs])
                        deck=bytes(deck[j] for j in q)
                        deck=deck[k:]+deck[:k]
                admitted.add(bytes(y))
            for w in itertools.product(range(n),repeat=len(t)):
                for route in (0,1):
                    r=p.local(route,m,a,t,[0],bytes(w),time.process_time()+2)[0]
                    assert bool(r[0])==(bytes(w) in admitted)
                stats['exact']+=1
                stats['pass']+=bytes(w) in admitted
    data=dict(tests=stats,cpu=time.process_time()-tic)
    print(data)
    save('wordcheck',data)

if __name__=='__main__':
    test()
