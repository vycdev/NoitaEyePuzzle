"""Second construction, T-window observation, DSU and provenance classifier.

No imports from the primary generator, theorem engine or literal observer.
"""
from collections import defaultdict

def rebuild(case):
    bodies=[list(b) for b in case['bases']]
    tags=[[dict(kind='residual',value=c) for c in b] for b in case['bases']]
    for w,op in enumerate(case['plan']):
        i,p,k,a,n,d=op
        for t in range(max(0,p),min(len(bodies[i]),p+n)):
            u=t-p;bodies[i][t]=case['books'][k][a+u]
            tags[i][t]=dict(kind='donor',donor=d,book=k,at=a+u,column=u,write=w)
    assert [''.join(b) for b in bodies]==case['bodies']
    # Intentionally incomplete provenance is a consumer control, not a generator loss.
    for i,row in enumerate(tags):
        for p,tag in enumerate(row):
            if case['provenance'][i][p] is not None:
                assert tag==case['provenance'][i][p]
    return bodies,tags

def reduce_graph(edges,intervals):
    parent={}
    def find(x):
        parent.setdefault(x,x)
        if parent[x]!=x:parent[x]=find(parent[x])
        return parent[x]
    for x,y in edges:parent[find(x)]=find(y)
    parts=defaultdict(list)
    for x in list(parent):parts[find(x)].append(x)
    parts=sorted(sorted(p) for p in parts.values())
    M=0;last=None
    for i,j,d,a,b in sorted(intervals):
        if last is None or (i,j,d)!=last[:3] or a>=last[4]:
            M+=1;last=(i,j,d,a,b)
        else:last=(*last[:4],max(b,last[4]))
    return dict(R=len(parent),J=len(parts),M=M,largest=max(map(len,parts),default=0),parts=parts)

def oracle(case,L,s):
    bodies=case['bodies'];tags=case['provenance'];T=L+s
    edges=set();runset=set();forced=set();fi=set()
    for i in range(len(bodies)):
        for j in range(i+1,len(bodies)):
            a,b=bodies[i],bodies[j]
            for p in range(len(a)-T+1):
                for q in range(len(b)-T+1):
                    if p==q:continue
                    if a[p:p+T]==b[q:q+T]:
                        edges.update(((i,p+t),(j,q+t)) for t in range(s,T))
                        left=0;right=T
                        while p-left>0 and q-left>0 and a[p-left-1]==b[q-left-1]:left+=1
                        while p+right<len(a) and q+right<len(b) and a[p+right]==b[q+right]:right+=1
                        runset.add((i,j,p-left,q-left,right+left))
            # Maximal runs of the SAME donor with affine columns, independently scanned.
            for p in range(len(a)):
                for q in range(len(b)):
                    if p==q:continue
                    x,y=tags[i][p],tags[j][q]
                    if not x or not y or x['kind']!='donor' or y['kind']!='donor':continue
                    if (x['donor'],x['column'])!=(y['donor'],y['column']):continue
                    d=x['donor'];col=x['column']
                    def good(t):
                        if not (0<=p+t<len(a) and 0<=q+t<len(b)):return False
                        u,v=tags[i][p+t],tags[j][q+t]
                        return (u is not None and v is not None and u['kind']==v['kind']=='donor'
                          and u['donor']==v['donor']==d and u['column']==v['column']==col+t)
                    if good(-1):continue
                    n=1
                    while good(n):n+=1
                    if n>=T:
                        fi.add((i,j,q-p,p+s,p+n))
                        forced.update(((i,p+t),(j,q+t)) for t in range(s,n))
    intervals=[(i,j,q-p,p+s,p+n) for i,j,p,q,n in runset]
    categories={k:set() for k in ('F','C','B','O','U')}
    for e in edges:
        (i,p),(j,q)=e;x,y=tags[i][p],tags[j][q]
        if x is None or y is None:k='U'
        elif e in forced:k='F'
        elif (x['kind']==y['kind']=='donor' and
              (x['donor'],x['column'])==(y['donor'],y['column'])):k='C'
        elif (x['kind']==y['kind']=='donor' and x['donor']!=y['donor'] and
              x['book']==y['book'] and x['at']==y['at']):k='B'
        else:k='O'
        categories[k].add(e)
    return dict(edges=edges,forced=forced,categories=categories,runs=sorted(runset),
                literal=reduce_graph(edges,intervals),forced_metrics=reduce_graph(forced,fi))

def compare(case,L,s,observed,result):
    rebuild(case)
    truth=oracle(case,L,s)
    assert truth['edges']==set(observed['edges'])==result['edges']
    assert truth['runs']==observed['runs']==result['runs']
    for key in ('forced','categories'):assert truth[key]==result[key]
    for key in ('R','J','M','largest','parts'):
        assert observed[key]==truth['literal'][key]==result['literal'][key],key
        assert truth['forced_metrics'][key]==result['forced_metrics'][key],key
    return truth

def validate_row(row,truth,expected_label):
    assert row['label']==expected_label
    for k in ('R','J','M','largest'):assert row[k]==truth['literal'][k],k
