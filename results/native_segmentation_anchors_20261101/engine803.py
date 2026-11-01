import hashlib,itertools,json
from observer803 import observe,full_graph,cuts_for,canonical,NATIVE

def digest(x):return hashlib.sha256(canonical(x).encode()).hexdigest()

def closures(ws,stop=None,node_limit=None):
    adj={};count=0;nodes=0;status='EXACT'
    for k,w in enumerate(ws):
        i,j,d,s,e=(w[x] for x in ('i','j','d','s','e'))
        adj.setdefault(i,[]).append((j,d,s,e,2*k))
        adj.setdefault(j,[]).append((i,-d,s+d,e+d,2*k+1))
    def dfs(root,at,seen,offset,lo,hi,first,last,depth):
        nonlocal count,nodes,status
        nodes+=1
        if node_limit is not None and nodes>node_limit:status='UNKNOWN';return
        for b,d,s,e,code in adj[at]:
            if code==(last^1):continue
            left,right=max(lo,s-offset),min(hi,e-offset)
            if left>=right:continue
            if b==root:
                if depth+1<=8 and offset+d==0 and first<(code^1):
                    count+=1
                    if stop is not None and count>=stop:status='AT_LEAST';return
            elif depth+1<8 and b>root and b not in seen:
                dfs(root,b,seen|{b},offset+d,left,right,first,code,depth+1)
            if status!='EXACT':return
    for root in sorted(adj):
        for b,d,s,e,code in adj[root]:
            if b>root:dfs(root,b,{root,b},d,s,e,code,code,1)
            if status!='EXACT':return dict(value=count,status=status,nodes=nodes)
    return dict(value=count,status=status,nodes=nodes)

def count(ws,**kwargs):
    z=closures(ws,**kwargs);return {k:z[k] for k in ('value','status')}

def observe_row(bodies,threshold=NATIVE):
    raw=observe(bodies,threshold);g=full_graph(bodies,raw)
    merged=[dict(zip(('i','j','d','s','e'),x)) for x in g['unions']]
    return dict(raw=raw,G=g,G_sha256=digest(g),raw_count=len(raw),merged_count=len(merged),raw_closure=count(raw),merged_closure=count(merged))

def pattern(bodies):
    names={};return [[names.setdefault(x,len(names)) for x in b] for b in bodies]

def pair_payload(pair,threshold=NATIVE):
    sides=[dict(bodies=b,observation=observe_row(b,threshold)) for b in pair]
    a,b=[s['observation'] for s in sides]
    same=a['G']==b['G'];diff=(a['raw_count'],a['raw_closure'])!=(b['raw_count'],b['raw_closure'])
    changed=pattern(pair[0])!=pattern(pair[1])
    legal=all(len(v)<=136 and all(0<=x<=82 for x in v) and all(x!=y for x,y in zip(v,v[1:])) for bodies in pair for v in bodies)
    return dict(threshold=list(threshold),sides=sides,decision=dict(same_full_G=same,raw_difference=diff,equality_pattern_changed=changed,native_legal=legal,accepted=same and diff and changed and legal,independent_information_claim=False))

def render(payload):return 'Synthetic segmentation receipt\n```json\n'+json.dumps(payload,sort_keys=True,indent=2)+'\n```\n'

def finalize_counter(ws,stop=None,node_limit=None):
    result=count(ws,stop=stop,node_limit=node_limit)
    return dict(kind='ALGEBRAIC_GRAPH_ONLY',counter_arguments=dict(stop=stop,node_limit=node_limit),windows=ws,result=result,threshold69=result['status']!='UNKNOWN' and result['value']>=69,independent_information_claim=False)

def validate_counter(payload):
    assert payload['kind']=='ALGEBRAIC_GRAPH_ONLY'
    args=payload['counter_arguments'];expected=count(payload['windows'],**args)
    assert payload['result']==expected
    assert payload['threshold69']==(expected['status']!='UNKNOWN' and expected['value']>=69)
    assert payload['independent_information_claim'] is False
    return True

def guarded_H(bodies,g):
    cuts=cuts_for(bodies);spans=[]
    for i,j,d,s,e in g['unions']:
        lo,hi=max(cuts[i],cuts[j]-d),min(len(bodies[i]),len(bodies[j])-d)
        coords=list(range(s,e))+([s-1] if s>lo else [])+([e] if e<hi else [])
        spans.append(dict(union=[i,j,d,s,e],domain=[lo,hi],pairs=sorted([p,bodies[i][p],bodies[j][p+d]] for p in coords)))
    return dict(G=g,cuts=cuts,spans=spans)

def reconstruct_H(h,threshold):
    result={};length,rich,num,den=threshold
    for span in h['spans']:
        i,j,d,lo,hi=span['union'];domain_lo,domain_hi=span['domain'];pairs={p:(x,y) for p,x,y in span['pairs']}
        def maps(s,e):
            f={};v={}
            for p in range(s,e):
                x,y=pairs[p]
                if (x in f and f[x]!=y) or (y in v and v[y]!=x):return None
                f[x]=y;v[y]=x
            return f
        for s in range(lo,hi):
            for e in range(s+length,hi+1):
                f=maps(s,e)
                if f is None:continue
                if e-s-len(f)<rich or den*sum(pairs[p][0]==pairs[p][1] for p in range(s,e))>num*(e-s):continue
                if s>domain_lo and maps(s-1,e) is not None:continue
                if e<domain_hi and maps(s,e+1) is not None:continue
                w=dict(i=i,j=j,d=d,s=s,e=e,map=sorted([x,y] for x,y in f.items()),richness=e-s-len(f),literal=sum(pairs[p][0]==pairs[p][1] for p in range(s,e)))
                result[i,j,d,s,e]=w
    return [result[k] for k in sorted(result)]
