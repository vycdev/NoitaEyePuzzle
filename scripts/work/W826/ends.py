"""Independent decision on the few remaining domain-controlled practice tables."""
import json
from time import process_time
from model import OUT,prepare,save,rng,sd,base
from wide import simulated
from controls import plant
from domains import truth


def decide(c,ys,f,budget):
    def go(a,i,t,h,b):
        while i<len(ys):
            while t<len(ys[i]):
                r = (c.d[t]+f[int(h,2)])%c.A if t else a
                z = ys[i][t]
                if z not in c.F[r]: return False
                x = c.F[r].index(z)
                t += 1
                if t==len(ys[i]): break
                if x not in b:
                    budget[0] += 1
                    assert budget[0]<=2000000 and process_time()<budget[1]
                    return any(go(a,i,t,h[1:]+s,{**b,x:s}) for s in '01')
                h = h[1:]+b[x]
            i,t,h = i+1,0,'0000'
        return True
    return any(go(a,0,0,'0000',{}) for a in range(c.A+1) if all(y[0] in c.F[a] for y in ys))


def run():
    old = json.loads((OUT/'domains.json').read_text())['cases']
    out = []
    for record in old:
        cid = record['id']
        c,ys,f = simulated(cid,'positive')
        r = rng('offset-pairs',cid)
        domain = [r.sample([x,r.choice([j for j in range(c.A) if j!=x])],2) for x in f]
        if record['changed']:
            _,js,_,_,_,_,b = plant(cid,tag='wide',depth=4)
            t = len(ys[3])-1
            high = 8*b[js[3][t-4]]+4*b[js[3][t-3]]+2*b[js[3][t-2]]
            legal = set().union(*(c.F[(f[high+z]+c.d[t])%c.A] for z in range(2)))
            ys[3][-1] = r.choice(sorted(set(range(82))-legal))
        ids = truth(c,ys,domain)
        assert bin(ids).count('1')==record['count']
        start = process_time()
        budget = [0,start+2]
        yes = 0
        while ids:
            j = (ids&-ids).bit_length()-1
            table = [options[(j>>i)&1] for i,options in enumerate(domain)]
            yes += decide(c,ys,table,budget)
            ids &= ids-1
        elapsed = process_time()-start
        assert elapsed<2 and all(q[0]==int(bool(yes)) for q in record['checks'])
        out.append(dict(id=cid,changed=record['changed'],fresh=record['count'],
                        permanent=yes,splits=budget[0],cpu=elapsed))
    return out


if __name__=='__main__':
    prepare()
    tic = process_time()
    rows = run()
    for x in (0,1):
        print(x,[sum(q[name] for q in rows if q['changed']==x)
                 for name in ('fresh','permanent','splits','cpu')])
    save('ends',dict(cases=rows,driver=process_time()-tic))
