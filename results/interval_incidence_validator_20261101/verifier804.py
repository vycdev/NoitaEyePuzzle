"""Complete diagonal certificate checker; no historical implementation imports.

All scientific position/block maps are dense arrays. Sorted lists and binary
search give deterministic bounds independently of hash-table performance.
"""
from bisect import bisect_left
from common804 import canonical,sha,passing,finalizer

class Reject(ValueError):pass
def require(test,message):
    if not test:raise Reject(message)

def same(a,b):
    return (a is not None and b is not None and a['kind']==b['kind']=='donor'
            and a['donor']==b['donor'] and a['column']==b['column'])

def reconstruct(case):
    require(set(case)=={'bases','books','plan','bodies','provenance'},'case schema')
    bases,books,plan=case['bases'],case['books'],case['plan']
    require(all(isinstance(x,str) and x.isascii() for x in bases+books+case['bodies']),'ASCII strings')
    require(len(bases)==len(case['bodies'])==len(case['provenance']),'body coverage')
    text=[list(b) for b in bases]
    truth=[[dict(kind='residual',value=c) for c in b] for b in bases]
    donors=[]
    for w in plan:
        require(len(w)==6,'write schema')
        i,p,b,q,n,d=w
        require(all(type(v) is int for v in (i,p,b,q,n)) and isinstance(d,str),'write types')
        require(0<=i<len(bases) and 0<=b<len(books) and n>=0 and 0<=q<=q+n<=len(books[b]),'write bounds')
        donors.append((d,b,q,n))
    donors.sort()
    for a,b in zip(donors,donors[1:]):
        require(a[0]!=b[0] or a[1:]==b[1:],'donor interval changed')
    clipped=0
    for serial,(i,p,b,q,n,d) in enumerate(plan):
        for t in range(max(0,p),min(len(text[i]),p+n)):
            u=t-p;clipped+=1
            text[i][t]=books[b][q+u]
            truth[i][t]=dict(kind='donor',donor=d,book=b,at=q+u,column=u,write=serial)
    require([''.join(x) for x in text]==case['bodies'],'literal reconstruction')
    missing=0
    for i,body in enumerate(text):
        require(len(case['provenance'][i])==len(body),'provenance coverage')
        for t in range(len(body)):
            actual=case['provenance'][i][t]
            if actual is None:missing+=1
            else:require(actual==truth[i][t],'stale or incorrect provenance')
    return dict(clipped_writes=clipped,missing_provenance=missing)

def island_key(p,t):
    if p is None:return ('unknown',)
    if p['kind']=='residual':return ('residual',)
    return ('donor',p['donor'],p['book'],p['at']-t,p['column']-t,p['write'])

def islands(case):
    out=[]
    for i,row in enumerate(case['provenance']):
        t=0
        while t<len(row):
            a=t;key=island_key(row[t],t);t+=1
            while t<len(row) and island_key(row[t],t)==key:t+=1
            out.append([i,a,t,list(key)])
    return out

class DSU:
    def __init__(self,n):self.parent=list(range(n));self.size=[1]*n;self.calls=0
    def find(self,a):
        self.calls+=1
        while a!=self.parent[a]:a=self.parent[a]
        return a
    def join(self,a,b):
        a=self.find(a);b=self.find(b)
        if a==b:return
        if self.size[a]<self.size[b]:a,b=b,a
        self.parent[b]=a;self.size[a]+=self.size[b]
    def parts(self):
        groups=[[] for _ in self.parent]
        for a in range(len(self.parent)):groups[self.find(a)].append(a)
        return sorted((g for g in groups if g),key=lambda g:g[0])

def metrics(parts,intervals):
    spans=sorted(intervals);merged=[]
    for i,j,d,a,b in spans:
        if a>=b:continue
        if merged and merged[-1][:3]==[i,j,d] and a<merged[-1][4]:
            merged[-1][4]=max(merged[-1][4],b)
        else:merged.append([i,j,d,a,b])
    sizes=[len(g) for g in parts if len(g)>1]
    return dict(R=sum(sizes),J=len(sizes),M=len(merged),largest=max(sizes,default=0))

def offsets(bodies):
    out=[0]
    for b in bodies:out.append(out[-1]+len(b))
    return out

