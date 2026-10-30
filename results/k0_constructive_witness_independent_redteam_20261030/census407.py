#!/Users/vycdev/eyeloop/venv/bin/python
"""Step 407 frozen synthetic census. One serial worker, standard library only."""
import collections, hashlib, importlib.util, itertools, json, pathlib, random, statistics, sys, time
R=pathlib.Path('results/k0_constructive_witness_independent_redteam_20261030'); G=R/'generated'; G.mkdir(exist_ok=True)
spec=importlib.util.spec_from_file_location('witness407',R/'rebuild.py'); w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w);c=w.c
LENGTHS=(98,102,117,101,136,123,118,119,113)
IDS=[*range(407100000,407100016),*range(407101000,407101016)]
FLOORS=('passages','extras','max_offsets','closures','noncommuting','triangle_agreements')
def write(p,x):p.write_text(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def source(g):
    rng=random.Random(g); forks=rng.sample([(p,t) for p in range(2,25) for t in (1,2)],9)
    P=[[0]*n for n in LENGTHS]
    for s,(p,t) in zip(P,forks):s[p]=t
    return P,forks
def lag_bool(S):
    h=[0]*64;o=[0]*64
    for a,b in itertools.combinations(S,2):
        d=lcp(a,b)
        if d==0 or d==min(len(a),len(b)):continue
        for k in range(1,65):
            valid=d+k<len(a) and d+k<len(b)
            o[k-1]+=bool(valid);h[k-1]+=bool(valid and a[d+k]==b[d+k])
    return h,o
def triangles(S,H):
    adj=collections.defaultdict(list)
    for h in H:
        f=dict(h['arrows']);i,j=h['i'],h['j'];d=h['offset']
        adj[i,j].append((h['start'],h['end'],d,f));adj[j,i].append((h['other_start'],h['other_end'],-d,{v:k for k,v in f.items()}))
    best=0;bad=0;example=None;count=0
    for a,b,z in itertools.combinations(range(len(S)),3):
        for x,y,q in itertools.product(adj[a,b],adj[b,z],adj[z,a]):
            if x[2]+y[2]+q[2]:continue
            lo=max(x[0],y[0]-x[2],q[0]-x[2]-y[2]);hi=min(x[1],y[1]-x[2],q[1]-x[2]-y[2])
            if lo>=hi:continue
            vals=set(S[a][lo:hi]);fail=sum(q[3][y[3][x[3][v]]]!=v for v in vals);bad+=fail;count+=1
            if not fail and len(vals)>best:best=len(vals);example={'bodies':[a,b,z],'offsets':[x[2],y[2],q[2]],'start':lo,'end':hi,'support':best}
    return {'best':best,'zero_conflicts':bad==0,'unordered_failures':bad,'unordered_triangles':count,'example':example}
def measure(S):
    det=w.detector(S);H=det['canonical']; st=c.structure_count(S,H,node_cap=100000);lag=c.lag_count(S);hb,ob=lag_bool(S)
    assert (hb,ob)==(lag['lag_counts'],lag['opportunities'])
    tri=triangles(S,H);assert tri['best']==st['triangle_agreements'] and tri['zero_conflicts']==(st['triangle_failures']==0)
    best=max(H,key=lambda h:(h['distinct'],h['length']),default=None)
    return {'cuts':det['cuts'],'H':H,'structure':st,'lag':lag,'triangle':tri,'best_passage':best,'doubles':sum(x==y for s in S for x,y in zip(s,s[1:]))}
def null_draw(S,H,g):
    rng=random.Random(407200000+g);n=len(S);N=83
    fixed=[[False]*len(s) for s in S];block=[[False]*len(s) for s in S]
    for i,j in itertools.combinations(range(n),2):
        d=lcp(S[i],S[j]);assert 0<d<min(len(S[i]),len(S[j]))
        for k in (i,j):
            for t in range(d+1):fixed[k][t]=True
    for h in H:
        for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):
            for t in range(start,start+h['length']):block[i][t]=True
    must={v for i,s in enumerate(S) for t,v in enumerate(s) if fixed[i][t] and block[i][t]}
    totals=[collections.Counter(s) for s in S];perm=list(range(N))
    def bases(P):
        T=[[v if fixed[i][t] else P[v] if block[i][t] else None for t,v in enumerate(s)] for i,s in enumerate(S)]
        for i,row in enumerate(T):
            seen=collections.Counter(x for x in row if x is not None)
            if any(seen[x]>totals[i][x] for x in seen):return None
            if any(x is not None and x==y for x,y in zip(row,row[1:])):return None
        return T
    accepted=0
    for _ in range(2048):
        a=rng.randrange(N);b=rng.randrange(N)
        if a==b or a in must or b in must:continue
        q=perm[:];q[a],q[b]=q[b],q[a]
        if bases(q) is not None:perm=q;accepted+=1
    T=bases(perm);assert T is not None
    attempts=[];free_total=0
    for i,row in enumerate(T):
        free=[j for j,v in enumerate(row) if v is None];free_total+=len(free)
        remain=totals[i]-collections.Counter(v for v in row if v is not None)
        pool=[x for x in range(N) for _ in range(remain[x])];assert len(pool)==len(free)
        for attempt in range(1,100001):
            vals=pool[:];rng.shuffle(vals);out=row[:]
            for j,v in zip(free,vals):out[j]=v
            if all(x!=y for x,y in zip(out,out[1:])):T[i]=out;attempts.append(attempt);break
        else: raise RuntimeError('block-null residual shuffle reached cap: '+str(g)+' body '+str(i))
    assert sorted(perm)==list(range(N))
    for i,row in enumerate(T):
        assert collections.Counter(row)==totals[i] and all(x!=y for x,y in zip(row,row[1:]))
        assert all(row[t]==S[i][t] for t in range(len(row)) if fixed[i][t])
        assert all(row[t]==perm[S[i][t]] for t in range(len(row)) if block[i][t])
    return T,{'permutation':perm,'accepted':accepted,'proposals':2048,'free_positions':free_total,'attempts':attempts,'changed':sum(x!=y for a,b in zip(S,T) for x,y in zip(a,b)),'protected_lengths':[sum(x) for x in fixed]}
