"""Separate loops for physical codecs, BFS, floor paths and H. No producer imports."""
from common723 import *
import collections,itertools
def physical(p):
    k=p['key'];characters=0
    if p['id']=='DP24':
        assert sorted(k['D'])==list(range(83)) and k['A'] in (27,30)
        prototype=next(x for x in load(G/'runtime/results/dice_parity_lock_20261030/PROTOTYPES.json')['prototypes'] if x['id']=='DP24' and x['A']==k['A'] and x['replica']==k['replica'])
        assert {a:b for a,b in k.items() if a not in ('trial','D')}==prototype
    else:
        assert sorted(k['deck'])==list(range(83)) and len(set(k['read']))==len(k['read']) in (27,30)
        for a,action in enumerate(k['actions']):
            assert sorted(action)==list(range(83)) and all(action[site]!=k['read'][a] for site in k['read'])
    for plain,cipher in zip(p['pt'],p['S']):
        if p['id']=='DP24':
            state=k['initial'][:];enc=[];dec=[]
            for expected,value in zip(plain,cipher):
                bank=[]
                for a,voice in enumerate(k['route']):
                    v=k['voices'][voice];bank.append(k['D'][v['offset']+v['mul'][state[voice]][k['read'][a]]])
                assert len(set(bank))==len(bank)
                enc.append(bank[expected]);dec.append(bank.index(value))
                for j,v in enumerate(k['voices']):state[j]=v['mul'][state[j]][k['steps'][expected][j]]
        else:
            # Card locations evolve by inverse actions, rather than producer's
            # deck pull. This verifies every emission and decodes the real input.
            positions=[0]*83
            for site,label in enumerate(k['deck']):positions[label]=site
            inverses=[]
            for action in k['actions']:
                inv=[0]*83
                for site,old in enumerate(action):inv[old]=site
                inverses.append(inv)
            enc=[];dec=[];last=-1;spare=next(t for t in range(83) if t not in k['read'])
            for expected,value in zip(plain,cipher):
                bank=[]
                for a,site in enumerate(k['read']):
                    chosen=spare if last>=0 and positions[last]==site else site
                    bank.append(positions.index(chosen))
                assert len(set(bank))==len(bank) and last not in bank
                enc.append(bank[expected]);dec.append(bank.index(value));last=value
                inv=inverses[expected];positions=[inv[x] for x in positions]
        assert enc==cipher and dec==plain,('physical',p['trial'],p['id'])
        characters+=len(plain)
    return characters
