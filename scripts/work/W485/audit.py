"""Recompute the sealed statistics, integrate over seeded choices and inspect triangles."""
from evaluate import *
from math import comb
from itertools import combinations

def sweep(raw):
    blocks=defaultdict(list)
    for i,x,j,y,n in raw:
        blocks[i,j,y-x].append((x+4,x+n-5))
    result={}
    for (i,j,d),intervals in blocks.items():
        for x in range(min(l for l,r in intervals),max(r for l,r in intervals)+1):
            coverage=[(r-l+9,min(x-l,r-x)) for l,r in intervals if l<=x<=r]
            if coverage: result[i,x,j,x+d]=max(coverage)
    return result

def closure(w):
    parent={}
    def root(x):
        while x in parent: x=parent[x]
        return x
    def merge(a,b):
        x,y=root(a),root(b)
        if x!=y: parent[max(x,y)]=min(x,y)
    for i,j,n in s.PAIRS:
        for x in range(n): merge((i,x),(j,x))
    direct=set()
    for i,x,j,y,n in w:
        for u in range(n):
            merge((i,x+u),(j,y+u))
            direct.add((i,x+u,j,y+u))
    return lambda e:'direct' if e in direct else 'forced' if root(e[:2])==root(e[2:]) else None

def full(c,raw):
    w=margin(raw)
    while True:
        t,step=s.choose_trim(dict(glyphs=c,n=83,lengths=s.L,opening_pairs=s.PAIRS),w)
        replay.adjudicate(w,c,s.PAIRS,step,t)
        if not step: return s.ties(w)
        w=t

def triangles(edges,text,tally,witness):
    adj=defaultdict(set)
    for e in edges:
        adj[e[:2]].add(e[2:])
        adj[e[2:]].add(e[:2])
    for e,score in sorted(edges.items()):
        a,b=e[:2],e[2:]
        mids=adj[a]&adj[b]
        assert score==len({v[0] for v in mids})
        x,y=[text[i][t] for i,t in (a,b)]
        patt=[]
        for k,t in sorted(mids):
            z=text[k][t]
            label=('all' if x==z else 'query') if x==y else (
                   'left' if x==z else 'right' if y==z else 'none')
            patt.append(label)
            tally['incidence/'+label]+=1
            if a<b<(k,t):
                triple=''.join(map(str,[a[0],b[0],k]))
                tally['triangle/'+triple+'/'+str(len({x,y,z}))]+=1
        role='equal' if x==y else 'false'
        group='early' if b[0]<=2 else 'late' if a[0]>=4 and 5 not in (a[0],b[0]) else 'other'
        tally[f'{group}/{score}/{role}']+=1
        if x!=y and score:
            key='false/'+','.join(sorted(patt))
            tally[key]+=1
            witness.setdefault(key,[e,sorted(mids),[x,y]+[text[k][t] for k,t in sorted(mids)]])
        tally[f'cells/{len(mids)}']+=1