def build(g,A):
    P,forks=source(g);K=w.direct_key(83,A,10);S=[]
    for s in P:
        a,td=w.direct(s,K);b,ti=w.inverse(s,83,A,10)
        assert a==b and w.decode(a,K)==s==w.inverse_decode(a,83,A,10)
        assert all(all(deck[loc[f]]==f for f in range(83)) for deck,loc in zip(td,ti))
        S.append(a)
    for a,b in itertools.combinations(range(9),2):assert lcp(P[a],P[b])==lcp(S[a],S[b])
    M=measure(S);assert M['doubles']==0
    T,receipt=null_draw(S,M['H'],g); Q=measure(T);assert Q['doubles']==0
    # Common source zero-overlap after the last fork; support is not a detector floor.
    start=max(p for p,t in forks)+1;end=min(LENGTHS)
    overlap=[len(set(s[start:end])) for s in S]
    return {'id':g,'A':A,'forks':forks,'source':P,'key':K,'S':S,'original':M,'null_S':T,'null':Q,'null_receipt':receipt,'supplied_overlap':{'start':start,'end':end,'supports':overlap}}
def run_group(g,A,root):
    packet=build(g,A);p=root/(str(g)+'.json');write(p,packet)
    q=json.loads(p.read_text());assert q==json.loads(json.dumps(packet))
    # Replay the stored ciphertext through both physical decoders and remeasure.
    for s,ct in zip(q['source'],q['S']):assert w.decode(ct,q['key'])==s==w.inverse_decode(ct,83,A,10)
    assert measure(q['S'])==q['original'] and measure(q['null_S'])==q['null']
    return p

def aggregates(rows):
    out={}
    for label,group in [('A27',[r for r in rows if r['A']==27]),('A30',[r for r in rows if r['A']==30]),('pooled',rows)]:
        out[label]={}
        for which in ('original','null'):
            vals=[r[which] for r in group];nums={}
            for k in FLOORS:
                v=[x['structure'][k] for x in vals];nums[k]={'median':statistics.median(v),'min':min(v),'max':max(v),'passes':sum(x['structure']['hits'][k] for x in vals)}
            for k in ('S2','E8'):
                v=[x['lag'][k] for x in vals if x['lag'][k] is not None];nums[k]={'n_defined':len(v),'median':statistics.median(v) if v else None,'min':min(v) if v else None,'max':max(v) if v else None}
            nums['joint']=sum(x['structure']['joint'] for x in vals);out[label][which]=nums
        mv=[r['null_receipt']['changed'] for r in group];out[label]['null_movement']={'median':statistics.median(mv),'min':min(mv),'max':max(mv),'zero':sum(x==0 for x in mv)}
    return out

def main():
    mode=sys.argv[1];root=G/mode;root.mkdir(exist_ok=True)
    ids={'dev':[407000000,407000001],'pilot':[407100000,407100001,407101000,407101001],'main':IDS,'replay':IDS}[mode]
    t=time.monotonic(); manifest={}
    for g in ids:
        A=27 if g<407101000 else 30
        if mode=='dev':A=27 if g%2==0 else 30
        p=run_group(g,A,root);manifest[str(g)]=sha(p);print('done',mode,g,round(time.monotonic()-t,3),flush=True)
    write(root/'manifest.json',manifest)
    rows=[json.loads((root/(str(g)+'.json')).read_text()) for g in ids]
    write(root/'summary.json',aggregates(rows));write(root/'runtime.json',{'seconds':time.monotonic()-t,'groups':len(ids)})
if __name__=='__main__':main()
