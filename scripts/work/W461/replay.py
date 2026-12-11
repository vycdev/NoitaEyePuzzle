"""Independent endpoint arbitration on lists of position pairs and explicit chart components."""
from collections import defaultdict
from itertools import product

def maps(row, c):
    return [(c[i][s],c[j][t]) for i,s,j,t in row]

def direct(rows,c):
    groups=defaultdict(set)
    for row in rows:
        for i,s,j,t in row:
            groups[i,j,t-s].add((i,s,j,t))
    for label,es in sorted(groups.items()):
        ordered=sorted(es)
        g=maps(ordered,c)
        for k,(x,y) in enumerate(g):
            for axis in (0,1):
                for h in range(k):
                    if g[h][axis]==g[k][axis] and g[h]!=g[k]:
                        return dict(alignment=label,pairs=len(es),
                                    conflict_left_clocks=[ordered[h][1],ordered[k][1]])

def chart(rows,c,forks):
    # Explicit vertex -> shared dictionary, with forest links for the unique evidence path.
    components={}
    links=defaultdict(list)
    def state(i,t):
        return min([i]+[a for a,b,n in forks if b==i and t<=n]),t
    coords=[]
    for row in rows:
        i,s,j,t=row[0]
        coords.append([(state(i,s+h),state(j,t+h)) for h in range(len(row)+1)])
    def trail(a,b):
        seen={a}
        stack=[(a,[])]
        while stack:
            v,path=stack.pop()
            if v==b: return path
            for z,detail in links[v]:
                if z not in seen:
                    seen.add(z)
                    stack.append((z,path+[(v,z,detail)]))
        raise AssertionError
    todo=[]
    known=[]
    for h,row in enumerate(rows):
        arrows=maps(row,c)
        known.append(set(arrows))
        for pair in dict.fromkeys(arrows):
            todo.append((h,pair,arrows.index(pair)))
    while todo:
        for h,(x,y),evidence in todo:
            for k,(a,b) in enumerate(coords[h]):
                u,v=(*a,x),(*b,y)
                l=components.setdefault(u,{a:u})
                r=components.setdefault(v,{b:v})
                if l is r: continue
                reason=(h+1,evidence,k)
                links[u].append((v,reason))
                links[v].append((u,reason))
                if len(l)<len(r): l,r=r,l
                collision=sorted(k for k in r if k in l)
                if collision:
                    z=collision[0]
                    return trail(l[z],r[z])
                for s,node in r.items():
                    components[node]=l
                    l[s]=node
        todo=[]
        # Index available labels by state instead of looking up all 83.
        labels=defaultdict(list)
        for i,t,g in sorted(components):
            labels[i,t].append(g)
        for h,positions in enumerate(coords):
            for k,(a,b) in enumerate(positions):
                if a==b: continue
                for x in labels[a]:
                    u=(*a,x)
                    v=components[u].get(b)
                    if v and (x,v[-1]) not in known[h]:
                        known[h].add((x,v[-1]))
                        todo.append((h,(x,v[-1]),(k,trail(u,v))))

def adjudicate(ws,c,forks,step,out):
    rows=[[(i,s+k,j,t+k) for k in range(n)] for i,s,j,t,n in ws]
    clash=direct(rows,c)
    options=[]
    if clash:
        assert step['kind']=='same-alignment injectivity' and clash==step['conflict']
        i,j,d=clash['alignment']
        for k in clash['conflict_left_clocks'][::-1]:
            e=(i,k,j,k+d)
            cuts=[]
            for h,row in enumerate(rows):
                if e in row:
                    pos=row.index(e)
                    cuts.append([(h,r) for r in (row[:pos],row[pos+1:]) if r])
            options.extend(dict(v) for v in product(*cuts))
    else:
        path=chart(rows,c,forks)
        if not path:
            assert step is None and ws==out
            return
        assert step['kind']=='composed chart injectivity' and step['proof']==path
        def add(chain):
            for _,_,(number,why,k) in chain:
                h=number-1
                row=rows[h]
                spans=[row[:max(0,k-1)],row[k+1:]]
                if type(why)==int:
                    g=maps(row,c)
                    pos=[p for p,x in enumerate(g) if x==g[why]]
                    spans.extend([row[:min(pos)],row[1+max(pos):]])
                else:
                    add(why[1])
                options.extend({h:r} for r in spans if r)
        add(path)
    winner=None
    for changes in options:
        trial=[changes.get(h,r) for h,r in enumerate(rows)]
        score=(len(set(sum(trial,[]))),sum(map(len,trial)))
        if winner is None or score>winner[0]:
            winner=(score,trial)
    best=winner[1]
    assert [[*r[0],len(r)] for r in best]==out
    assert sorted(set(sum(rows,[]))-set(sum(best,[])))==step['lost_unique_pairs']
    assert step['removed_occurrences']==[dict(window=i+1,pairs=sorted(set(a)-set(b)))
        for i,(a,b) in enumerate(zip(rows,best)) if a!=b]