def nullcheck(p,parent):
    S,T=parent['S'],p['S'];P=p['null_receipt']['P'];assert sorted(P)==list(range(83))
    def prefix(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
    for i,s in enumerate(S):
        n=max(prefix(s,t) for j,t in enumerate(S) if i!=j)
        assert T[i][:n+1]==s[:n+1]
        assert collections.Counter(s)==collections.Counter(T[i])
        assert all(a!=b for a,b in zip(T[i],T[i][1:]))
    assert [prefix(a,b) for a,b in itertools.combinations(S,2)]==[prefix(a,b) for a,b in itertools.combinations(T,2)]
    for h in parent['H']:
        for body,start in ((h['i'],h['start']),(h['j'],h['other_start'])):
            assert T[body][start:start+h['length']]==[P[x] for x in S[body][start:start+h['length']]]
    return sum(map(len,T))
def bfs(S,H,fault=None):
    offsets=[sum(len(s) for s in S[:i]) for i in range(len(S))];adj=collections.defaultdict(set)
    for h in H:
        if h['i']==h['j']:continue
        for t in range(h['length']):
            a=offsets[h['i']]+h['start']+t;b=offsets[h['j']]+h['other_start']+t;adj[a].add(b);adj[b].add(a)
    seen=set();parts=[]
    for root in sorted(adj):
        if root in seen:continue
        queue=collections.deque([root]);seen.add(root);component=[]
        while queue:
            a=queue.popleft();component.append(a)
            for b in adj[a]:
                if b not in seen:seen.add(b);queue.append(b)
        if len(component)>1:parts.append(sorted(component))
    parts.sort();R=sum(map(len,parts));J=len(parts);return dict(R=R,J=J,M=R-J,partition=parts)
def lag(S):
    h=[0]*64;o=[0]*64;first=[0]*64;risk=[0]*64;beginnings=[]
    for j in range(len(S)):
        for i in range(j):
            a,b=S[i],S[j];d=0
            while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
            v=[a[t]==b[t] for t in range(d+1,min(d+65,len(a),len(b)))] if 0<d<min(len(a),len(b)) else []
            hits=[k for k,x in enumerate(v) if x]
            for k in range(len(v)):o[k]+=1;h[k]+=int(v[k])
            end=hits[0] if hits else len(v)-1
            for k in range(end+1):risk[k]+=1
            if hits:
                first[hits[0]]+=1
                if hits[0]<32:beginnings.append(hits[0])
    bins=[sum(h[k] for k in range(a,b)) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]];op=[sum(o[k] for k in range(a,b)) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
    return dict(raw_hits=h,raw_opportunities=o,counts=bins,opportunities=op,first_counts=first,risk_counts=risk,S2=sum(h[:32]),E8=ratio(sum(h[:8]),sum(h[:32])),P8=ratio(sum(x<8 for x in beginnings),len(beginnings)))
def card(S,H):
    import numpy as np
    from scipy.stats import rankdata
    masks=[]
    for i,s in enumerate(S):masks.append([t<OPEN[i] for t in range(len(s))])
    cuts=[v[:] for v in masks]
    for h in H:
        for body,a in ((h['i'],h['start']),(h['j'],h['other_start'])):
            for t in range(a,a+h['length']):cuts[body][t]=True
    z={};kept_body=None
    for name,mask in [('flatness',[[False]*len(s) for s in S]),('b',masks),('bc',cuts)]:
        hist=np.zeros((len(S),83),dtype=np.int64)
        for i,s in enumerate(S):
            for t in range(len(s)):
                if not mask[i][t]:hist[i,s[t]]+=1
        allhist=hist.sum(axis=0);N=int(allhist.sum());z[name]=float(83*int(allhist@allhist)/N-N) if N else None
        a=rankdata(hist[::2].sum(axis=0));b=rankdata(hist[1::2].sum(axis=0));a-=a.mean();b-=b.mean();den=float(np.linalg.norm(a)*np.linalg.norm(b));z[{'flatness':'EW_raw','b':'EW_b','bc':'EW_bc'}[name]]=float(a@b/den) if den else None
        if name=='b':kept_body=hist
    for name,mask in [('T_b',masks),('T_bc',cuts)]:
        counts=collections.Counter()
        for i,s in enumerate(S):
            for t in range(1,len(s)):
                if not mask[i][t-1] and not mask[i][t]:counts[s[t-1],s[t]]+=1
        N=sum(counts.values());z[name]=6806*sum(v*v for v in counts.values())/N-N if N else None
    ns=kept_body.sum(axis=1);N=int(ns.sum());center=kept_body-ns[:,None]/83;cross=float(np.sum(center.sum(axis=0)**2)-np.sum(center*center));z['C6']=83*cross/N if N else None
    r=lag(S);c,o=r['counts'],r['opportunities'];N=r['S2'];slope=None
    if N and all(o[:4]):
        X=np.column_stack([np.ones(4),[2.5,6.5,12.5,24.5]]);w=np.diag(o[:4]);Y=np.log((np.array(c[:4])+.5)/o[:4]);slope=float(np.linalg.solve(X.T@w@X,X.T@w@Y)[1])
    f,risk=r['first_counts'],r['risk_counts'];e=sum(f[:4])/sum(risk[:4]) if sum(risk[:4]) else 0;l=sum(f[4:8])/sum(risk[4:8]) if sum(risk[4:8]) else 0
    z.update(F_early=ratio(c[0],N),F_late=ratio(c[3],N),slope=slope,E8=r['E8'],P8=r['P8'],first_event_H=ratio(l,e),rise=ratio(c[1]/o[1] if o[1] else 0,c[0]/o[0] if o[0] else 0));return z
def floor_scan(S,H):
    # Independently create directed intervals and traverse edge paths with
    # complete interval intersections in root coordinates, rather than carrying
    # the producer's incremental window state.
    anchors={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
    E=[];adj=collections.defaultdict(list);maps=[];ex=[];shifts=collections.defaultdict(set)
    for h in H:
        i,j,a,b,n=[h[k] for k in ('i','j','start','other_start','length')];pairs=set(zip(S[i][a:a+n],S[j][b:b+n]));f=dict(pairs);g={y:x for x,y in pairs};assert len(f)==len(g)==len(pairs)
        maps.append(f);ex.append((i,j,a,b,n) not in anchors);shifts[i,j].add(b-a)
        for x,y,s,t,m in [(i,j,a,b,f),(j,i,b,a,g)]:
            eid=len(E);E.append(dict(src=x,dst=y,lo=s,hi=s+n,d=t-s,map=m,id=eid));adj[x].append(eid)
    nc=0
    for a in range(len(maps)):
        for b in range(a):
            if not(ex[a] or ex[b]):continue
            for x in range(83):
                f,g=maps[a],maps[b]
                if x in f and x in g and f[x] in g and g[x] in f:nc+=g[f[x]]!=f[g[x]]
    support=conflict=0
    for root in range(len(S)):
        for a in adj[root]:
            e=E[a]
            for b in adj[e['dst']]:
                f=E[b]
                if f['dst']==root:continue
                for c in adj[f['dst']]:
                    g=E[c]
                    if g['dst']!=root or e['d']+f['d']+g['d']:continue
                    positions=set(range(e['lo'],e['hi']))&set(range(f['lo']-e['d'],f['hi']-e['d']))&set(range(g['lo']-e['d']-f['d'],g['hi']-e['d']-f['d']))
                    if not positions:continue
                    symbols={S[root][t] for t in positions};bad=sum(g['map'][f['map'][e['map'][x]]]!=x for x in symbols);conflict+=bad
                    if not bad:support=max(support,len(symbols))
    cycles=0
    for root in range(len(S)):
        todo=[([eid],(root,E[eid]['dst'])) for eid in reversed(adj[root]) if E[eid]['dst']>root]
        while todo:
            path,visited=todo.pop();delta=0;lo=0;hi=len(S[root])
            for eid in path:
                e=E[eid];lo=max(lo,e['lo']-delta);hi=min(hi,e['hi']-delta);delta+=e['d']
            if lo>=hi:continue
            at=visited[-1]
            for eid in adj[at]:
                e=E[eid]
                if eid==(path[-1]^1):continue
                if max(lo,e['lo']-delta)>=min(hi,e['hi']-delta):continue
                if e['dst']==root:
                    if len(path)+1<=8 and delta+e['d']==0 and tuple(path+[eid])<tuple(x^1 for x in reversed(path+[eid])):cycles+=1
                elif len(path)+1<8 and e['dst']>root and e['dst'] not in visited:todo.append((path+[eid],visited+(e['dst'],)))
                if cycles>=70:break
            if cycles>=70:break
        if cycles>=70:break
    return dict(passages=len(H),extras=sum(ex),closures=min(cycles,70),closure_status='AT_LEAST' if cycles>=70 else 'EXACT',noncommuting=nc,triangle_agreements=support,triangle_failures=conflict,max_offsets=max(map(len,shifts.values()),default=0))
def slow_discover(S,minimum=24,strength=3):
    cuts=[]
    for i,s in enumerate(S):
        best=0
        for j in range(i):
            k=0
            while k<min(len(s),len(S[j])) and s[k]==S[j][k]:k+=1
            best=max(best,k)
        cuts.append(best)
    H=[]
    for i,j in itertools.combinations(range(len(S)),2):
        A,B=S[i],S[j]
        for d in range(1-len(A),len(B)):
            left=max(0,-d,cuts[i],cuts[j]-d);right=min(len(A),len(B)-d);prior=-1
            if right-left<minimum:continue
            for a in range(left,right):
                f={};g={};b=a;eq=0
                while b<right:
                    x,y=A[b],B[b+d]
                    if x in f and f[x]!=y or y in g and g[y]!=x:break
                    f[x]=y;g[y]=x;eq+=x==y;b+=1
                L=b-a
                if b!=prior and L>=minimum and L-len(f)>=strength and 4*eq<=L:H.append(dict(i=i,j=j,start=a,end=b,other_start=a+d,other_end=b+d,offset=d,length=L,strength=L-len(f),distinct=len(f),literal_equalities=eq,arrows=[list(z) for z in sorted(f.items())]))
                prior=b
    return H
def compare(a,b,fields):
    for f in fields:
        x,y=a[f],b[f]
        if isinstance(x,(int,float)) and isinstance(y,(int,float)):assert math.isclose(x,y,rel_tol=2e-10,abs_tol=2e-9),(f,x,y)
        else:assert x==y,(f,x,y)
