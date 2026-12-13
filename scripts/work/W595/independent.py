"""Second exact-cover engine. Branch on bitsets of columns and remove conflicts."""
from verify import *
from target import accept
from rosters import names

def scan(name,target):
    rec=load('price_groups' if name=='groups' else 'bound_cells')
    weights=np.array([0,*rec['weights']],dtype=np.int64)
    capacity=rec['maximum']
    budget=1000000*target-int(weights.sum())+capacity*27
    strict={int(c)%(1<<54) for c in np.fromfile(BULK/'ranks1',dtype='<u8')}
    data=np.fromfile(BULK/'ranks2',dtype='<u8')
    codes=data%(1<<54)
    score=sum(weights[(codes>>s)&127] for s in (28,21,14,7,0))
    if name=='groups':
        # All rows pay one except those independently verified one-ticket rows.
        score-=1000000
        for c in strict:
            assert sum(weights[x+1] for x in labels(c))<=capacity
        keep=[(c,0) for c in strict]
        keep.extend((int(c),1) for c in codes[score>=capacity-budget])
    else:
        lookup=np.array([m.bit_count() for m in range(512)])
        cost=lookup[data>>54]
        score-=cost*1000000
        keep=list(zip(map(int,codes[score>=capacity-budget]),map(int,cost[score>=capacity-budget])))
    assert int(score.max())<=capacity
    rows={}
    for c,cost in keep:
        loss=capacity+cost*1000000-sum(rec['weights'][x] for x in labels(c))
        if loss<=budget:
            m=rowmask(c)
            assert m not in rows and loss>=0
            rows[m]=(loss,cost)
    return rows,budget

class Search:
    def __init__(self,fees):
        self.menu=sorted(fees,key=lambda m:fees[m][0])
        self.labels=[names(m) for m in self.menu]
        self.fees=[fees[m] for m in self.menu]
        self.columns=[sum(1<<j for j,r in enumerate(self.labels) if x in r) for x in range(83)]
        self.all=(1<<len(self.menu))-1
        self.nodes=0
    def remove(self,live,row):
        for x in row:live&=~self.columns[x]
        return live
    def solve(self,left,available,k,budget,price):
        from bisect import bisect_right
        self.nodes+=1
        if not k:return not left and budget==price==0
        if len(left)<k or len(left)>k*5:return False
        end=bisect_right(self.loss,budget)
        available&=(1<<end)-1
        pivot=min((self.columns[x]&available for x in reversed(left)),key=int.bit_count)
        while pivot:
            j=pivot.bit_length()-1
            pivot^=1<<j
            loss,cost=self.fees[j]
            if cost>price:continue
            row=self.labels[j]
            if self.solve([x for x in left if x not in row],self.remove(available,row),
                          k-1,budget-loss,price-cost):return True
        return False

def rosters():
    rows,budget=scan('groups',3)
    strict={m:f for m,f in rows.items() if not f[1]}
    double={m:f[0] for m,f in rows.items() if f[1]}
    assert len(rows)==6897
    engine=Search(strict)
    engine.loss=[x for x,y in engine.fees]
    actual=load('rosters')
    triples={}
    # Include 4+5+5, independently of W257. The one-ticket floor requires >=14.
    for a,b,c in combinations(sorted(double),3):
        if (a&b or (a|b)&c):continue
        loss=double[a]+double[b]+double[c]
        if loss>budget:continue
        triples.setdefault(a|b|c,[]).append((a,b,c))
    solutions=[]
    rejected=Counter()
    for m,ts in triples.items():
        a,b,c=ts[0]
        rem=budget-double[a]-double[b]-double[c]
        if m.bit_count()==15:
            status,count,index=actual['records'][str(m)]
            assert count==len(ts)
        else:
            assert m.bit_count()==14
            status='NO'
        if status=='YES':
            base=actual['bases'][index]
            unused=set(range(83))-set(names(m))-set(sum(base,[]))
            ss=base+[[x] for x in sorted(unused)]
            for triple in ts:
                cover=ss+[names(r) for r in triple]
                data=accept(cover,'groups',3)
                assert data['scores']['population']==15 and len(ss)==24
                assert all(all(v) for v in data['one_ticket'][:24])
                assert sum(not all(v) for v in native_cuts(physical_bodies(),cover,1))==3
                solutions.append(dict(basis=index,groups=cover[-3:],roster=names(m)))
        else:
            assert status=='NO'
            rejected[m.bit_count()]+=1
            assert not engine.solve(names(((1<<83)-1)^m),engine.remove(engine.all,names(m)),24,rem,0)
    assert sum(m.bit_count()==15 for m in triples)==actual['rows']
    assert len(solutions)==actual['totals']['splits']
    common=set.intersection(*(set(d['roster']) for d in solutions))
    groups=set.intersection(*(set(map(tuple,d['groups'])) for d in solutions))
    print('replay',engine.nodes,rejected,sorted(common),groups,flush=True)
    return dict(solutions=solutions,forced=sorted(common),groups=sorted(groups),nodes=engine.nodes,rejected=rejected)

def cells():
    rows,budget=scan('cells',14)
    engine=Search(rows)
    engine.loss=[x for x,y in engine.fees]
    assert not engine.solve(list(range(83)),engine.all,27,budget,14)
    print('cells14 rejected',engine.nodes,flush=True)
    return dict(columns=len(rows),nodes=engine.nodes,budget=budget)

if __name__=='__main__':
    t=time.monotonic()
    out=dict(rosters=rosters(),cells=cells())
    save('independent',dict(**out,seconds=time.monotonic()-t))
