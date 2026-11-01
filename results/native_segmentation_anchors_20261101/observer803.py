"""Independent literal detector; authored from declared definitions, before code reads."""
import json

NATIVE = (24, 3, 1, 4)
SCALED = (3, 1, 1, 4)

def cuts_for(bodies):
    cuts = []
    for j, b in enumerate(bodies):
        best = 0
        for a in bodies[:j]:
            n = 0
            while n < min(len(a), len(b)) and a[n] == b[n]: n += 1
            best = max(best, n)
        cuts.append(best)
    return cuts

def mapping(a, b, d, s, e):
    f, g = {}, {}
    for p in range(s, e):
        x, y = a[p], b[p+d]
        if (x in f and f[x] != y) or (y in g and g[y] != x): return None
        f[x], g[y] = y, x
    return sorted([x,y] for x,y in f.items())

def qualifies(a,b,d,s,e,threshold):
    length, richness, num, den = threshold
    return e-s >= length and e-s-len(set(a[s:e])) >= richness and den*sum(a[p]==b[p+d] for p in range(s,e)) <= num*(e-s)

def window(i,j,d,s,e,a,b):
    return dict(i=i,j=j,d=d,s=s,e=e,map=mapping(a,b,d,s,e),richness=e-s-len(set(a[s:e])),literal=sum(a[p]==b[p+d] for p in range(s,e)))

def observe(bodies, threshold=NATIVE):
    cuts = cuts_for(bodies)
    out = []
    # Recompute the literal mapping for each attempted extension. No inherited scanner.
    for i,a in enumerate(bodies):
        for j in range(i+1,len(bodies)):
            b = bodies[j]
            for d in range(-len(a)+1,len(b)):
                lo,hi = max(cuts[i],cuts[j]-d,0,-d),min(len(a),len(b)-d)
                left = lo
                for right in range(lo,hi):
                    if mapping(a,b,d,left,right+1) is None:
                        if qualifies(a,b,d,left,right,threshold): out.append(window(i,j,d,left,right,a,b))
                        while mapping(a,b,d,left,right+1) is None: left += 1
                if left < hi and qualifies(a,b,d,left,hi,threshold): out.append(window(i,j,d,left,hi,a,b))
    return sorted(out,key=lambda w:(w['i'],w['j'],w['d'],w['s'],w['e']))

def full_graph(bodies, raw):
    groups = {}
    for w in raw: groups.setdefault((w['i'],w['j'],w['d']),[]).append((w['s'],w['e']))
    unions=[]
    for key,spans in sorted(groups.items()):
        merged=[]
        for s,e in sorted(spans):
            if merged and s < merged[-1][1]: merged[-1][1]=max(e,merged[-1][1])
            else: merged.append([s,e])
        unions.extend([*key,s,e] for s,e in merged)
    edges=sorted({((i,p),(j,p+d)) for i,j,d,s,e in unions for p in range(s,e)})
    adj={}
    for x,y in edges: adj.setdefault(x,set()).add(y);adj.setdefault(y,set()).add(x)
    components=[];seen=set()
    for node in sorted(adj):
        if node in seen: continue
        todo=[node];seen.add(node); comp=[]
        while todo:
            x=todo.pop();comp.append(list(x))
            for y in adj[x]:
                if y not in seen:seen.add(y);todo.append(y)
        components.append(sorted(comp))
    return dict(lengths=list(map(len,bodies)),cuts=cuts_for(bodies),unions=unions,edges=[[list(x),list(y)] for x,y in edges],components=sorted(components))

def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'))

def template():
    # Exactly seven repeated labels; every repeat gap is 24. Unique guards fill the rest.
    a=[];next_label=0; repeats={24:0,25:1,26:2,54:30,84:60,85:61,86:62}
    for p in range(88):
        if p in repeats:a.append(a[repeats[p]])
        else:a.append(next_label);next_label+=1
    b=[(x+41)%83 for x in a]
    changed=b.copy();changed[54]=39
    assert 39 not in b
    return [[a,b],[a,changed]]
