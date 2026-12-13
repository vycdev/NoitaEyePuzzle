from screen import *
from itertools import combinations
from functools import reduce
from operator import or_
from bisect import bisect_left,bisect_right

def graph(p):
    flips=[]
    contact=defaultdict(list)
    for j,(v,rs) in enumerate(zip(p,runs)):
        for l,h in rs:
            if l+1==h:continue
            assert clean(v[:l]+v[l:h][::-1]+v[h:]) and v[l:h]!=v[l:h][::-1]
            f=len(flips)
            flips.append([j,l,h])
            for i in range(l,h-1):
                a,b=v[i:i+2]
                contact[a,b].append((j,f,0))
                contact[b,a].append((j,f,1))
    return flips,contact

def compute(p):
    flips,adj=graph(p)
    n=2**len(flips)
    # Parallel counters. Each byte represents one orbit state.
    unit=int.from_bytes(b'\1'*n,'little')
    words=[int.from_bytes((b'\0'*(1<<j)+b'\1'*(1<<j))*(n>>(j+1)),'little') for j in range(len(flips))]
    def req(f,s):return words[f] if s else unit^words[f]
    counts=[0]*10
    u=[0]*10
    sites=[0]*10
    cyclic=[0]*10
    mult=[Counter() for _ in range(10)]
    needs=[Counter() for _ in range(10)]
    # For every assignment build its entire event, then take unions.
    for a,b,c in combinations(range(83),3):
        edges=[(a,b),(b,c),(c,a)]
        if any(e not in adj for e in edges):continue
        rows=[adj[e] for e in edges]
        assignments=[]
        for t in product(*rows):
            js,fs,ss=zip(*t)
            if len(set(js))==3:
                assignments.append((js,ss,reduce(int.__and__,[req(f,s) for f,s in zip(fs,ss)])))
        for d in range(-1,9):
            use=[(ss,v) for js,ss,v in assignments if d not in js]
            k=d+1
            if use:
                u[k]+=1
                sites[k]+=len(use)
                q=sum(len(set(s))==1 for s,v in use)
                cyclic[k]+=q
                mult[k][len(use),q]+=1
                mask=reduce(or_,[v for s,v in use])
                counts[k]+=mask+int.from_bytes(mask.to_bytes(n,'little')[::-1],'little')
            for sign in [0,1]:
                opts=[{j for j,f,s in row if j!=d and s==sign} for row in rows]
                if all(opts):
                    nums=[len(set(t)) for t in product(*opts)]
                    needs[k][min(nums),max(nums)]+=1
    assert max(u)*2<256
    arrays=[v.to_bytes(n,'little') for v in counts]
    for k,data in enumerate(arrays):
        assert data==data[::-1] and data[0]==sum(v for (i,j),v in needs[k].items() if j==3)
    return arrays,flips,u,sites,cyclic,mult,needs

def replay_local(p,flips):
    # Independent by-rank adjacency. Compute each condition on all local
    # run settings, then extend the indicator to unused binary coordinates.
    n=2**len(flips)
    adj=[{} for _ in range(83)]
    for f,(j,l,h) in enumerate(flips):
        v=p[j]
        for x,y in zip(v[l:h-1],v[l+1:h]):
            adj[x].setdefault(y,set()).add((f,0))
            adj[y].setdefault(x,set()).add((f,1))
    totals=[0]*10
    for x,row in enumerate(adj):
        for y in row:
            if y<=x:continue
            for z in adj[y].keys() & row.keys():
                if z<=x:continue
                sides=[row[y],adj[y][z],adj[z][x]]
                keys=sorted({f for side in sides for f,s in side})
                bitmap=[bytearray(1<<len(keys)) for _ in range(10)]
                for b in range(1<<len(keys)):
                    m=[reduce(or_,(1<<flips[f][0] for f,s in side if b>>keys.index(f)&1==s),0) for side in sides]
                    if not hall(*m):continue
                    bitmap[0][b]=1
                    for j in range(9):bitmap[j+1][b]=hall(*(a&~(1<<j) for a in m))
                def expand(v):
                    for j in range(len(flips)):
                        if j not in keys:
                            w=1<<j
                            v=b''.join(v[i:i+w]*2 for i in range(0,len(v),w))
                    assert len(v)==n
                    return int.from_bytes(v,'little')
                cache={bytes(v) for v in bitmap}
                cached={w:expand(w) for w in cache if any(w)}
                for i,v in enumerate(bitmap):totals[i]+=cached.get(bytes(v),0)
    return [v.to_bytes(n,'little') for v in totals]

def run():
    st=time.perf_counter()
    p=load()
    arrays,flips,u,sites,cyclic,mult,needs=compute(p)
    assert arrays==replay_local(p,flips)
    orb=json.loads((out/'orbit.json').read_text())
    assert flips==orb['flips']
    assert Counter(arrays[0])==sum((Counter({a:c}) for (a,b),c in orb['distribution']),Counter())
    z={}
    n=len(arrays[0])
    ranks=[]
    for i,(label,v) in enumerate(zip(['full']+names,arrays)):
        freq=Counter(v)
        tail={a:(sum(c for b,c in freq.items() if b<=a),sum(c for b,c in freq.items() if b>=a)) for a in freq}
        ranks.append([min(tail[a]) for a in v])
        row=z[label]=dict(T=v[0],U=u[i],mean=sum(v)/n,range=[min(v),max(v)],tail=tail[v[0]],sites=sites[i],
                          cyclic=cyclic[i],transitive=sites[i]-cyclic[i],hist=sorted(freq.items()),
                          minMaxPanels=sorted(needs[i].items()),multiplicity=sorted(mult[i].items()))
        print(label,v[0],u[i],row['mean'],row['tail'],sites[i],cyclic[i])
    scores=list(map(min,zip(*ranks)))
    z['best']=scores[0]
    z['adjusted']=sum(a<=scores[0] for a in scores)/n
    # Replay union event using direct cutoffs on the ten distributions
    event=bytearray(n)
    for v in arrays:
        w=sorted(v)
        cuts={a for a in set(v) if min(bisect_right(w,a),n-bisect_left(w,a))<=scores[0]}
        for i,a in enumerate(v):
            if a in cuts:event[i]=1
    assert sum(event)/n==z['adjusted']
    z['n']=n
    z['seconds']=time.perf_counter()-st
    print(z['best'],z['adjusted'],z['seconds'])
    (out/'deletions.json').write_text(json.dumps(z)+'\n')

if __name__=='__main__':run()
