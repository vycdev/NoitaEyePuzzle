from audit import *
def subsets(xs):
    for m in range(1,512):
        yield m,[xs[v] for v in bits(m)]

def run(frame,x):
    t=time.perf_counter()
    saved={}
    for m,xs in subsets(x):
        g,p=graph(xs)
        q=clique(g)
        upper=greedy(g,q,seed('greedy',0))
        lo=len(q)
        while lo<len(upper):
            try:groups,n=assign(g,q,lo,5000)
            except TimeoutError:break
            if groups:
                upper=groups
                break
            lo+=1
        verify(xs,q,upper)
        saved[m]=dict(clique=q,groups=upper,lo=lo)
        if m%64==0:print(frame,m,round(time.perf_counter()-t,2),flush=True)
    (TMP/(frame+'.json')).write_text(json.dumps(saved))
    print(frame,Counter((d['lo']-len(d['clique']),len(d['groups'])-d['lo']) for d in saved.values()),time.perf_counter()-t)
if __name__=='__main__':
    for frame,t in [('body',0),('payload',1)]:run(frame,[s[t:] for s in inputs()])
