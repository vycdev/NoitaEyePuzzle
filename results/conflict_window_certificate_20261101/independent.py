"""Step814 checker/rebuild. No import of the conflict scanner or historical code."""
import json,hashlib
from itertools import combinations

def canonical(x): return json.dumps(x,sort_keys=True,separators=(',',':'))

def annotation(bodies):
    n=list(map(len,bodies)); cut=[0]*len(n); prefix=[]
    for j in range(len(n)):
        for i in range(j):
            m=[int(bodies[i][p]==bodies[j][p]) for p in range(min(n[i],n[j]))]
            r=next((p for p,v in enumerate(m) if not v),len(m))
            cut[j]=max(cut[j],r); prefix.append([i,j,m])
    prefix.sort(); prev=[]
    for a in bodies:
        prev.append([next((q for q in range(p-1,-1,-1) if a[p]==a[q]),-1) for p in range(len(a))])
    records=[]
    for i in range(len(n)):
        for j in range(len(n)):
            if i==j: continue
            for d in range(-n[i],n[j]+1):
                left=max(0,-d); right=min(n[i],n[j]-d); start=max(left,cut[i],cut[j]-d)
                F={(p,q) for p in range(left,right) for q in range(p+1,right) if bodies[i][p]==bodies[i][q]}
                I={(p,q) for p in range(left,right) for q in range(p+1,right) if bodies[j][p+d]==bodies[j][q+d]}
                differences=[[p,q,'F' if (p,q) in F else 'I'] for p,q in sorted(F^I)]
                records.append(dict(pair=[i,j],d=d,raw=[left,right],domain=[start,right],
                    literals=[int(bodies[i][p]==bodies[j][p+d]) for p in range(left,right)],
                    conflicts=[c for c in differences if c[0]>=start],discarded=[c for c in differences if c[0]<start]))
    return dict(lengths=n,cuts=cut,prefix=prefix,previous=prev,records=records)

def observe(bodies,L,R):
    n=list(map(len,bodies)); cut=[0]*len(n)
    for j,b in enumerate(bodies):
        for a in bodies[:j]:
            r=0
            while r<min(len(a),len(b)) and a[r]==b[r]: r+=1
            cut[j]=max(cut[j],r)
    maximal=[]; retained=[]
    for i,a in enumerate(bodies):
        for j,b in enumerate(bodies):
            if i==j: continue
            for d in range(-len(a),len(b)+1):
                lo=max(0,-d,cut[i],cut[j]-d); hi=min(len(a),len(b)-d)
                for s in range(lo,hi):
                    f={}; inv={}; literal=0
                    for t in range(s+1,hi+1):
                        x=a[t-1]; y=b[t-1+d]
                        if (x in f and f[x]!=y) or (y in inv and inv[y]!=x): break
                        f[x]=y; inv[y]=x; literal+=x==y
                        left=(s==lo or ((a[s-1] in f and f[a[s-1]]!=b[s-1+d]) or
                                               (b[s-1+d] in inv and inv[b[s-1+d]]!=a[s-1])))
                        right=(t==hi or ((a[t] in f and f[a[t]]!=b[t+d]) or
                                              (b[t+d] in inv and inv[b[t+d]]!=a[t])))
                        if left and right:
                            w=[i,j,d,s,t]; maximal.append(w)
                            if t-s>=L and t-s-len(f)>=R and 4*literal<=t-s: retained.append(w)
    maximal.sort(); retained.sort(); raw=[w for w in retained if w[0]<w[1]]
    # Union intervals by connected components of their strict-intersection graph.
    unseen=set(range(len(raw))); unions=[]
    while unseen:
        seed=min(unseen); cluster={seed}; todo=[seed]
        while todo:
            k=todo.pop()
            for h in unseen-cluster:
                a,b=raw[k],raw[h]
                if a[:3]==b[:3] and max(a[3],b[3])<min(a[4],b[4]): cluster.add(h); todo.append(h)
        unseen-=cluster; w=raw[seed]
        unions.append(w[:3]+[min(raw[k][3] for k in cluster),max(raw[k][4] for k in cluster)])
    unions.sort(); edge=set()
    for i,j,d,s,t in raw:
        for p in range(s,t): edge.add(((i,p),(j,p+d)))
    # Set saturation, rather than the primary adjacency traversal.
    components=[]; unseen={v for e in edge for v in e}
    while unseen:
        part={min(unseen)}
        while True:
            expanded=part|{v for e in edge if part.intersection(e) for v in e}
            if expanded==part: break
            part=expanded
        unseen-=part; components.append([list(v) for v in sorted(part)])
    def close(ws):
        oriented=set()
        for a in ws:
            for b in ws:
                if a!=b and a[:3]==b[:3] and max(a[3],b[3])<min(a[4],b[4]):
                    oriented.add((tuple(a),tuple(b)))
        return [[list(a),list(b),[max(a[3],b[3]),min(a[4],b[4])]] for a,b in sorted(oriented) if a<b]
    G=dict(lengths=n,cuts=cut,unions=unions,edges=[[list(a),list(b)] for a,b in sorted(edge)],components=sorted(components))
    return dict(status='EXACT',ordered_maximal=maximal,ordered_filtered=retained,
        windows=raw,G=G,raw_closures=close(raw),merged_closures=close(unions))

def labels(bodies,packet):
    dictionaries=[]
    for a in bodies:
        seen=set(); entries=[]
        for p,x in enumerate(a):
            if x not in seen: entries.append([p,x]); seen.add(x)
        dictionaries.append(entries)
    out=[]
    for w in packet['ordered_filtered']:
        i,j,d,s,t=w; relation={}
        for p in range(s,t): relation[bodies[i][p]]=bodies[j][p+d]
        out.append([w,[[x,relation[x]] for x in sorted(relation)]])
    return dict(dictionaries=dictionaries,maps=out)

def fields(packet,label):
    return dict(label=label,status=packet.get('status','MISSING'),
        object_sha256=hashlib.sha256(canonical(packet).encode()).hexdigest(),
        maximal=len(packet.get('ordered_maximal',[])),raw=len(packet.get('windows',[])),
        raw_closures=len(packet.get('raw_closures',[])),merged_closures=len(packet.get('merged_closures',[])))

def report(packet,label):
    f=fields(packet,label)
    return ''.join(str(k)+'\t'+str(f[k])+'\n' for k in sorted(f))

def check(bodies,L,R,ann,packet,named,claimed_report=None):
    exact=observe(bodies,L,R)
    if packet.get('status')!='EXACT' or any(k not in packet for k in exact): label='INPUT_LIMITED'
    elif ann!=annotation(bodies) or packet!=exact or named!=labels(bodies,exact): label='FAILED_CONTROL'
    else: label='ANNOTATION_SUFFICIENT'
    if claimed_report is not None:
        try:
            pairs=[line.split('\t') for line in claimed_report.splitlines()]
            parsed=dict(pairs)
            if len(parsed)!=len(pairs) or parsed!={k:str(v) for k,v in fields(packet,label).items()}: label='FAILED_CONTROL'
        except (ValueError,TypeError): label='FAILED_CONTROL'
    return label
