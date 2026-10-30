"""Independent step638 counters and frozen reporting pipeline; no graph imports."""
import collections, itertools, json, math, statistics
ARMS=['DICE24','K0','BLOCK41','BLOCK55','BLOCK66','BLOCK72','BLOCK76','BLOCK79','LOCK18','HARP83','DUET83']
LARGEST=dict(DICE24=24,K0=83,BLOCK41=42,BLOCK55=55,BLOCK66=66,BLOCK72=72,BLOCK76=76,BLOCK79=79,LOCK18=18,HARP83=32,DUET83=42)
ANCHORS={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def window(h):
    i,j,a,b,n=[h[k] for k in ('i','j','start','other_start','length')]
    return (i,j,a,b,n) if i<j else (j,i,b,a,n)
def disjoint(u,v,fault=None):
    if fault=='overlap':return True
    spans=lambda w:{w[0]:(w[2],w[2]+w[4]),w[1]:(w[3],w[3]+w[4])}
    a,b=spans(u),spans(v)
    return all(a[k][1]<=b[k][0] or b[k][1]<=a[k][0] for k in a.keys()&b.keys())
def component(edges,fault=None):
    adj={i:set() for i in range(83)} if fault!='isolates' else {}
    for x,y in edges:adj.setdefault(x,set()).add(y);adj.setdefault(y,set()).add(x)
    done=set();best=0
    for root in adj:
        if root in done:continue
        todo=collections.deque([root]);done.add(root);size=0
        while todo:
            x=todo.popleft();size+=1
            for y in adj[x]:
                if y not in done:done.add(y);todo.append(y)
        best=max(size,best)
    return best
def components(H,fault=None):
    incidence=collections.defaultdict(set)
    for h in H:
        for x,y in h['arrows']:incidence[tuple(sorted((x,y)))].add(window(h))
    sets={'A':set(incidence),'B':{e for e,ws in incidence.items() if len(ws)>=2},'F':{e for e,ws in incidence.items() if any(disjoint(a,b,fault) for a,b in itertools.combinations(ws,2))}}
    return {k:dict(component=component(es,fault),edges=len(es)) for k,es in sets.items()},sets
def literal(H):
    # Slow edge-by-window-pair enumeration and separate transitive closure.
    windows={}
    for h in H:windows.setdefault(window(h),set()).update(tuple(sorted(e)) for e in h['arrows'])
    edges=set()
    for (a,ae),(b,be) in itertools.combinations(windows.items(),2):
        legal=True
        for ia,body in enumerate(a[:2]):
            if body in b[:2]:
                x=a[2+ia];y=b[2+b[:2].index(body)]
                if x<y+b[4] and y<x+a[4]:legal=False
        if legal:edges|=ae&be
    unseen=set(range(83));best=0
    while unseen:
        group={unseen.pop()}
        while True:
            new={v for e in edges if group.intersection(e) for v in e}-group
            if not new:break
            group|=new;unseen-=new
        best=max(best,len(group))
    return edges,best
def floors(S,H):
    # Explicit partial-map composition and time-consistent simple body cycles.
    maps=[dict(h['arrows']) for h in H]
    extra=[window(h) not in ANCHORS for h in H]
    nc=0
    for i,j in itertools.combinations(range(len(H)),2):
        if not(extra[i] or extra[j]):continue
        f,g=maps[i],maps[j]
        for x in f.keys()&g.keys():
            if g[x] in f and f[x] in g:nc+=f[g[x]]!=g[f[x]]
    arcs=[];bybody=collections.defaultdict(list)
    for h,m in zip(H,maps):
        i,j,a,b,n=window(h)
        for src,dst,start,shift,mp in [(i,j,a,b-a,m),(j,i,b,a-b,{v:k for k,v in m.items()})]:
            arc=(src,dst,start,start+n,shift,mp,len(arcs));arcs.append(arc);bybody[src].append(arc)
    triangle=conflicts=0
    for e in arcs:
        for f in bybody[e[1]]:
            if f[1]==e[0]:continue
            for g in bybody[f[1]]:
                if g[1]!=e[0] or e[4]+f[4]+g[4]!=0:continue
                lo=max(e[2],f[2]-e[4],g[2]-e[4]-f[4]);hi=min(e[3],f[3]-e[4],g[3]-e[4]-f[4])
                if lo>=hi:continue
                answers=[g[5][f[5][e[5][v]]]==v for v in set(S[e[0]][lo:hi])]
                conflicts+=answers.count(False)
                if all(answers):triangle=max(triangle,len(answers))
    closures=nodes=0;unknown=False
    def extend(root,at,visited,shift,lo,hi,first,last,depth):
        nonlocal closures,nodes,unknown
        nodes+=1
        if nodes>20000000:unknown=True;return
        for e in bybody[at]:
            if e[6]==(last^1):continue
            low=max(lo,e[2]-shift);high=min(hi,e[3]-shift)
            if low>=high:continue
            if e[1]==root:
                if depth+1<=8 and shift+e[4]==0 and first<(e[6]^1):closures+=1
            elif depth+1<8 and e[1]>root and e[1] not in visited:
                extend(root,e[1],visited|{e[1]},shift+e[4],low,high,first,e[6],depth+1)
            if unknown or closures>=70:return
    for root in range(len(S)):
        for e in bybody[root]:
            if e[1]>root:extend(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
            if unknown or closures>=70:break
        if unknown or closures>=70:break
    z=dict(passages=len(H),extras=sum(extra),noncommuting=nc,triangle_agreements=triangle,triangle_failures=conflicts,closures=closures,closure_status='UNKNOWN' if unknown else 'AT_LEAST' if closures>=70 else 'EXACT')
    z['J5']=joint(z);return z
def joint(z):
    return bool(z['passages']>=18 and z['extras']>=13 and z['closures']>=69 and z['closure_status']!='UNKNOWN' and z['noncommuting']>=119 and z['triangle_agreements']>=25 and z['triangle_failures']==0)
def lag(S):
    hit=[0]*32;opp=[0]*32
    for a,b in itertools.combinations(S,2):
        fork=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
        if fork==0 or fork==min(len(a),len(b)):continue
        for l in range(1,33):
            t=fork+l
            if t<min(len(a),len(b)):hit[l-1]+=a[t]==b[t];opp[l-1]+=1
    nums=[sum(hit[:4]),sum(hit[4:8])];dens=[sum(opp[:4]),sum(opp[4:8])]
    return dict(S2=sum(hit),occupancy_counts=nums,occupancy_opportunities=dens,occupancy=[a/b if b else None for a,b in zip(nums,dens)])
def truth(q,sets):
    k=q['key'];part=[0]*83
    if q['id']!='K0':
        for j,g in enumerate(k['voices']):
            for p in range(g['n']):part[k['D'][g['offset']+p]]=j
    decks=[]
    for pt in q['pt']:
        deck=k['deck'][:] if q['id']=='K0' else [k['D'][g['offset']+p] for j,g in enumerate(k['voices']) for p in g['mul'][k['initial'][j]]]
        tape=[]
        for a in pt:tape.append(deck);deck=[deck[p] for p in k['actions'][a]]
        decks.append(tape)
    guaranteed=set();cross={e for e in sets['A'] if part[e[0]]!=part[e[1]]}
    for h in q['H']:
        i,j,a,b,n=window(h);cov0=dict(zip(decks[i][a],decks[j][b]));witness=set()
        for t in range(n):
            if q['pt'][i][a+t]==q['pt'][j][b+t] and dict(zip(decks[i][a+t],decks[j][b+t]))==cov0:
                witness.add((q['S'][i][a+t],q['S'][j][b+t]))
        for x,y in h['arrows']:
            if cov0[x]==y and (x,y) in witness:guaranteed.add(tuple(sorted((x,y))))
    assert not guaranteed&cross
    return {typ:dict(cross=sum(e in cross for e in es),guaranteed=sum(e in guaranteed for e in es)) for typ,es in sets.items()}
def score(q,anatomy=True):
    z,sets=components(q['H']);out={k:q[k] for k in ('id','trial','language','book','source_hash','key_hash','packet_hash') if k in q}
    out.update(z);out.update(floors(q['S'],q['H']));out.update(lag(q['S']))
    if anatomy:
        for typ,v in truth(q,sets).items():out[typ].update(v)
    return out
def signed_rank(values):
    v=[x for x in values if x];r=[2*sum(abs(y)<abs(x) for y in v)+sum(abs(y)==abs(x) for y in v)+1 for x in v];obs=sum(w for x,w in zip(v,r) if x>0);dist=collections.Counter({0:1})
    for w in r:
        new=collections.Counter(dist)
        for s,n in dist.items():new[s+w]+=n
        dist=new
    n=sum(c for s,c in dist.items() if s>=obs)
    return dict(p=n/2**len(v),numerator=n,denominator=2**len(v),nonzero=len(v))
def bin_index(f,fault=None):return 0 if f<=(9 if fault=='bin' else 10) else 1 if f<=29 else 2
def select(rows,arm,cls):
    return [r for r in rows if r['id']==arm and r['J5'] and (cls!='R1' or 18<=r['passages']<=30) and (cls!='R2' or r['A']['component']>=70) and (cls not in ('EN','FI') or r['language']==cls.lower())]
def weights(rows,cls,fault=None):
    n=len(rows);counts=collections.Counter(r['language'] for r in rows)
    if n==0:return None
    if cls in ('EN','FI'):return [1.]*n
    if not counts['en'] or not counts['fi']:return None
    w={lang:n/(2*counts[lang]) for lang in ('en','fi')}
    if fault=='weights':w={'en':w['fi'],'fi':w['en']}
    return [w[r['language']] for r in rows]
def probs(rows,arm,cls,fault=None):
    rr=select(rows,arm,cls);ww=weights(rr,cls,fault)
    if ww is None:return None
    return [(sum(w for r,w in zip(rr,ww) if bin_index(r['F']['component'],fault)==j)+.5)/(len(rr)+1.5) for j in range(3)]
def likelihood(rows,cls,f,fault=None):
    a,b=[probs(rows,arm,cls,fault) for arm in ('DICE24','K0')]
    if a is None or b is None:return None
    j=bin_index(f,fault);lr=a[j]/b[j]
    return 1/lr if fault=='inverse' else lr
def power(rows):
    # Deterministic eight-fold stratification within arm and language; no RNG.
    fold={}
    for arm in ('DICE24','K0'):
        for lang in ('en','fi'):
            rr=sorted([r for r in select(rows,arm,'R0') if r['language']==lang],key=lambda r:r['trial'])
            for i,r in enumerate(rr):fold[arm,r['trial']]=i%8
    results=[]
    for k in range(8):
        train=[r for r in rows if (r['id'],r['trial']) in fold and fold[r['id'],r['trial']]!=k]
        test=[r for r in rows if (r['id'],r['trial']) in fold and fold[r['id'],r['trial']]==k]
        for r in test:
            lr=likelihood(train,'R0',r['F']['component']);ok=lr is not None and (lr>=3 if r['id']=='DICE24' else lr<=1/3)
            results.append(dict(id=r['id'],trial=r['trial'],language=r['language'],fold=k,lr=lr,correct=ok))
    summary={}
    for arm in ('DICE24','K0'):
        rr=[r for r in results if r['id']==arm];rates={lang:statistics.mean(r['correct'] for r in rr if r['language']==lang) if any(r['language']==lang for r in rr) else None for lang in ('en','fi')}
        rate=sum(rates.values())/2 if None not in rates.values() else 0
        summary[arm]=dict(n=len(rr),correct=sum(r['correct'] for r in rr),raw_rate=sum(r['correct'] for r in rr)/len(rr) if rr else 0,rate=rate,by_language=rates)
    return dict(status='PASS' if all(x['n']>=32 and x['rate']>=.40 for x in summary.values()) else 'UNPOWERED_LR',arms=summary,folds=results)
def finalizer(rows,eye=None,stop=None,fault=None):
    if stop:return dict(verdict=stop,eye=None,lrs={},tails={},Bstar=None)
    if eye is None:return dict(verdict='STOP_BEFORE_EYE',eye=None,lrs={},tails={},Bstar=None)
    if eye['A']['component']!=81 or eye['passages']!=18 or eye['extras']!=13:return dict(verdict='FAILED_CONTROL',eye={'A':eye['A'],'passages':eye['passages'],'extras':eye['extras']},lrs={},tails={},Bstar=None)
    f=eye['F']['component'];lrs={c:likelihood(rows,c,f,fault) for c in ('R0','R1','R2','EN','FI')};lr=lrs['R0']
    verdict='UNINFORMATIVE'
    if lr is not None:
        if lr>=8:verdict='FAVOURS_DICE24_STRONG'
        elif lr>=3:verdict='FAVOURS_DICE24'
        elif lr<=1/8:verdict='FAVOURS_K0_STRONG'
        elif lr<=1/3:verdict='FAVOURS_K0'
        if verdict.startswith('FAVOURS') and not all(lrs[c] is not None and (lrs[c]>1 if lr>1 else lrs[c]<1) for c in ('R1','EN','FI')):verdict='UNSTABLE'
    tails={}
    for arm in ARMS:
        rr=select(rows,arm,'R0');ww=weights(rr,'R0');tails[arm]=(1+sum(w for r,w in zip(rr,ww) if r['F']['component']>=f))/(len(rr)+1) if ww is not None else None
    bs=[LARGEST[a] for a,p in tails.items() if p is not None and p>=.05]
    return dict(verdict=verdict,eye=eye,bin=bin_index(f,fault),lrs=lrs,tails=tails,Bstar=min(bs) if bs else None,R0_sizes={a:len(select(rows,a,'R0')) for a in ARMS})
def describe(rows):
    def dist(v):return dict(n=len(v),min=min(v) if v else None,median=statistics.median(v) if v else None,mean=statistics.mean(v) if v else None,max=max(v) if v else None)
    out={}
    for arm in ARMS:
        out[arm]={}
        for cls in ('ALL','R0','R1','R2','EN','FI'):
            rr=[r for r in rows if r['id']==arm] if cls=='ALL' else select(rows,arm,cls)
            out[arm][cls]=dict(n=len(rr),J5=sum(r['J5'] for r in rr),J5_rate=sum(r['J5'] for r in rr)/len(rr) if rr else None,**{t:dist([r[t]['component'] for r in rr]) for t in ('A','B','F')},S2=dist([r['S2'] for r in rr]),occupancy=[dist([r['occupancy'][j] for r in rr if r['occupancy'][j] is not None]) for j in (0,1)],retention={flag:dict(kept=sum(r['F'][flag] for r in rr),total=sum(r['A'][flag] for r in rr)) for flag in ('cross','guaranteed')},bins=[sum(bin_index(r['F']['component'])==j for r in rr) for j in range(3)])
    return out
def markdown(final,tables,gate):
    lines=['# Step 638 frozen finalizer report','',f"Verdict: **{final['verdict']}**.",'',f"Eye: {json.dumps(final.get('eye'),sort_keys=True)}",'',f"LRs: {json.dumps(final['lrs'],sort_keys=True)}",'',f"R0 upper tails: {json.dumps(final['tails'],sort_keys=True)}",'',f"B*: {final['Bstar']}. Unknown partition: zero key bits removed.",'',f"Power gate: {json.dumps(gate.get('arms',{}),sort_keys=True)}",'','| Arm | R0 n | A median | B median | F median | J5 / all | S2 mean |','|---|---:|---:|---:|---:|---:|---:|']
    for arm in ARMS:
        if arm not in tables:continue
        r=tables[arm]['R0'];a=tables[arm]['ALL'];lines.append(f"| {arm} | {r['n']} | {r['A']['median']} | {r['B']['median']} | {r['F']['median']} | {a['J5']}/{a['n']} | {r['S2']['mean']} |")
    return '\n'.join(lines)+'\n'
