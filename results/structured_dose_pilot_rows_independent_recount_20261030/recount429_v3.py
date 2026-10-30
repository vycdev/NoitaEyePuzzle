#!/usr/bin/env python3
"""Independent step 429 development reducers; no producer imports."""
import collections, itertools, json, statistics

AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
LIMITS=(18,13,4,69,119,25)
NAMES=('passages','extras','max_offsets','closures','noncommuting','triangle_agreements')
BINS=((0,4),(4,8),(8,16),(16,32),(32,64))

def lag_a(bodies):
    hit=[0]*64; opp=[0]*64
    for a,b in itertools.combinations(bodies,2):
        n=min(len(a),len(b)); p=0
        while p<n and a[p]==b[p]: p+=1
        if p==0 or p==n: continue
        for lag in range(1,min(65,n-p)):
            opp[lag-1]+=1; hit[lag-1]+=int(a[p+lag]==b[p+lag])
    return hit,opp

def lag_b(bodies):
    hits=[0]*64; opportunities=[0]*64
    pairs=[]
    for i in range(len(bodies)):
        for j in range(i+1,len(bodies)):
            a,b=bodies[i],bodies[j]
            mismatch=next((k for k,(x,y) in enumerate(zip(a,b)) if x!=y),None)
            if mismatch is not None and mismatch>0: pairs.append((a,b,mismatch))
    for n in range(1,65):
        for a,b,p in pairs:
            if p+n<len(a) and p+n<len(b):
                opportunities[n-1]+=1
                if a[p+n]==b[p+n]:hits[n-1]+=1
    return hits,opportunities