def replay_auc(groups,scores,yes):
    nums=[]
    for group in groups.values():
        u=[scores[e] for e in group if e in yes]
        v=[scores[e] for e in group if e not in yes]
        if u and v:
            nums.append((sum((x>y)*2+(x==y) for x in u for y in v),2*len(u)*len(v)))
    if nums:
        return [sum(x for x,y in nums)/sum(y for x,y in nums),mean(x/y for x,y in nums),
                sum(y for x,y in nums)//2]
    return [None,None,0]

def convolve(a,b):
    out=Counter()
    for i,n in a.items():
        for j,m in b.items(): out[i+j]+=n*m
    return out

def law(groups,scores,yes,keep):
    out={len(keep-yes):1}
    for edges in groups.values():
        n=len(set(edges)&keep)
        for level in sorted({scores[e] for e in edges},reverse=True):
            group={e for e in edges if scores[e]==level}
            bad=len(group-yes)
            good=len(group)-bad
            k=min(n,len(group))
            factors={-q:comb(bad,q)*comb(good,k-q)
                     for q in range(max(0,k-good),min(bad,k)+1)}
            assert sum(factors.values())==comb(len(group),k)
            if len(group)<=12:
                assert Counter(-len(set(c)-yes) for c in combinations(group,k))==factors
            out=convolve(out,factors)
            n-=k
            if not n: break
        assert n==0
    return out

def bounds(laws):
    minimum=sum(Fraction(min(p),n) for p,n in laws)
    maximum=sum(Fraction(max(p),n) for p,n in laws)
    expected=sum(Fraction(sum(i*m for i,m in p.items()),sum(p.values())*n) for p,n in laws)
    if maximum<=0: lo=hi=0
    else:
        def tail(up):
            dist={0:1}
            for p,n in laws:
                dist=convolve(dist,{(i*100000+(n-1)*up)//n:m for i,m in p.items()})
            return sum(m for i,m in dist.items() if i>0)/sum(dist.values())
        lo,hi=tail(0),tail(1)
    return dict(n=len(laws),minimum=float(minimum/len(laws)),maximum=float(maximum/len(laws)),
                expected=float(expected/len(laws)),positive=[lo,hi])

def main():
    start=time.monotonic()
    report=read(OUT/'primary.json')
    tally=Counter()
    laws=defaultdict(list)
    witness={}
    metrics=defaultdict(list)
    gains=[[],[]]
    for ii,(rec,text,w,t) in enumerate(packets()):
        master=rec['master']
        row=report['data'][rec['arm']][ii//2]
        cov=sweep(rec['raw'])
        scores={tuple(r[1:5]):r[5] for r in rec['rows']}
        assert len(rec['rows'])==len(scores) and scores.keys()==cov.keys()
        forced=closure(w)
        yes={e for e in scores if text[e[0]][e[1]]==text[e[2]][e[3]]}
        assert Counter(forced(e) or ('chance' if e in yes else 'false') for e in scores)=={
            k:v for k,v in row['counts'].items() if '/' not in k}
        groups=defaultdict(list)
        exact=defaultdict(list)
        for e,(width,depth) in cov.items():
            st=(0 if width<30 else 2 if width<35 else 4)+int(depth>3)
            groups[st].append(e)
            exact[width,depth].append(e)
        d={tuple(r[1:5]) for r in rec['rows'] if r[6]}
        p={tuple(r[1:5]) for r in rec['rows'] if r[7]}
        for st,edges in groups.items():
            r=sorted(edges)
            rng(rec['arm']+'/'+str(st),master).shuffle(r)
            rank=sorted(r,key=lambda e:-scores[e])
            assert rank==[tuple(v[1:5]) for v in rec['rows'] if v[0]==st]
            assert set(rank[:len(d.intersection(edges))])==p.intersection(edges)
        a,b,n=replay_auc(groups,scores,yes)
        assert n==row['pairs'] and (not n or abs(a-row['auc'])<1e-14)
        if not w: continue
        gain=(len(p&yes)-len(d&yes))/len(d)
        assert gain==row['gain']
        gains[(master-BASE)%2].append(gain)
        l=row['lang']
        for k,v in [('equal',b),('variable',a if row['var'] else None),
                    ('exact',replay_auc(exact,scores,yes)[0]),
                    ('membership',replay_auc(groups,scores,s.ties(w))[0])]:
            if v!=None: metrics[k+'/'+l].append(v)
        examples={}
        triangles(scores,text,tally,examples)
        for k,v in examples.items(): witness.setdefault(k,[master,*v])
        c=circular(text,s.key(master+100000*t))
        final=full(c,rec['raw'])
        assert final<=d
        for key,g,base in [('primary',groups,d),('global',{0:scores},d),('full',groups,final)]:
            p_law=law(g,scores,yes,base)
            if key=='primary': assert len(p&yes)-len(d&yes) in p_law
            laws[key].append((p_law,len(base)))
    r=rng('primary','bootstrap')
    values=[]
    for i in range(1999):
        ix=[[int(r.random()*24) for _ in range(24)] for j in range(2)]
        values.append(sum(sum(gains[j][k] for k in ix[j]) for j in range(2))/48)
    assert [sorted(values)[i] for i in (49,1949)]==report['summary']['ci']
    out=dict(checked=ii+1,tally=tally,examples=witness,tie_laws={k:bounds(v) for k,v in laws.items()},
             sensitivity={k:[len(v),mean(v)] for k,v in metrics.items()},seconds=time.monotonic()-start)
    save(OUT/'audit.json',out)
    print(out)
if __name__=='__main__': main()
