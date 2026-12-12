"""From repository root, python3 -B scripts/work/W576/screen576.py."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product, permutations
from pathlib import Path
import math, json, time, sys, random, hashlib
sys.path.insert(0,'scripts/work/W550')
import main as old
import support
from double import roles
OUT=Path('results/work/W576')

def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W576|{arm}|{i}'.encode()).digest(),'big'))

def sweep(s,end):
    live={}
    counts=Counter(s)
    r=c=0
    for i,x in enumerate(s):
        if counts[x]!=2 or x==end:
            continue
        if x in live:
            j=live.pop(x)
            inside=sum(t<j for t in live.values())
            r+=inside
            c+=len(live)-inside
        else:
            live[x]=i
    return r,c

def quadruples(s,end):
    pos=defaultdict(list)
    for i,x in enumerate(s):
        if x!=end:
            pos[x].append(i)
    r=c=0
    for (i,k),(j,l) in combinations(sorted(v for v in pos.values() if len(v)==2),2):
        r+=i<j<l<k
        c+=i<j<k<l
    return r,c

def exact_check():
    # All no-double words over 3 symbols through length 9, grouped by graph.
    graphs=defaultdict(set)
    for n in range(1,10):
        for s in product(range(3),repeat=n):
            if all(i!=j for i,j in zip(s,s[1:])):
                graphs[s[0],s[-1],tuple(sorted(zip(s,s[1:])))].add(s)
    total=valid=parallel=loop=movable=0
    for (a,b,edges),words in graphs.items():
        s=min(words)
        assert len(words)==support.count(s) and set(old.exact(s))==words
        g=old.EulerSampler(s)
        nodes=list(g.adj)
        hist=Counter()
        for orders in product(*(permutations(g.adj[v]) for v in nodes)):
            total+=1
            q=dict(zip(nodes,map(list,orders)))
            path=[a]
            while q.get(path[-1]):
                path.append(q[path[-1]].pop()[0])
            if len(path)==len(s):
                valid+=1
                hist[tuple(path)]+=1
        factor=math.prod(math.factorial(m) for m in Counter(edges).values())
        assert hist==Counter({w:factor for w in words})
        parallel+=factor>1
        loop+=a==b
        movable+=len(hist)>1
        for w in words:
            for end in (None,0,1,2):
                assert sweep(w,end)==quadruples(w,end)==roles(w,end)[:2]
    return dict(graphs=len(graphs),orders=total,valid=valid,parallel=parallel,
                circuits=loop,movable=movable,words=sum(map(len,graphs.values())))

def ratio(rc):
    r,c=rc
    return Fraction(r-c,r+c)

def packet(x,runs):
    return [tuple(x[p][a:b]) for p,a,b in runs]

class Graph:
    def __init__(self,seq,ends):
        self.ends=ends
        self.samplers=[old.EulerSampler(s) for s in seq]
        self.sizes=list(map(support.count,seq))

    def draw(self,g):
        return [tuple(o.draw(g)) for o in self.samplers]

    def count(self,seq,check=False):
        rows=[sweep(s,e) for s,e in zip(seq,self.ends)]
        if check:
            assert rows==[quadruples(s,e) for s,e in zip(seq,self.ends)]
            assert rows==[roles(s,e)[:2] for s,e in zip(seq,self.ends)]
        return tuple(map(sum,zip(*rows)))

    def test(self,seq,arm,i,B):
        rc=self.count(seq,True)
        s=ratio(rc)
        h=Counter()
        strings=set()
        local=[set() for _ in seq]
        g=rng(arm,i)
        for _ in range(B):
            trial=self.draw(g)
            h[self.count(trial,arm=='eye')]+=1
            strings.add(tuple(trial))
            for a,b in zip(local,trial):
                a.add(b)
        scores=Counter()
        for k,m in h.items():
            scores[ratio(k)]+=m
        top=max(scores)
        ge=sum(m for v,m in scores.items() if v>=s)
        mean=sum(float(v)*m for v,m in scores.items())/B
        p=(ge+1)/(B+1)
        return dict(rc=rc,S=float(s),mean=mean,p=p,ge=ge,ties=scores[s],call=p<=.05 and float(s)>mean,
                    support=math.prod(self.sizes),sizes=self.sizes,seen=len(strings),
                    local_seen=list(map(len,local)),distinct=len(scores),lo=str(min(scores)),hi=str(top),
                    at_max=scores[top],p_at_max=(1+scores[top])/(B+1),
                    hist=[[r,c,m] for (r,c),m in sorted(h.items())])

def save(name,d):
    p=OUT/(name+'.json')
    p.write_text(json.dumps(d,separators=(',',':'))+'\n')
    assert p.stat().st_size<2**20

def main():
    start=time.monotonic()
    checks=exact_check()
    print(checks,flush=True)
    x,_,runs=old.load()
    ends=[next(iter(x[p][b:b+1]),None) for p,a,b in runs]
    draw=old.n_sampler(x,runs)
    data={'checks':checks,'runs':runs,'ends':ends}
    for kind in ('sparse','hub'):
        for arm in ('pos','neg'):
            table=[]
            for i in range(24):
                if kind=='sparse':
                    base=draw(rng('N',i))
                    g=Graph(base,ends)
                    z=rng(arm,i)
                    trials=[g.draw(z) for _ in range(64 if arm=='pos' else 1)]
                    counts=[g.count(t) for t in trials]
                    j=max(range(len(trials)),key=lambda k:ratio(counts[k]))
                    row=g.test(trials[j],kind+arm,i,199)
                    row.update(choice=j,candidates=counts)
                else:
                    base=packet(old.plant(x,runs,arm,'C'+str(i)),runs)
                    g=Graph(base,ends)
                    row=g.test(base,kind+arm,i,199)
                table.append(row)
            print(kind,arm,sum(a['call'] for a in table),time.monotonic()-start,flush=True)
            data[kind+arm]=table
    data['calibration_seconds']=time.monotonic()-start
    save('controls',data)
    seq=packet(x,runs)
    g=Graph(seq,ends)
    obs=g.count(seq,True)
    assert obs==(139,152)
    row=g.test(seq,'eye',0,999)
    row['local']=[sweep(s,e) for s,e in zip(seq,ends)]
    row['seconds_total']=time.monotonic()-start
    save('eye',row)
    print({k:v for k,v in row.items() if k!='hist'})

if __name__=='__main__':
    main()