def numbered_provenance(case):
    # Intern symbolic donor IDs by sorted binary search, not a hash-table
    # assumption or repeated long-string comparisons on every diagonal.
    donors=sorted(w[5] for w in case['plan']);unique=[]
    for d in donors:
        if not unique or unique[-1]!=d:unique.append(d)
    result=[]
    for row in case['provenance']:
        converted=[]
        for p in row:
            if p is None or p['kind']=='residual':converted.append(p)
            else:
                q=dict(p);q['donor']=bisect_left(unique,p['donor']);converted.append(q)
        result.append(converted)
    return result

def graph(case,L,s,runs,forced_runs,context,stats):
    bodies=case['bodies'];prov=numbered_provenance(case);off=offsets(bodies);P=off[-1]
    literal=[];forced=[]
    for i,j,d,a,b in runs:
        literal.extend((off[i]+t,off[j]+t+d,i,t,j,t+d) for t in range(a+s,b))
    for i,j,d,a,b in forced_runs:
        forced.extend((off[i]+t,off[j]+t+d) for t in range(a+s,b))
    literal.sort();forced.sort()
    require(all(x!=y for x,y in zip(forced,forced[1:])),'duplicate forced edge')
    require(all(x[:2]!=y[:2] for x,y in zip(literal,literal[1:])),'duplicate literal edge')
    edges=[];f=0;categories={k:0 for k in 'FCBOU'}
    for u,v,i,p,j,q in literal:
        while f<len(forced) and forced[f]<(u,v):raise Reject('forced edge outside literal graph')
        isf=f<len(forced) and forced[f]==(u,v)
        if isf:f+=1
        x,y=prov[i][p],prov[j][q]
        if x is None or y is None:k='U';require(not isf,'forced unknown')
        elif isf:k='F'
        elif same(x,y):k='C'
        elif (x['kind']==y['kind']=='donor' and x['donor']!=y['donor']
              and (x['book'],x['at'])==(y['book'],y['at'])):k='B'
        else:k='O'
        edges.append([u,v,k]);categories[k]+=1
    require(f==len(forced),'unconsumed forced edge')
    fd,ld=DSU(P),DSU(P)
    for u,v,k in edges:
        ld.join(u,v)
        if k=='F':fd.join(u,v)
    blocks=fd.parts();parts=ld.parts();owner=[None]*P
    for bi,block in enumerate(blocks):
        for p in block:owner[p]=bi
    links=[[u,v,owner[u],owner[v],k] for u,v,k in edges if k!='F']
    inc=DSU(len(blocks))
    for u,v,a,b,k in links:inc.join(a,b)
    weighted=[];expanded=[]
    for group in inc.parts():
        weight=sum(len(blocks[b]) for b in group)
        weighted.append([group,weight])
        expanded.append(sorted(p for b in group for p in blocks[b]))
    require(sorted(expanded)==parts,'contraction identity')
    require(sum(map(len,blocks))==P and all(x is not None for x in owner),'whole position coverage')
    intervals=[[i,j,d,a+s,b] for i,j,d,a,b in runs]
    fintervals=[[i,j,d,a+s,b] for i,j,d,a,b in forced_runs]
    ops=dict(stats,P=P,B=len(bodies),K=len(runs),E=len(edges),V=len(blocks),H=len(links),
             dsu_find_calls=fd.calls+ld.calls+inc.calls)
    return dict(runs=runs,forced_runs=forced_runs,context=context,
                islands=islands(case),edges=edges,blocks=blocks,weights=list(map(len,blocks)),
                links=links,weighted_components=weighted,parts=parts,
                metrics=metrics(parts,intervals),forced_metrics=metrics(blocks,fintervals),
                categories=categories,operations=ops)

