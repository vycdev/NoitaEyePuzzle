from subsets import *

def attempt(g,q,k,rng,limit=500):
    a={v:(1<<k)-1 for v in g if v not in q}
    for v in a:
        for i,w in enumerate(q):
            if g[v]>>w&1:a[v]^=1<<i
    adj={v:set(a)&set(bits(g[v])) for v in a}
    nodes=0
    slots=[[v] for v in q]+[[] for _ in range(k-len(q))]
    def search(a):
        nonlocal nodes
        nodes+=1
        if nodes>limit:raise TimeoutError
        if not a:return True
        v=min(a,key=lambda v:(size(a[v]),-len(a.keys()&adj[v])+rng.random()*5))
        vs=a.pop(v)
        empty=False
        nb=a.keys()&adj[v]
        def pressure(i):
            return sum(1/size(a[w]) for w in nb if a[w]>>i&1)+rng.random()*.6
        for i in sorted(bits(vs),key=pressure):
            if not slots[i]:
                if empty:continue
                empty=True
            slots[i].append(v)
            b=a.copy()
            for w in nb:b[w]&=~(1<<i)
            if search(b):return True
            slots[i].pop()
        return False
    return slots if search(a) else None

if __name__=='__main__':
    for frame,t in [('body',0),('payload',1)]:
        x=[s[t:] for s in inputs()]
        d={int(k):v for k,v in json.loads((TMP/(frame+'.json')).read_text()).items()}
        for m,xs in subsets(x):
            v=d[m]
            if v['lo']==len(v['groups']):continue
            g,_=events(xs)
            rng=seed(frame,m)
            for k in range(v['lo'],len(v['groups'])):
                for i in range(12):
                    try:groups=attempt(g,v['clique'],k,rng,150)
                    except TimeoutError:continue
                    if groups:
                        verify(xs,v['clique'],groups)
                        v['groups']=groups
                    else:v['lo']=k+1
                    break
                if k==len(v['groups']):break
            print(frame,m,v['lo'],len(v['groups']),flush=True)
        (TMP/(frame+'_better.json')).write_text(json.dumps(d))
