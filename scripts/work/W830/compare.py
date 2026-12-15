"""Check reductions, positives with an altered card and independent elimination."""
from powers import *
import powers

def test(both):
    rand=rng('compare')
    found=Counter()
    for trial in range(3000):
        n=rand.randint(3,10) if trial<2900 else 83
        if n<83:
            while True:
                b,s,q=[bytes(rand.sample(range(n),n)) for _ in range(3)]
                if s!=bytes(range(n)):
                    break
            m=Model('',b,s,q,())
        else:
            m=menu()[0][trial%12]
        a=rand.randrange(2,min(n,12)+1)
        L=rand.randint(5,16) if n<83 else rand.randint(16,32)
        t=bytes(rand.choices(range(a),k=L))
        w=bytearray(rand.choices(range(n),k=L))
        if trial%3:
            ds=[old.power(m.s,rand.randrange(1,120)) for _ in range(a-1)]+[m.q]
            deck=m.b
            r=rand.choices(range(n),k=a)
            for i,x in enumerate(t):
                w[i]=deck[r[x]]
                deck=bytes(deck[j] for j in ds[x])
            if trial%3==1:
                w[rand.randrange(L)]=rand.randrange(n)
        runs=[]
        for route,fast in [(0,False),(0,True)]+([(1,True)] if both else []):
            powers.FAST=fast
            runs.append(local(route,m,a,t,[0],bytes(w),time.process_time()+10)[:2])
        assert len(set(runs))==1,(m,t,w,runs)
        if trial%3==2:
            assert runs[0][0][0]
        found[runs[0][0][0]]+=1
    return found

def compare(mode,route,other):
    name=f'power_{mode}_{route}'
    x,y=[json.loads((OUT/(k+'.json')).read_text())['cells'] for k in (name,other)]
    assert set(x)==set(y)
    for k in x:
        assert [r[:4] for r in x[k]]==[r[:4] for r in y[k]]
    return len(x)

if __name__=='__main__':
    tic=time.process_time()
    both='both' in sys.argv
    data=dict(tiny=test(both),pilot=compare('fast',0,'power_pilot_0'))
    if both:
        data['other']=compare('fast',1,'power_pilot_0')
    data['cpu']=time.process_time()-tic
    print(data)
    save('compare_both' if both else 'compare_cache',data)
