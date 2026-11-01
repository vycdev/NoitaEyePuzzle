"""Independent exhaustive literal-window observer and validator.

No verifier imports: position-by-position reverse write reconstruction, sliding
windows, set edge expansion, BFS, and independent weighted incidence rebuilding.
This deliberately pays for overlapping window emissions. Not the fast algorithm.
"""
from collections import defaultdict,deque
from common804 import canonical,sha,passing,finalizer

def reconstruct(case):
    strings=[];tags=[];writes=case['plan'];checks=0;missing=0
    intervals={}
    for i,p,b,q,n,d in writes:
        assert 0<=b<len(case['books']) and 0<=q<=q+n<=len(case['books'][b])
        assert 0<=i<len(case['bases']) and n>=0
        assert d not in intervals or intervals[d]==(b,q,n)
        intervals[d]=(b,q,n)
    for i,base in enumerate(case['bases']):
        chars=[];row=[]
        for p,c in enumerate(base):
            token=dict(kind='residual',value=c)
            for serial in range(len(writes)-1,-1,-1):
                a,start,b,q,n,d=writes[serial];checks+=1
                if a==i and start<=p<start+n:
                    c=case['books'][b][q+p-start]
                    token=dict(kind='donor',donor=d,book=b,at=q+p-start,column=p-start,write=serial)
                    break
            chars.append(c)
            actual=case['provenance'][i][p]
            assert actual is None or actual==token
            row.append(actual)
            missing+=actual is None
        strings.append(''.join(chars));tags.append(row)
    assert strings==case['bodies']
    return strings,tags,dict(reverse_write_checks=checks,missing_provenance=missing)

def components(vertices,edges):
    adj={p:[] for p in vertices}
    for a,b in edges:adj[a].append(b);adj[b].append(a)
    seen=set();parts=[]
    for root in vertices:
        if root in seen:continue
        seen.add(root);todo=deque([root]);part=[]
        while todo:
            u=todo.popleft();part.append(u)
            for v in adj[u]:
                if v not in seen:seen.add(v);todo.append(v)
        parts.append(sorted(part))
    return sorted(parts)

def metrics(parts,intervals):
    groups=defaultdict(list)
    for i,j,d,a,b in intervals:
        if a<b:groups[i,j,d].append((a,b))
    M=0
    for spans in groups.values():
        end=None
        for a,b in sorted(spans):
            if end is None or a>=end:M+=1;end=b
            else:end=max(end,b)
    sizes=[len(x) for x in parts if len(x)>1]
    return dict(R=sum(sizes),J=len(sizes),M=M,largest=max(sizes,default=0))

def recover_runs(starts,T):
    result=[]
    for (i,j,d),points in sorted(starts.items()):
        points=sorted(set(points));z=0
        while z<len(points):
            a=last=points[z];z+=1
            while z<len(points) and points[z]==last+1:last=points[z];z+=1
            result.append([i,j,d,a,last+T])
    return sorted(result)

def same(x,y):
    if x is None or y is None or x['kind']!='donor' or y['kind']!='donor':return False
    return x['donor']==y['donor'] and x['column']==y['column']