def ae(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in AE

def graph(S,H):
    adj=collections.defaultdict(list); offsets=collections.defaultdict(set); maps=[]
    for n,h in enumerate(H):
        i,j=h['i'],h['j']; a,b=h['start'],h['end']; c,d=h['other_start'],h['other_end']; delta=h['offset']
        assert i<j and 0<=a<b<=len(S[i]) and 0<=c<d<=len(S[j]) and b-a==d-c==h['length'] and c-a==delta
        pairs=list(zip(S[i][a:b],S[j][c:d])); f=dict(pairs); rev=dict((y,x) for x,y in pairs)
        assert len(f)==len(rev) and all(f[x]==y and rev[y]==x for x,y in pairs)
        assert dict(h['arrows'])==f and len(h['arrows'])==len(f)
        maps.append(f);offsets[i,j].add(delta)
        adj[i].append((j,a,b,delta,f,2*n)); adj[j].append((i,c,d,-delta,rev,2*n+1))
    return adj,offsets,maps

def structure(S,H,cap=20000000,goal=69):
    adj,offsets,maps=graph(S,H)
    nc=0
    for x in range(len(H)):
        for y in range(x):
            if ae(H[x]) and ae(H[y]):continue
            f,g=maps[x],maps[y]
            for v in f.keys() & g.keys():
                if g[v] in f and f[v] in g and f[g[v]]!=g[f[v]]:nc+=1
    best=bad=0
    # One ordered body triple per unordered triple, every directed edge choice.
    for a,b,c in itertools.combinations(range(len(S)),3):
        for e in adj[a]:
            if e[0]!=b:continue
            for f in adj[b]:
                if f[0]!=c:continue
                for g in adj[c]:
                    if g[0]!=a or e[3]+f[3]+g[3]:continue
                    lo=max(e[1],f[1]-e[3],g[1]-e[3]-f[3]);hi=min(e[2],f[2]-e[3],g[2]-e[3]-f[3])
                    if lo>=hi:continue
                    agree=fail=0
                    for v in set(S[a][lo:hi]):
                        end=g[4][f[4][e[4][v]]]
                        if end==v:agree+=1
                        else:fail+=1
                    bad+=6*fail
                    if not fail:best=max(best,agree)
    count=nodes=0; capped=False
    def dfs(root,cur,used,shift,lo,hi,first,last,depth):
        nonlocal count,nodes,capped
        nodes+=1
        if nodes>cap:capped=True;return
        for nxt,l,r,d,_,code in adj[cur]:
            if code==(last^1):continue
            left=max(lo,l-shift);right=min(hi,r-shift)
            if left>=right:continue
            if nxt==root:
                if depth+1<=8 and shift+d==0 and first<(code^1):count+=1
            elif depth+1<8 and nxt>root and nxt not in used:
                dfs(root,nxt,used|{nxt},shift+d,left,right,first,code,depth+1)
            if capped or count>=goal:return
    for root in range(len(S)):
        for nxt,l,r,d,_,code in adj[root]:
            if nxt>root:dfs(root,nxt,{root,nxt},d,l,r,code,code,1)
            if capped or count>=goal:break
        if capped or count>=goal:break
    status='UNKNOWN' if capped else 'AT_LEAST' if count>=goal else 'EXACT'
    out=dict(passages=len(H),extras=sum(not ae(h) for h in H),max_offsets=max(map(len,offsets.values()),default=0),closures=count,closure_status=status,noncommuting=nc,triangle_agreements=best,triangle_failures=bad,nodes=nodes)
    return finalize(out)

def finalize(out):
    hits={k:out[k]>=v for k,v in zip(NAMES,LIMITS)}
    hits['closures'] &= out['closure_status']!='UNKNOWN';hits['triangle_agreements'] &= out['triangle_failures']==0
    out.update(hits=hits,joint=all(hits.values()))
    return out

def triangle_geometry(S,H):
    """Enumerate one a<b<c orientation of every edge triple; overlap in ticks."""
    by_pair=collections.defaultdict(list)
    for h in H:by_pair[h['i'],h['j']].append(h)
    triangles=maximum=0
    for a,b,c in itertools.combinations(range(len(S)),3):
        for ab in by_pair[a,b]:
            for bc in by_pair[b,c]:
                for ac in by_pair[a,c]:
                    dab=ab['offset'];dbc=bc['offset'];dac=ac['offset']
                    if dab+dbc!=dac:continue
                    lo=max(ab['start'],bc['start']-dab,ac['start'])
                    hi=min(ab['end'],bc['end']-dab,ac['end'])
                    if lo>=hi:continue
                    triangles+=1;maximum=max(maximum,hi-lo)
    return {'geometric_triangles_unordered':triangles,'geometric_triangles_oriented':6*triangles,'max_triangle_overlap':maximum}

def measure(q):
    s=q['S'];h=q['H'];a=lag_a(s);b=lag_b(s);assert a==b
    hit,opp=a; bins=[sum(hit[x:y]) for x,y in BINS];s2=sum(hit[:32]);o=structure(s,h);o.update(triangle_geometry(s,h))
    o.update(lag_counts=hit,opportunities=opp,counts=bins,S2=s2,E8=sum(hit[:8])/s2 if s2 else None)
    return o

def validate(records, expected_per_language=4):
    arms=['K0']+[f'OR{i}' for i in range(5)]+[f'AP{i}' for i in range(5)]+['R8']
    expected={(a+('_NULL' if n else ''),bool(n),l) for a in arms for n in (0,1) for l in ('en','fi')}
    counts=collections.Counter((q['id'],q['control'],q['language']) for q in records)
    assert set(counts)==expected and all(x==expected_per_language for x in counts.values())
    ids={(q['id'],q['trial'],q['language']) for q in records};assert len(ids)==len(records)
    for arm in arms:
        for lang in ('en','fi'):
            orig={q['trial'] for q in records if q['id']==arm and q['language']==lang}
            null={q['trial'] for q in records if q['id']==arm+'_NULL' and q['language']==lang}
            assert orig==null

def summarize(records):
    rows={}
    for arm in sorted({q['id'] for q in records}):
        g=[q for q in records if q['id']==arm];m=[q['measurement'] for q in g]
        bins=[statistics.median(x['counts'][i] for x in m) for i in range(5)]
        pooled=[sum(x['counts'][i] for x in m) for i in range(5)]
        rows[arm]={'n':len(g),'E8_median':statistics.median(x['E8'] for x in m if x['E8'] is not None) if any(x['E8'] is not None for x in m) else None,'S2_median':statistics.median(x['S2'] for x in m),'triangle_median':statistics.median(x['triangle_agreements'] for x in m),'max_triangle_overlap_median':statistics.median(x['max_triangle_overlap'] for x in m),'floor_hits':{k:sum(x['hits'][k] for x in m) for k in NAMES},'joint':sum(x['joint'] for x in m),'bins_median':bins,'bins_pooled':pooled,'E8_pooled':sum(pooled[:2])/sum(pooled[:4]) if sum(pooled[:4]) else None}
    return rows

def prose(rows):
    return '\n'.join(f"{k}: E8 median {v['E8_median']}; S2 median {v['S2_median']}; triangle median {v['triangle_median']}; max triangle overlap median {v['max_triangle_overlap_median']}; floors {v['floor_hits']}; joint {v['joint']}/{v['n']}; bin medians {v['bins_median']}; pooled {v['bins_pooled']}; pooled E8 {v['E8_pooled']}" for k,v in sorted(rows.items()))+'\n'

def projection_compare(own,producer):
    """Only shared compatible fields; returns coverage and mismatches."""
    exact=('S2','counts','lag_counts','opportunities','passages','extras','max_offsets','noncommuting','triangle_agreements','triangle_failures','geometric_triangles_unordered','geometric_triangles_oriented','max_triangle_overlap','hits','joint')
    coverage=[];differences=[]
    for k in exact:
        if k in producer:
            coverage.append(k)
            if own[k]!=producer[k]:differences.append(k)
    if 'E8' in producer:
        coverage.append('E8');x,y=own['E8'],producer['E8']
        if (x is None)!=(y is None) or (x is not None and abs(x-y)>1e-9):differences.append('E8')
    if 'closures' in producer and 'closure_status' in producer:
        coverage.append('closures/status')
        if own['closure_status']==producer['closure_status']=='EXACT':
            if own['closures']!=producer['closures']:differences.append('closures')
        elif own['closure_status']!='UNKNOWN' and producer['closure_status']!='UNKNOWN':
            if (own['closures']>=69)!=(producer['closures']>=69):differences.append('closures threshold')
        elif own['closure_status']!=producer['closure_status']:differences.append('closure status')
    return coverage,differences