def scan(case,L,s):
    require(type(L) is int and L>=1 and type(s) is int and s>=0,'threshold')
    setup=reconstruct(case);bodies=case['bodies'];provenance=numbered_provenance(case);T=L+s
    runs=[];fruns=[];context=[]
    stats=dict(character_comparisons=0,provenance_pairs=0,diagonals=0,donor_segments=0,
               eligible_but_trimmed=0,**setup)
    for i,a in enumerate(bodies):
        for j in range(i+1,len(bodies)):
            b=bodies[j]
            if not a or not b:continue
            for d in range(1-len(a),len(b)):
                if d==0:continue
                lo=max(0,-d);hi=min(len(a),len(b)-d);n=hi-lo
                stats['diagonals']+=1;stats['character_comparisons']+=n
                eq=[a[t]==b[t+d] for t in range(lo,hi)]
                left=[0]*n;right=[0]*n
                t=0
                while t<n:
                    if not eq[t]:t+=1;continue
                    begin=t;t+=1
                    while t<n and eq[t]:t+=1
                    for z in range(begin,t):left[z]=begin;right[z]=t
                    if t-begin>=T:runs.append([i,j,d,lo+begin,lo+t])
                # Every donor segment is maximal in donor ID and affine column.
                t=0
                while t<n:
                    p=lo+t;x=provenance[i][p];y=provenance[j][p+d]
                    stats['provenance_pairs']+=1
                    if not same(x,y):t+=1;continue
                    begin=t;key=(x['donor'],x['column']-p);t+=1
                    while t<n:
                        p=lo+t;x=provenance[i][p];y=provenance[j][p+d]
                        stats['provenance_pairs']+=1
                        if not same(x,y) or (x['donor'],x['column']-p)!=key:break
                        t+=1
                    stats['donor_segments']+=1
                    require(all(eq[begin:t]),'donor contradicts literal bytes')
                    alpha=begin-left[begin];beta=right[t-1]-t
                    eligible=t-begin+alpha+beta>=T
                    retained=max(begin,begin-alpha+s)
                    if eligible and retained<t:
                        context.append([i,j,d,lo+begin,lo+t,alpha,beta,lo+retained,lo+t])
                    elif eligible:stats['eligible_but_trimmed']+=1
                    if t-begin>=T:fruns.append([i,j,d,lo+begin,lo+t])
    return graph(case,L,s,sorted(runs),sorted(fruns),sorted(context),stats)

def build(case,L,s,identity,mode='FULL',subset_runs=None):
    if mode=='FULL':result=scan(case,L,s)
    else:
        require(mode=='SUBSET','mode')
        require(type(L) is int and L>=1 and type(s) is int and s>=0,'threshold')
        reconstruct(case);fruns=[];provenance=numbered_provenance(case)
        chosen=sorted(subset_runs or [])
        for i,j,d,a,b in chosen:
            require(0<=i<j<len(case['bodies']) and d!=0,'subset pair/offset')
            x,y=case['bodies'][i],case['bodies'][j]
            require(0<=a<b<=len(x) and 0<=a+d<b+d<=len(y) and b-a>=L+s,'subset bounds/threshold')
            require(x[a:b]==y[a+d:b+d],'subset literal interval')
            require((a==0 or a+d==0 or x[a-1]!=y[a+d-1]) and
                    (b==len(x) or b+d==len(y) or x[b]!=y[b+d]),'subset maximality')
            p=a
            while p<b:
                aa,bb=provenance[i][p],provenance[j][p+d]
                if not same(aa,bb):p+=1;continue
                begin=p;key=(aa['donor'],aa['column']-p);p+=1
                while p<b:
                    aa,bb=provenance[i][p],provenance[j][p+d]
                    if not same(aa,bb) or (aa['donor'],aa['column']-p)!=key:break
                    p+=1
                if p-begin>=L+s:fruns.append([i,j,d,begin,p])
        result=graph(case,L,s,chosen,sorted(fruns),[],dict(character_comparisons=sum(b-a for i,j,d,a,b in chosen)))
    missing=any(p is None for row in case['provenance'] for p in row)
    state=passing();state['complete']=mode=='FULL' and not missing
    return dict(schema='interval-incidence-v1',id=identity,input_sha256=sha(case),L=L,s=s,
                mode=mode,graph_complete=mode=='FULL',metadata_complete=not missing,
                bound_kind='EXACT_KNOWN_BYTES' if mode=='FULL' else 'LOWER_R_LARGEST_ONLY',
                label=finalizer(state),**result)

def verify(case,cert):
    require(cert.get('schema')=='interval-incidence-v1','certificate schema')
    require(cert.get('input_sha256')==sha(case),'input authentication')
    expected=build(case,cert['L'],cert['s'],cert['id'],cert['mode'],cert.get('runs'))
    require(canonical(expected)==canonical(cert),'certificate does not equal complete reconstruction')
    return expected

def decision(case,cert,state=None):
    state=passing() if state is None else dict(state)
    try:
        checked=verify(case,cert)
        state['complete']=state['complete'] and checked['graph_complete'] and checked['metadata_complete']
    except (ValueError,KeyError,TypeError,IndexError):
        state['controls']=False
    return dict(label=finalizer(state),state=state)