def oracle(case,L,s):
    bodies,prov,ops=reconstruct(case);T=L+s
    off=[];P=0
    for b in bodies:off.append(P);P+=len(b)
    literal=set();forced=set();starts=defaultdict(list);fstarts=defaultdict(list)
    comparisons=emissions=windows=0
    for i,a in enumerate(bodies):
        for j in range(i+1,len(bodies)):
            b=bodies[j]
            for p in range(max(0,len(a)-T+1)):
                for q in range(max(0,len(b)-T+1)):
                    if p==q:continue
                    windows+=1;equal=True
                    for t in range(T):
                        comparisons+=1
                        if a[p+t]!=b[q+t]:equal=False;break
                    if not equal:continue
                    starts[i,j,q-p].append(p)
                    for t in range(s,T):
                        literal.add((off[i]+p+t,off[j]+q+t));emissions+=1
                    donor=True;x=prov[i][p]
                    for t in range(T):
                        aa,bb=prov[i][p+t],prov[j][q+t]
                        if not same(aa,bb) or aa['donor']!=x['donor']:
                            donor=False;break
                        if aa['column']!=x['column']+t:donor=False;break
                    if donor:
                        fstarts[i,j,q-p].append(p)
                        for t in range(s,T):forced.add((off[i]+p+t,off[j]+q+t))
    runs=recover_runs(starts,T);fruns=recover_runs(fstarts,T)
    # Adjacent forced windows of distinct donors must not coalesce. Rebuild the
    # maximal same-donor intervals independently by start-pair enumeration.
    fruns=[];contexts=[];context_segments=trimmed=extension_checks=0
    for i,a in enumerate(bodies):
        for j in range(i+1,len(bodies)):
            b=bodies[j]
            for p in range(len(a)):
                for q in range(len(b)):
                    if p==q or not same(prov[i][p],prov[j][q]):continue
                    x=prov[i][p]
                    if p and q and same(prov[i][p-1],prov[j][q-1]):
                        z=prov[i][p-1]
                        if z['donor']==x['donor'] and z['column']+1==x['column']:continue
                    n=0
                    while p+n<len(a) and q+n<len(b):
                        aa,bb=prov[i][p+n],prov[j][q+n]
                        if not same(aa,bb) or aa['donor']!=x['donor'] or aa['column']!=x['column']+n:break
                        assert a[p+n]==b[q+n];n+=1
                    context_segments+=1;left=right=0
                    while p-left>0 and q-left>0:
                        extension_checks+=1
                        if a[p-left-1]!=b[q-left-1]:break
                        left+=1
                    while p+n+right<len(a) and q+n+right<len(b):
                        extension_checks+=1
                        if a[p+n+right]!=b[q+n+right]:break
                        right+=1
                    if n>=T:fruns.append([i,j,q-p,p,p+n])
                    if n+left+right>=T:
                        start=max(p,p-left+s)
                        if start<p+n:contexts.append([i,j,q-p,p,p+n,left,right,start,p+n])
                        else:trimmed+=1
    # Window forced edges and maximal donor-interval expansion must agree.
    exactf=set()
    for i,j,d,a,b in fruns:
        exactf.update((off[i]+p,off[j]+p+d) for p in range(a+s,b))
    assert exactf==forced and forced<=literal
    blocks=components(range(P),forced);parts=components(range(P),literal)
    owner={p:i for i,block in enumerate(blocks) for p in block}
    tags=[p for row in prov for p in row];edges=[];counts={k:0 for k in 'FCBOU'}
    for u,v in sorted(literal):
        x,y=tags[u],tags[v]
        if x is None or y is None:k='U'
        elif (u,v) in forced:k='F'
        elif same(x,y):k='C'
        elif (x['kind']==y['kind']=='donor' and x['donor']!=y['donor']
              and x['book']==y['book'] and x['at']==y['at']):k='B'
        else:k='O'
        edges.append([u,v,k]);counts[k]+=1
    links=[[u,v,owner[u],owner[v],k] for u,v,k in edges if k!='F']
    blockparts=components(range(len(blocks)),[(a,b) for u,v,a,b,k in links])
    weighted=[[g,sum(len(blocks[x]) for x in g)] for g in blockparts]
    assert sorted(sorted(p for x in g for p in blocks[x]) for g in blockparts)==parts
    islands=[]
    for i,row in enumerate(prov):
        def key(t):
            x=row[t]
            if x is None:return ['unknown']
            if x['kind']=='residual':return ['residual']
            return ['donor',x['donor'],x['book'],x['at']-t,x['column']-t,x['write']]
        for t in range(len(row)):
            k=key(t)
            if islands and islands[-1][0]==i and islands[-1][2]==t and islands[-1][3]==k:islands[-1][2]+=1
            else:islands.append([i,t,t+1,k])
    intervals=[[i,j,d,a+s,b] for i,j,d,a,b in runs]
    fintervals=[[i,j,d,a+s,b] for i,j,d,a,b in fruns]
    return dict(runs=runs,forced_runs=sorted(fruns),context=sorted(contexts),islands=islands,
                edges=edges,blocks=blocks,weights=list(map(len,blocks)),links=links,
                weighted_components=weighted,parts=parts,categories=counts,
                metrics=metrics(parts,intervals),forced_metrics=metrics(blocks,fintervals),
                reference_operations=dict(ops,window_character_comparisons=comparisons,windows=windows,
                    window_edge_emissions=emissions,extension_character_comparisons=extension_checks,
                    donor_segments=context_segments,eligible_but_trimmed=trimmed))

def validate(case,cert):
    assert cert['mode']=='FULL' and cert['input_sha256']==sha(case)
    truth=oracle(case,cert['L'],cert['s'])
    for k,v in truth.items():
        if k!='reference_operations':assert canonical(v)==canonical(cert[k]),'independent '+k
    missing=truth['reference_operations']['missing_provenance']>0
    st=passing();st['complete']=not missing
    assert cert['label']==finalizer(st) and cert['graph_complete'] and cert['metadata_complete']==(not missing)
    return truth['reference_operations']

def masked_bounds(case,L,s):
    # Independent unknown positions; no provenance completion is inferred.
    T=L+s;lower=set();upper=set();off=[];P=0;checks=0
    for b in case['bodies']:off.append(P);P+=len(b)
    for i,a in enumerate(case['bodies']):
        for j in range(i+1,len(case['bodies'])):
            b=case['bodies'][j]
            for p in range(max(0,len(a)-T+1)):
                for q in range(max(0,len(b)-T+1)):
                    if p==q:continue
                    known=True;feasible=True
                    for t in range(T):
                        checks+=1
                        x=case['provenance'][i][p+t];y=case['provenance'][j][q+t]
                        if x is None or y is None:known=False
                        elif a[p+t]!=b[q+t]:feasible=False;break
                    if feasible:
                        for t in range(s,T):
                            edge=(off[i]+p+t,off[j]+q+t);upper.add(edge)
                            if known:lower.add(edge)
    result={}
    for name,edges in [('lower',lower),('upper',upper)]:
        parts=components(range(P),edges)
        result[name]=dict(R=sum(len(g) for g in parts if len(g)>1),largest=max((len(g) for g in parts if len(g)>1),default=0),edges=len(edges))
    result['window_equality_checks']=checks;result['monotone_claims']=['R','largest']
    return result
