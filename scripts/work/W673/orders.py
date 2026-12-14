from main import A,P,X,COL,OUT,save,ordered,build,execute,relations
from phases import preamble
from collections import Counter,defaultdict
import sys,json,math,itertools

def read(name):return json.loads((OUT/(name+'.json')).read_text())
panels={0:COL[0]}
for j in range(1,len(COL)):
    for k in (j,-j):panels[k]=tuple(x[k] for x in X)
def match_orders(v,target):
    # Enumerate bijections within each repeated-label fiber.
    keys=sorted(set(v))
    slots=[[j for j,x in enumerate(v) if x==key] for key in keys]
    places=[[j for j,x in enumerate(target) if x==key] for key in keys]
    for lists in itertools.product(*(itertools.permutations(s) for s in slots)):
        out=[None]*9
        for to,src in zip(places,lists):
            for i,j in zip(to,src):out[i]=j
        assert sorted(out)==list(range(9))
        yield tuple(out)
def scan(mode):
    build(mode)
    v=ordered(panels)
    if mode=='orders':v='\n'.join(preamble())+'\n'+v
    primes=[2,3,7,11,31,151,331]
    assert math.prod(primes)*3==P-1 and pow(A,P-1,P)==1
    assert all(pow(A,(P-1)//q,P)!=1 for q in primes)
    logs,tm=execute(mode,v)
    hits=sorted([list(map(int,r.split()[1:])) for r in logs[:-1]])
    label,value=logs[-1].split()
    if mode=='orders':
        assert int(value)==3*sum(math.factorial(9)//math.prod(math.factorial(n) for n in Counter(v).values()) for v in panels.values())
    result=dict(hits=hits,seconds=tm,**{label:int(value)})
    save(mode+'_direct.json',result)
    print(result)
def combine():
    rows=read('orders_direct')['hits']
    assert read('orbit_direct')['hits']==rows
    common=defaultdict(set)
    anchor_orders=[]
    for half in ('first','second'):
        for h in read('windows_'+half)['hits']:
            order=tuple(h['order'])
            common[order].add(h['k'])
            if h['k']==0:anchor_orders.append(order)
    build('check')
    requests=['0 0 '+' '.join(str(pow(A,i,P)) for i in range(11))]
    rlist=[]
    for order in anchor_orders:
        for k,v in panels.items():
            for law in range(3):
                rlist.append((order,k,law))
                requests.append(f'1 {len(rlist)} 83 {law} 0 9 '+' '.join(str(v[j]) for j in order))
    events,seconds=execute('check','\n'.join(requests)+'\n')
    observed=[]
    for line in events:
        if line.startswith('hit'):
            i,_,_,seed=map(int,line.split()[1:])
            observed.append((*rlist[i-1],seed))
    expected=[]
    direct=defaultdict(set)
    hits=[]
    for k,law,seed in rows:
        s=seed
        v=[]
        for i in range(9):
            s=A*s%P
            v.append([83*s//P,round(82*s/P),int(83*(s*4.656612875e-10))][law])
        assert sorted(v)==sorted(panels[k])
        orders=list(match_orders(panels[k],v))
        for order in orders:
            common[order].add(k)
            direct[k].add(order)
            if order in anchor_orders:expected.append((order,k,law,seed))
        hits.append(dict(k=k,rule='FRD'[law],seed=seed,vector=v,compatible=len(orders),relations=relations(abs(k),seed)))
    assert sorted(expected)==sorted(observed)
    total=math.factorial(9)
    for h in hits:h['direct_order_rate']=len(direct[h['k']])/total
    hist=Counter(map(len,common.values()))
    hist[0]=total-len(common)
    c0=[dict(order=o,targets=sorted(t)) for o,t in common.items() if 0 in t]
    multi=[dict(order=o,targets=sorted(t)) for o,t in common.items() if len(t)>=2]
    summary=dict(orders=total,histogram=hist,at_least_two_rate=len(multi)/total,multi=multi,c0_orders=c0,
                 natural=sorted(common[tuple(range(9))]),direct=hits,check_queries=len(rlist),check_seconds=seconds)
    print(summary)
    save('orders.json',summary)
if __name__=='__main__':
    if sys.argv[1]=='combine':combine()
    else:scan(sys.argv[1])
