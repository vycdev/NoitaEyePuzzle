"""Step652 independent graph, floor, anatomy and descriptive report definitions.

No producer graph/floor reducer is imported. All labels 0..82 are retained.
"""
import collections as C
import itertools as I
import json
import statistics as T

ANCHORS={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
AXES=('A','B','F')
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def window(h):
    i,j,a,b,n=(h[k] for k in ('i','j','start','other_start','length'))
    return (i,j,a,b,n) if i<j else (j,i,b,a,n)
def apart(u,v):
    for body in set(u[:2]) & set(v[:2]):
        a=u[2+u[:2].index(body)];b=v[2+v[:2].index(body)]
        if max(a,b)<min(a+u[4],b+v[4]):return False
    return True
def uf(edges):
    p=list(range(83))
    def root(x):
        while p[x]!=x:x=p[x]
        return x
    for a,b in edges:p[root(a)]=root(b)
    groups=C.defaultdict(list)
    for x in range(83):groups[root(x)].append(x)
    return sorted(groups.values())
def bfs(edges,drop_isolates=False):
    adj=[set() for _ in range(83)]
    for x,y in edges:adj[x].add(y);adj[y].add(x)
    todo=set(range(83)) if not drop_isolates else {v for e in edges for v in e};groups=[]
    while todo:
        seed=min(todo);todo.remove(seed);q=C.deque([seed]);g=[]
        while q:
            x=q.popleft();g.append(x)
            for y in sorted(adj[x]&todo):todo.remove(y);q.append(y)
        groups.append(sorted(g))
    return sorted(groups)
def graph(H,mutant=None):
    support=C.defaultdict(set)
    for index,h in enumerate(H):
        w=window(h)
        if mutant=='duplicate':w=(*w,index)
        for a,b in h['arrows']:support[tuple(sorted((a,b)))].add(w)
    A=set(support);B=set();F=set()
    for e,ws in support.items():
        if len(ws)>1:B.add(e)
        if any(mutant=='overlap' or apart(x,y) for x,y in I.combinations(ws,2)):F.add(e)
    sets=dict(A=A,B=B,F=F)
    return {k:dict(edges=sorted(map(list,e)),groups=uf(e),component=max(map(len,uf(e)),default=0)) for k,e in sets.items()}
def literal(H):
    # Direct canonical-window pairs, independent of edge support indexing.
    by={}
    for h in H:by.setdefault(window(h),set()).update(tuple(sorted(e)) for e in h['arrows'])
    E=[set(),set(),set()]
    for es in by.values():E[0].update(es)
    for (u,es),(v,fs) in I.combinations(by.items(),2):
        common={e for e in es if e in fs};E[1].update(common)
        legal=True
        for ai in (0,1):
            for bi in (0,1):
                if u[ai]==v[bi] and u[2+ai]<v[2+bi]+v[4] and v[2+bi]<u[2+ai]+u[4]:legal=False
        if legal:E[2].update(common)
    return {k:dict(edges=sorted(map(list,e)),groups=bfs(e),component=max(map(len,bfs(e)),default=0)) for k,e in zip(AXES,E)}
def lcp(a,b):
    return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def floors(S,H,slow=False):
    # Reconstruct directed maps from the actual array slices, never score rows.
    arcs=[];out=C.defaultdict(list);maps=[];extra=[];offsets=C.defaultdict(set)
    for h in H:
        i,j,a,b,n=window(h);f=dict(zip(S[i][a:a+n],S[j][b:b+n]));inv={v:k for k,v in f.items()}
        assert len(f)==len(inv) and sorted(map(list,f.items()))==h['arrows']
        maps.append(f);extra.append((i,j,a,b,n) not in ANCHORS);offsets[i,j].add(b-a)
        for src,dst,start,shift,m in [(i,j,a,b-a,f),(j,i,b,a-b,inv)]:
            e=(src,dst,start,start+n,shift,m,len(arcs));arcs.append(e);out[src].append(e)
    nc=0
    for x,y in I.combinations(range(len(maps)),2):
        if not(extra[x] or extra[y]):continue
        f,g=maps[x],maps[y]
        if slow:
            fg={v:f[g[v]] for v in g if g[v] in f};gf={v:g[f[v]] for v in f if f[v] in g}
            nc+=sum(fg[v]!=gf[v] for v in fg.keys()&gf.keys())
        else:
            for symbol in range(83):
                if symbol in f and symbol in g and g[symbol] in f and f[symbol] in g:nc+=f[g[symbol]]!=g[f[symbol]]
    triangle=conflicts=0
    for e in arcs:
        for f in out[e[1]]:
            if f[1]==e[0]:continue
            for g in out[f[1]]:
                if g[1]!=e[0] or e[4]+f[4]+g[4]:continue
                lo=max(e[2],f[2]-e[4],g[2]-e[4]-f[4]);hi=min(e[3],f[3]-e[4],g[3]-e[4]-f[4])
                symbols=({S[e[0]][t] for t in range(e[2],e[3]) if f[2]<=t+e[4]<f[3] and g[2]<=t+e[4]+f[4]<g[3]} if slow else set(S[e[0]][lo:hi]) if lo<hi else set())
                answers=[]
                for v in symbols:
                    z=v
                    for edge in (e,f,g):z=edge[5][z]
                    answers.append(z==v)
                conflicts+=sum(not x for x in answers)
                if all(answers):triangle=max(triangle,len(symbols))
    found=nodes=0;unknown=False
    if not slow:
        def visit(root,at,seen,shift,lo,hi,first,prev,depth):
            nonlocal found,nodes,unknown
            nodes+=1
            if nodes>20000000:unknown=True;return
            for e in out[at]:
                if e[6]==(prev^1):continue
                low=max(lo,e[2]-shift);high=min(hi,e[3]-shift)
                if low>=high:continue
                if e[1]==root:
                    if depth+1<=8 and shift+e[4]==0 and first<(e[6]^1):found+=1
                elif depth+1<8 and e[1]>root and e[1] not in seen:visit(root,e[1],seen|{e[1]},shift+e[4],low,high,first,e[6],depth+1)
                if unknown or found>=70:return
        for root in range(len(S)):
            for e in out[root]:
                if e[1]>root:visit(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
                if unknown or found>=70:break
            if unknown or found>=70:break
    else:
        # Explicit complete path stack; intersect translated intervals afresh.
        for root in range(len(S)):
            for first in out[root]:
                if first[1]<=root:continue
                stack=[([first],{root,first[1]})]
                while stack and found<70:
                    path,seen=stack.pop();nodes+=1
                    if nodes>20000000:unknown=True;break
                    choices=[]
                    for edge in out[path[-1][1]]:
                        if edge[6]==(path[-1][6]^1):continue
                        pp=path+[edge];shift=0;low=-10**9;high=10**9
                        for e in pp:low=max(low,e[2]-shift);high=min(high,e[3]-shift);shift+=e[4]
                        if low>=high:continue
                        if edge[1]==root:
                            if len(pp)<=8 and shift==0 and first[6]<(edge[6]^1):found+=1
                        elif len(pp)<8 and edge[1]>root and edge[1] not in seen:choices.append((pp,seen|{edge[1]}))
                        if found>=70:break
                    stack.extend(reversed(choices))
                if unknown or found>=70:break
            if unknown or found>=70:break
    z=dict(passages=len(H),extras=sum(extra),noncommuting=nc,triangle_agreements=triangle,triangle_failures=conflicts,closures=min(found,70),closure_status='UNKNOWN' if unknown else 'AT_LEAST' if found>=70 else 'EXACT',max_offsets=max(map(len,offsets.values()),default=0),pair_offsets={f'{i},{j}':sorted(v) for (i,j),v in offsets.items()})
    z['J5']=joint(z);return z
def joint(z):return z['passages']>=18 and z['extras']>=13 and z['closures']>=69 and z['closure_status']!='UNKNOWN' and z['noncommuting']>=119 and z['triangle_agreements']>=25 and z['triangle_failures']==0
def geometry(S,H):
    W=sorted({window(h) for h in H});pairs=list(I.combinations(W,2));shared=[(u,v) for u,v in pairs if set(u[:2])&set(v[:2])]
    openings=[lcp(a,b) for a,b in I.combinations(S,2)]
    return dict(canonical_windows=len(W),duplicate_records=len(H)-len(W),window_lengths=[w[4] for w in W],window_pairs=len(pairs),shared_body_pairs=len(shared),shared_body_overlapping=sum(not apart(u,v) for u,v in shared),disjoint_pairs=sum(apart(u,v) for u,v in pairs),opening_lengths=openings,body_opening_max=[max(lcp(a,b) for j,b in enumerate(S) if i!=j) for i,a in enumerate(S)])
def measure(q,study):
    base={k:q[k] for k in ('id','trial','language','book','source_hash','control') if k in q};base['study']=study
    if q.get('FAIL'):return base|dict(status='FAIL',reason=q['FAIL'])
    S=q['S'];H=q['H'];assert len(S)==9 and list(map(len,S))==[98,102,117,101,136,123,118,119,113]
    g=graph(H);f=floors(S,H)
    return base|dict(status='OK',**{t:g[t]['component'] for t in AXES},graphs=g,floors=f,geometry=geometry(S,H))
def distribution(a):
    return dict(n=len(a),histogram=dict(sorted(C.Counter(a).items())),min=min(a) if a else None,median=T.median(a) if a else None,mean=T.mean(a) if a else None,max=max(a) if a else None)
def summary(rows):
    ok=[r for r in rows if r['status']=='OK']
    return dict(denominator=len(rows),valid=len(ok),missing=sum(r['status']=='MISSING' for r in rows),FAIL=sum(r['status']=='FAIL' for r in rows),J5=sum(r['floors']['J5'] for r in ok),F_le3=sum(r['F']<=3 for r in ok),B_le47=sum(r['B']<=47 for r in ok),posthoc_intersection=sum(r['A']>=81 and r['B']<=47 and r['F']<=3 for r in ok),**{t:distribution([r[t] for r in ok]) for t in AXES},published_coordinates={t:dict(below=sum(r[t]<v for r in ok),equal=sum(r[t]==v for r in ok),above=sum(r[t]>v for r in ok)) for t,v in zip(AXES,(81,47,3))})
def anatomy(rows):
    ok=[r for r in rows if r['status']=='OK'];out={}
    for name,rr in [('full',ok),('low_F',[r for r in ok if r['F']<=3])]:
        out[name]=dict(n=len(rr),books=dict(C.Counter(str(r['book']['id']) for r in rr)),passages=distribution([r['floors']['passages'] for r in rr]),**{k:distribution([r['geometry'][k] for r in rr]) for k in ('canonical_windows','duplicate_records','window_pairs','shared_body_pairs','shared_body_overlapping','disjoint_pairs')},opening_lengths=distribution([x for r in rr for x in r['geometry']['opening_lengths']]),body_opening_max=distribution([x for r in rr for x in r['geometry']['body_opening_max']]),window_lengths=distribution([x for r in rr for x in r['geometry']['window_lengths']]))
    return out
def tables(rows,design):
    out={}
    for study,d in design.items():
        out[study]={}
        for arm in d['arms']:
            rr=[r for r in rows if r['study']==study and r['id']==arm];valid=[r for r in rr if r['status']=='OK']
            def strata(zz):return dict(ALL=summary(zz),J5=summary([r for r in zz if r['status']=='OK' and r['floors']['J5']]))
            out[study][arm]=dict(ALL=summary(rr),J5=summary([r for r in valid if r['floors']['J5']]),language={l:strata([r for r in rr if r['language']==l]) for l in ('en','fi')},book={str(b):strata([r for r in rr if r.get('book',{}).get('id')==b]) for b in d['books']},anatomy=anatomy(rr))
    return out
def bootstrap(rows,design,reps=2000):
    import numpy as np
    out={};rng=np.random.default_rng(652000001)
    for study,d in design.items():
        out[study]={};by={(r['trial'],r['id']):r for r in rows if r['study']==study};base=d['arms'][0]
        for arm in d['arms'][1:]:
            block=[t for t in d['trials'] if all((t,a) in by and by[t,a]['status']=='OK' for a in (base,arm))];groups=C.defaultdict(list)
            for t in block:groups[(by[t,base]['language'],by[t,base]['book']['id'])].append(t)
            record={}
            for joint_only in (False,True):
                fields={}
                for metric in ('A','B','F','F_le3','B_le47','posthoc_intersection','J5'):
                    def value(r):
                        if metric in AXES:return r[metric]
                        if metric=='J5':return r['floors']['J5']
                        return r['F']<=3 if metric=='F_le3' else r['B']<=47 if metric=='B_le47' else r['A']>=81 and r['B']<=47 and r['F']<=3
                    samples=[];nums=[0.,0.];dens=[0,0];bootnums=np.zeros((reps,2));bootdens=np.zeros((reps,2))
                    for ts in groups.values():
                        idx=rng.integers(0,len(ts),size=(reps,len(ts)))
                        for j,a in enumerate((base,arm)):
                            use=np.array([not joint_only or by[t,a]['floors']['J5'] for t in ts]);vals=np.array([value(by[t,a]) for t in ts],float)*use
                            nums[j]+=float(vals.sum());dens[j]+=int(use.sum());bootnums[:,j]+=vals[idx].sum(axis=1);bootdens[:,j]+=use[idx].sum(axis=1)
                    good=(bootdens>0).all(axis=1);diff=bootnums[good,1]/bootdens[good,1]-bootnums[good,0]/bootdens[good,0]
                    fields[metric]=dict(arm_minus_base=nums[1]/dens[1]-nums[0]/dens[0] if all(dens) else None,denominators=dens,interval95=np.quantile(diff,[.025,.975]).tolist() if len(diff) else None,undefined_bootstraps=reps-len(diff))
                record['J5' if joint_only else 'ALL']=fields
            out[study][arm+' minus '+base]=dict(blocks=len(block),missing_blocks=len(d['trials'])-len(block),fixed_strata={f'{l}/{b}':len(ts) for (l,b),ts in groups.items()},contrasts=record)
    return dict(seed=652000001,repetitions=reps,method='paired whole-block empirical bootstrap independently within each fixed language/book allocation; arm-specific J5 denominators recomputed per resample',studies=out)
def markdown(status,t):
    lines=['# Step652 descriptive lower-tail census','',f'Status: {status}. No unknown readable text was sought.','', '| Study | Arm | Valid / fixed N | F<=3 | B<=47 | J5 N | J5 F<=3 | J5 B<=47 |','|---|---|---:|---:|---:|---:|---:|---:|']
    for s,arms in t.items():
        for a,z in arms.items():
            r=z['ALL'];j=z['J5'];lines.append(f"| {s} | {a} | {r['valid']}/{r['denominator']} | {r['F_le3']} | {r['B_le47']} | {j['valid']} | {j['F_le3']} | {j['B_le47']} |")
    return '\n'.join(lines)+'\n'
def writers(rows,design,dest,status='COMPLETE',reps=2000):
    dest.mkdir(parents=True,exist_ok=False);t=tables(rows,design);b=bootstrap(rows,design,reps)
    for name,obj in [('TABLES.json',t),('BOOTSTRAP.json',b),('STATUS.json',dict(status=status,rows=len(rows)))]:
        (dest/name).write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
    (dest/'TABLE.md').write_text(markdown(status,t));return t,b
