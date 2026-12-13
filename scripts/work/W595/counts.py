"""Universal and existential compatibility for fixed panel totals."""
from bounds import *
from itertools import product,combinations
from words import literal
import random

def universal(c,free):
    if len(c)==1:return True
    if not free:return max(c)<=2
    return max(c)<=4 and (len(c)==2 or sum(x>2 for x in c)<=1)

def possible(c,free):
    return max(c)<=min(c)//2*2+(4 if free else 2)

def test():
    checked=0
    for k in (1,2,3):
        table=literal(k,2)
        for f in (0,1):
            flags={}
            for n in range(9):
                for w in product(range(k),repeat=n):
                    c=tuple(w.count(i) for i in range(k))
                    flags.setdefault(c,set()).add(bool(table[w] if f else table[w]&1))
            for c,values in flags.items():
                assert universal(c,f)==(False not in values),(c,f,values)
                assert possible(c,f)==(True in values),(c,f,values)
                checked+=1
    return checked

def certify(cover,b,rule,f):
    assert sorted(sum(cover,[]))==list(range(83)) and all(1<=len(r)<=5 for r in cover)
    assert all(rule([w.count(a) for a in row],f) for row in cover for w in b)
    if rule==universal:verify(b,cover,f,target=len(cover))
    else:
        for row in cover:
            for w in b:
                n=[w.count(a) for a in row]
                m=min(n)//2
                lead=[a for a,v in zip(row,n) for _ in range(max(0,v-2*m-2))]
                tail=[a for a,v in zip(row,n) for _ in range(min(v-2*m,2))]
                word=lead+row*(2*m)+tail
                assert [word.count(a) for a in row]==n and pads(word,row,f)

def universal_cover(b,f):
    mandatory=[i for i in range(83) if max(w.count(i) for w in b)>(4 if f else 2)]
    other=sorted(set(range(83))-set(mandatory))
    heavy={i:{j for j,w in enumerate(b) if w.count(i)>2} for i in other}
    low=(len(other)+4)//5
    rng=random.Random(595)
    for t in range(1000):
        rng.shuffle(other)
        bins=[[] for _ in range(low)]
        used=[set() for _ in bins]
        for x in sorted(other,key=lambda a:-len(heavy[a])):
            candidates=[i for i,r in enumerate(bins) if len(r)<5 and not used[i]&heavy[x]]
            if not candidates:break
            j=min(candidates,key=lambda i:(len(bins[i]),len(used[i])))
            bins[j].append(x)
            used[j]|=heavy[x]
        else:
            cover=[[x] for x in mandatory]+bins
            certify(cover,b,universal,f)
            return dict(forced=mandatory,cover=cover,minimum=len(cover),attempts=t+1)
    raise RuntimeError('No universal packing at lower bound')

def existential_zero(b):
    def pair(x,y):
        return all(possible([w.count(x),w.count(y)],0) for w in b)
    nbr={x:{y for y in range(x+1,83) if pair(x,y)} for x in range(83)}
    def walk(row,avail):
        for x in sorted(avail):
            r=row+[x+1]
            yield r+[0]*(5-len(r))
            if len(r)<5:yield from walk(r,avail&nbr[x])
    rows=np.asarray(list(walk([],set(range(83)))),dtype=np.uint8)
    cost=np.ones(len(rows),dtype=np.int64)
    active=rows[:,2]==0
    # Prefer fast LP pricing; all pairs and a stratified sample of large rows.
    active[np.random.default_rng(595).integers(len(rows),size=2000)]=True
    cert,slack=price(rows,cost,False,active)
    print('existential zero',len(rows),cert,flush=True)
    save('exists0_price',dict(columns=len(rows),**cert))
    val,w=integer(rows,cost,False,active,cert['lower'],slack,595)
    certify(w,b,possible,False)
    return dict(columns=len(rows),cover=w,**cert)

if __name__=='__main__':
    t=time.monotonic()
    b=csv_bodies()
    data=dict(tiny=test())
    for f in (0,1):
        row=universal_cover(b,f)
        print(f,row,flush=True)
        data[f'universal{f}']=row
    w=read_json(OUT/'free17.json')['cover']
    certify(w,b,possible,True)
    data['possible1']=dict(cover=w,minimum=len(w))
    save('counts',data)
    data['possible0']=existential_zero(b)
    data['seconds']=time.monotonic()-t
    save('counts',data)
