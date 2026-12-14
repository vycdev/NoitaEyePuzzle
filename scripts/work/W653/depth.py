from front import *

def live(runs):
    cuts=set()
    for p,a,x in runs:
        seen=set()
        for i,v in enumerate(x):
            seen.add(v)
            cuts.add(frozenset(seen.intersection(x[i+1:])))
    return {c for c in cuts if c and not any(c<d for d in cuts)}

def along(runs):
    sets=set()
    for p,a,x in runs:
        starts={v:x.index(v) for v in x}
        ends={v:len(x)-1-x[::-1].index(v) for v in x}
        for v in starts:
            sets.add(frozenset(u for u in starts if starts[u]<=starts[v]<ends[u]))
    return sorted(sets,key=lambda c:(len(c),sorted(c)))

class Instance:
    def __init__(self,runs):
        self.runs=runs
        self.g,b,self.n=conflicts(runs)
        self.h,_=sweep(runs)
        self.cuts=live(runs)
        self.alt=along(runs)
        self.peak=max(map(len,self.alt))
        assert self.cuts=={c for c in self.alt if c and not any(c<d for d in self.alt)}
        assert self.g==self.h
        self.cache={}
    def ask(self,s,q,d,cap=599):
        key=f'{s},{q},{d}'
        if key in self.cache:return self.cache[key]['status']=='SAT'
        def encode(cuts):
            rows=[''.join('1' if v in c else '0' for v in sorted(self.g[0])) for c in cuts if len(c)>d]
            return (d,len(rows),*sorted(rows))
        if d==1:
            both={v:self.g[0][v]|self.g[1][v] for v in self.g[0]}
            assert all(both[v]==sum(1<<w for w in both if w!=v and any({v,w}<=c for c in self.cuts)) for v in both)
            a=first([both,both],s+q,0,cap,(1,0))
        else:
            a=first(self.g,s,q,cap,encode(self.cuts))
        if a['status']=='SAT':
            check(a,self.runs,s,q,self.n)
            assert max(a['events']['peak'])<=d
        elif a['status']=='UNSAT':
            z=second(self.h,s,q,cap,encode(self.alt))
            assert z['status']=='UNSAT',(key,z)
            a['audit']=z
        else:raise TimeoutError(key)
        self.cache[key]=a
        return a['status']=='SAT'

def probe(inst,base):
    pts=base['minimal']
    least=min(map(sum,pts))
    lo=inst.peak
    union={v:inst.g[0][v]|inst.g[1][v] for v in inst.g[0]}
    c=clique(union)
    print('peak',lo,'clique',len(c),flush=True)
    k=len(c)
    while not inst.ask(k,0,1):k+=1
    print('depth 1',k,flush=True)
    minimum={}
    for s,q in pts:
        if s*q and s+q>least:continue
        for d in range(2,lo+1):
            if inst.ask(s,q,d):break
        print('depth',s,q,d,flush=True)
        minimum[f'{s},{q}']=d
    for total in range(max(least,(lo+1)//2),k+1):
        choices=[]
        for s in range(total+1):
            if any(u<=s and v<=total-s for u,v in pts):
                if inst.ask(s,total-s,2):choices.append(s)
        print('two',total,choices,flush=True)
        if choices:break
    return dict(peak=lo,clique=c,one=k,two=total,stacks=choices,depth=minimum,tests=inst.cache)

def tiny():
    counts=Counter()
    for i in range(96):
        r=random.Random(int.from_bytes(hashlib.sha256(f'W653|depth|{i}'.encode()).digest(),'big'))
        z=[(j,0,[r.randrange(5) for _ in range(r.randint(1,16))]) for j in range(2)]
        inst=Instance(z)
        v=list(inst.g[0])
        for total in range(1,5):
            for s in range(total+1):
                best=99
                for ds in itertools.product(range(total),repeat=len(v)):
                    a=simulate(z,dict(zip(v,ds)),s)
                    if a:best=min(best,max(a['peak']))
                for d in range(1,4):
                    assert inst.ask(s,total-s,d)==(best<=d)
                    counts[str(best<=d)]+=1
    return counts

if __name__=='__main__':
    first=Native('typed','bounded')
    second=Native('partition','bounded')
    start=time.perf_counter()
    d=dict(test=tiny())
    print(d,flush=True)
    base=json.loads((out/'typed.json').read_text())
    for name,runs in frames().items():
        d[name]=probe(Instance(runs),base[name])
        d['wall']=time.perf_counter()-start
        (out/'depth.json').write_text(json.dumps(d,separators=(',',':'))+'\n')
    first.close()
    second.close()
