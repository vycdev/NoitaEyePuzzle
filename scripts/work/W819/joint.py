"""Treat placements as simultaneous equalities, including implied runs.
Every test is necessary only. No action table or letter assignment is solved.
"""
from offsets import *
from itertools import groupby

def diag(v):return v[0],v[2],v[3]-v[1]

def merge(edges,route):
    if route==0:
        parent={}
        def root(x):
            while parent[x]!=x:
                parent[x]=parent[parent[x]]
                x=parent[x]
            return x
        for a,b in edges:
            parent.setdefault(a,a)
            parent.setdefault(b,b)
            x,y=root(a),root(b)
            if x!=y:parent[max(x,y)]=min(x,y)
        groups=defaultdict(list)
        for u in parent:groups[root(u)].append(u)
        return groups,{u:root(u) for u in parent}
    graph=defaultdict(set)
    for a,b in edges:
        graph[a].add(b)
        graph[b].add(a)
    label={}
    parts={}
    for v in graph:
        if v in label:continue
        chunk=set()
        todo=[v]
        while todo:
            w=todo.pop()
            if w not in chunk:
                chunk.add(w)
                todo.extend(graph[w]-chunk)
        low=min(chunk)
        parts[low]=sorted(chunk)
        label.update(dict.fromkeys(chunk,low))
    return parts,label

def blocks(pairs,route):
    if route==0:
        for i,j in pairs:
            if (i-1,j-1) in pairs:continue
            u=i+1
            while (u,u+j-i) in pairs:u+=1
            yield i,j,u-i
    else:
        for d,group in groupby(sorted((j-i,i) for i,j in pairs),lambda r:r[0]):
            for _,seq in groupby(enumerate(group),lambda x:x[1][1]-x[0]):
                v=[i for t,(_,i) in seq]
                yield v[0],v[0]+d,len(v)

def prepare(rows,first):
    cards={}
    ties=set()
    neq=set()
    for p,row in enumerate(rows):
        for a in range(first,len(row)+1):cards[160*p+a]=row[a-1]
    for p,q in PAIRS:
        for a in range(first,min(L[p],L[q])+1):
            u,v=p*160+a,q*160+a
            if cards[u]!=cards[v]:
                neq.add((u,v))
                break
            ties.add((u,v))
    return cards,ties,neq

def decision(context,options,route,width=44):
    cards,eq0,neq0=context
    eq,neq=eq0.copy(),neq0.copy()
    for p,a,q,b,z in options:
        for t in range(width):
            target=neq if t+1==z else eq
            target.add((p*160+a+t,q*160+b+t))
    while True:
        groups,label=merge(eq,route)
        def name(x):return label.get(x,x)
        diff={(name(x),name(y)) for x,y in neq}
        diff|={(y,x) for x,y in diff}
        if any(x==y for x,y in diff):return False
        pairs={e for group in groups.values() for e in combinations(sorted(group),2)}
        segments={}
        extensions=set()
        for a,b,n in blocks(pairs,route):
            x=[cards[i] for i in range(a,a+n)]
            y=[cards[i] for i in range(b,b+n)]
            if route==0:
                if not bij(x,y):return False
            else:
                if any((x[i]==x[j])!=(y[i]==y[j]) for i,j in combinations(range(n),2)):return False
            f=dict(zip(x,y))
            segments[a,b]=(n,f)
            i,j=a+n,b+n
            if i in cards and j in cards and f.get(cards[i])==cards[j]:
                extensions.add((i,j))
        if not extensions:break
        assert extensions.isdisjoint(pairs)
        eq.update(extensions)
    for (a,b),(n,f) in segments.items():
        i,j=a+n,b+n
        if (i+1,j+1) not in segments:continue
        _,g=segments[i+1,j+1]
        hole=cards[i],cards[j]
        if (name(i),name(j)) not in diff:
            full=set(f.items())|set(g.items())|{hole}
            if len(full)==len({x for x,y in full})==len({y for x,y in full}):continue
        if route==0:
            if forbidden(f,g,*hole)>2:return False
        else:
            if gaps.distance(gaps.allowed(f,g,hole,83))>2:return False
    return True

def valid(context,opts):
    a=decision(context,opts,0)
    assert a==decision(context,opts,1)
    return a

def groups(rows,first,opts,make_context=prepare,evaluate=valid):
    ctx=make_context(rows,first)
    usable=[v for v in opts if evaluate(ctx,[v])]
    edges=[set() for _ in usable]
    out={'single':len(usable),'diags':len({diag(v) for v in usable}),'tried':0,'pairs':0,
         'pair_example':None,'triple_example':None,'triangles':0,'distinct':None}
    for i,j in combinations(range(len(usable)),2):
        a,b=usable[i],usable[j]
        if diag(a)==diag(b):continue
        out['tried']+=1
        if evaluate(ctx,[a,b]):
            edges[i].add(j)
            out['pairs']+=1
            if not out['pair_example']:out['pair_example']=[a,b]
    for i,adj in enumerate(edges):
        for j in sorted(adj):
            for k in sorted(adj & edges[j]):
                items=[usable[i],usable[j],usable[k]]
                distinct=len({diag(v)[:2] for v in items})==3
                if out['triple_example'] and not distinct:continue
                out['triangles']+=1
                if evaluate(ctx,items):
                    if not out['triple_example']:out['triple_example']=items
                    if distinct:
                        out['distinct']=items
                        return out
    return out

def controls(evaluator=groups):
    counts=Counter()
    for lang,law in C.CELLS:
        for i in range(24):
            r,tx,key,size=from_key(lang,law,i,'W819-joint')
            p,*rest=r.sample(range(9),4)
            a=r.randrange(50,L[p]-42)
            opts=[]
            for q in rest:
                b=r.randrange(50,L[q]-42)
                while b==a:b=r.randrange(50,L[q]-42)
                x=tx[p][a-1:a+43]
                z=r.randrange(11,35)
                x[z-1]=(x[z-1]+r.randrange(1,size))%size
                tx[q][b-1:b+43]=x
                opts.append([p,a,q,b,z] if p<q else [q,b,p,a,z])
            rows=C.encode(law,key,tx,True)
            s=MENU[i%4]
            assert convert(convert(rows,D,BASE,s),D,BASE,s,True)==rows
            v=evaluator(rows,1,opts)
            assert v['distinct'] and v['pairs']==3
            counts[lang+'-'+law]+=1
    return counts

if __name__=='__main__':
    t=time.perf_counter()
    meta={'controls':controls(),'settings':[]}
    data=json.loads((OUT/'candidates.json').read_text())
    wire=b''.join(map(bytes,I.E))
    print(meta['controls'],flush=True)
    for i,(mode,delay,opts) in enumerate(data['data']):
        if time.perf_counter()-t+data['seconds']>1200:raise TimeoutError()
        rows=bodies(decode(wire,mode,delay))
        narrow=[v for v in opts if min(v[1],v[3])>=50 and (not v[4] or 11<=v[4]<=34)]
        a=groups(rows,mode[1],opts)
        b=groups(rows,mode[1],narrow)
        meta['settings'].append([mode,delay,a,b])
        if i%16==0:print(i,time.perf_counter()-t,flush=True)
    meta['seconds']=time.perf_counter()-t
    save('joint.json',meta)
    for j in (2,3):
        print(j,Counter(k for item in meta['settings'] for k,v in item[j].items() if v))
