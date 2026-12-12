"""Sampler, scorer, high-width join and reference-bank audits."""
from distribution import *

class Tape:
    def __init__(self,g,orders):
        self.by_id={i:v for v,ee in g.adj.items() for _,i in ee}
        self.orders=orders
    def choice(self,edges):
        v=self.by_id[edges[0][1]]
        edge=self.orders[v][-1]
        assert edge in edges
        return edge
    def shuffle(self,edges):
        if not edges:return
        v=self.by_id[edges[0][1]]
        edges.sort(key=self.orders[v].index,reverse=True)

def wilson():
    graphs={}
    for n in range(1,10):
        for s in product(range(3),repeat=n):
            if all(a!=b for a,b in zip(s,s[1:])):
                graphs[s[0],s[-1],tuple(sorted(zip(s,s[1:])))]=s
    maps=cycles=0
    for s in graphs.values():
        g=old.EulerSampler(s)
        nodes=list(g.adj)
        other=sorted(set(s)-{s[-1]})
        d=Counter(s[:-1])
        e=Counter(zip(s,s[1:]))
        visits=Fraction(1)
        if len(other)==2:
            a,b=other
            loop=Fraction(e[a,b]*e[b,a],d[a]*d[b])
            visits=1/(1-loop)
            cycles+=bool(loop)
        tree=visits/math.prod(d[v] for v in other)
        order=tree/math.prod(math.factorial(m-(v!=s[-1])) for v,m in d.items())
        law=Counter()
        for perm in product(*(permutations(g.adj[v]) for v in nodes)):
            orders=dict(zip(nodes,perm))
            path=[s[0]]
            pos=Counter()
            for _ in s[:-1]:
                v=path[-1]
                if pos[v]==d[v]:break
                path.append(orders[v][pos[v]][0])
                pos[v]+=1
            if len(path)!=len(s):continue
            assert g.draw(Tape(g,orders))==path
            maps+=1
            law[tuple(path)]+=order
        assert set(law)==set(support.trails(s))
        assert set(law.values())=={Fraction(1,len(law))}
    return dict(graphs=len(graphs),maps=maps,geometric_cycles=cycles)

def lanes():
    n=0
    for width in range(2,24):
        for i in range(6):
            prefix=list(range(width))
            suffix=prefix[:]
            if i==1:suffix.reverse()
            if i>1:rng('lane'+str(i),width).shuffle(suffix)
            s=prefix+suffix
            result=subprocess.check_output([str(TMP/'count'),str(width)],text=True,
                     input=' '.join(map(str,[len(s),-1]+s))+'\n')
            assert tuple(map(int,result.split()))==(width,*quadruples(s,None))
            n+=1
    return n

def replay():
    controls=json.loads((OUT/'controls.json').read_text())
    eye=json.loads((OUT/'eye.json').read_text())
    records=[eye]+[row for a in ('sparsepos','sparseneg','hubpos','hubneg') for row in controls[a]]
    gaps=[]
    for row in records:
        s=ratio(row['rc'])
        h=hist(row)
        total=sum(h.values())
        mean=sum(ratio(t)*m for t,m in h.items())/total
        p=Fraction(1+sum(v for k,v in h.items() if ratio(k)>=s),1+total)
        assert abs(float(mean)-row['mean'])<1e-14 and float(p)==row['p']
        assert (s>mean and p<=Fraction(1,20))==row['call']
        gaps.append(abs(float(s-mean)))
        if 'choice' in row:
            scores=list(map(ratio,row['candidates']))
            assert scores.index(max(scores))==row['choice'] and max(scores)==s
    seq,ends=zip(*rows())
    samplers=list(map(old.EulerSampler,seq))
    obs=ratio(eye['rc'])
    scores=[]
    for j in range(999):
        g=old.rng('C.eye.0.D',j)
        pairs=[quadruples(o.draw(g),end) for o,end in zip(samplers,ends)]
        scores.append(ratio(tuple(map(sum,zip(*pairs)))))
    p=(1+sum(t>=obs for t in scores))/1000
    mean=float(sum(scores)/999)
    assert p==.556 and round(mean,6)==-.032806
    return dict(decisions=len(records),minimum_mean_gap=min(gaps),original_p=p,original_mean=mean)

if __name__=='__main__':
    start=time.monotonic()
    out=dict(wilson=wilson(),lanes=lanes(),replay=replay())
    out['seconds']=time.monotonic()-start
    print(out)
    save('audit',out)
