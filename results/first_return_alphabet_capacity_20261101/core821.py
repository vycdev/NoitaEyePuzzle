"""Frozen arithmetic, complete graphs, proof producers and production path."""
import json, itertools, time, hashlib, copy
from pathlib import Path

CELLS = [(7,5),(11,7),(101,83)]
MAX_NODES = 20001
MAX_PROOF_BYTES = 12000000

def encoded(o): return (json.dumps(o,sort_keys=True,separators=(',',':'))+'\n').encode()
def digest(o): return hashlib.sha256(encoded(o)).hexdigest()
def save(path,o): Path(path).write_bytes(encoded(o))
def require(ok,msg):
    if not ok: raise ValueError(msg)

def maps_a(p,N):
    out=[]
    for b in range(1,p):
        row=[]
        for x in range(N):
            y=(x+b)%p
            while y>=N: y=(y+b)%p
            row.append(y)
        out.append(row)
    return out

def pairs_a(maps):
    N=len(maps[0]);out=[]
    for i in range(len(maps)):
        for j in range(i+1,len(maps)):
            hits=[]
            for x in range(N):
                if maps[i][x]==maps[j][x]: hits.append((x,maps[i][x]))
            out.append([i+1,j+1,*(hits[0] if hits else (-1,-1))])
    return out

def adjacency(n,pairs):
    a=[0]*n
    for b,d,x,y in pairs:
        if x>=0:a[b-1]|=1<<(d-1);a[d-1]|=1<<(b-1)
    return a

def vertices(mask):
    return [i for i in range(mask.bit_length()) if mask>>i&1]

def cover(P,a):
    groups=[];masks=[]
    for v in sorted(vertices(P),key=lambda v:(-(a[v]&P).bit_count(),v)):
        for k,m in enumerate(masks):
            if a[v]&m==m:groups[k].append(v+1);masks[k]|=1<<v;break
        else:groups.append([v+1]);masks.append(1<<v)
    return groups

def greedy(P,a):
    ans=[]
    while P:
        v=min(vertices(P),key=lambda v:((a[v]&P).bit_count(),v))
        ans.append(v+1);P &= ~(a[v]|1<<v)
    return sorted(ans)

def trivial_certificate(n,pairs,lower=None):
    a=adjacency(n,pairs)
    return {'lower':lower or greedy((1<<n)-1,a),'tree':{'cover':cover((1<<n)-1,a)},
            'capped':False,'nodes':1,'search_cpu':0.0,'algorithm':'cover-only'}

def optimize(n,pairs,limit):
    start=time.process_time();a=adjacency(n,pairs);full=(1<<n)-1
    best=greedy(full,a);nodes=0;capped=False
    def visit(P,chosen):
        nonlocal best,nodes,capped
        nodes+=1
        local=sorted(chosen+greedy(P,a))
        if len(local)>len(best) or (len(local)==len(best) and local<best):best=local
        groups=cover(P,a)
        if len(chosen)+len(groups)<=len(best):return {'cover':groups}
        if time.process_time()-start>=limit or nodes>=MAX_NODES-201:
            capped=True;return {'cover':groups}
        v=max(vertices(P),key=lambda v:((a[v]&P).bit_count(),-v))
        inc=visit(P&~(a[v]|1<<v),chosen+[v+1])
        exc=visit(P&~(1<<v),chosen)
        return {'v':v+1,'exclude':exc,'include':inc}
    tree=visit(full,[])
    cert={'lower':best,'tree':tree,'capped':capped,'nodes':nodes,
          'search_cpu':time.process_time()-start,'algorithm':'deterministic-branch-v1'}
    require(len(encoded(cert))<=MAX_PROOF_BYTES,'proof-byte-cap')
    return cert

def verify_a(n,pairs,cert):
    a=adjacency(n,pairs);L=cert['lower']
    require(len(L)==len(set(L)) and all(type(v)==int and 1<=v<=n for v in L),'lower-vertices')
    require(all(not(a[b-1]>>(d-1)&1) for b,d in itertools.combinations(L,2)),'lower-collision')
    count=0
    def walk(P,t):
        nonlocal count
        count+=1;require(count<=MAX_NODES,'proof-node-cap')
        if set(t)=={'cover'}:
            groups=t['cover'];flat=[v for g in groups for v in g]
            require(all(g for g in groups),'empty-clique')
            require(len(flat)==len(set(flat)) and sorted(flat)==[v+1 for v in vertices(P)],'cover-coverage')
            for g in groups:
                require(all(a[b-1]>>(d-1)&1 for b,d in itertools.combinations(g,2)),'cover-not-clique')
            return len(groups)
        require(set(t)=={'v','exclude','include'},'branch-schema')
        v=t['v']-1;require(0<=v<n and P>>v&1,'branch-vertex')
        return max(walk(P&~(1<<v),t['exclude']),1+walk(P&~(a[v]|1<<v),t['include']))
    U=walk((1<<n)-1,cert['tree'])
    require(count==cert['nodes'],'proof-node-count')
    require(type(cert['capped'])==bool,'capped-flag')
    require(len(encoded(cert))<=MAX_PROOF_BYTES,'proof-byte-cap')
    require(len(L)<=U,'inconsistent-bounds')
    return len(L),U,count

def exhaustive(n,pairs):
    # Separate all-subset enumeration, no branching/cover optimization.
    edges={(b-1,d-1) for b,d,x,y in pairs if x>=0};best=[]
    for bits in itertools.product((0,1),repeat=n):
        chosen=[i for i in range(n) if bits[i]]
        if len(chosen)>len(best) and all(not(bits[b] and bits[d]) for b,d in edges):best=[v+1 for v in chosen]
    return best

def reach_check(maps,N):
    for row in maps:
        require(sorted(row)==list(range(N)),'not-permutation')
        at=0;seen=[]
        for _ in range(N):seen.append(at);at=row[at]
        require(at==0 and sorted(seen)==list(range(N)),'not-full-cycle')

def roundtrips(maps,lower):
    N=len(maps[0]);results=[]
    for A in (27,30):
        if len(lower)<A:continue
        menu=sorted(lower)[:A]
        for reverse in (False,True):
            h=hashlib.sha256();words=0;symbols=0
            name=lambda x:N-1-x if reverse else x
            inv={x:{name(maps[b-1][x]):b for b in menu} for x in range(N)}
            require(all(len(v)==A for v in inv.values()),'inverse-collision')
            for length in range(4):
                for w in itertools.product(menu,repeat=length):
                    x=0;wire=[]
                    for b in w:x=maps[b-1][x];wire.append(name(x))
                    x=0;back=[]
                    for y in wire:
                        back.append(inv[x][y]);x=N-1-y if reverse else y
                    require(list(w)==back,'inverse-mismatch')
                    x=0;again=[]
                    for b in back:x=maps[b-1][x];again.append(name(x))
                    require(again==wire,'reencrypt-mismatch')
                    h.update(encoded([list(w),wire]));words+=1;symbols+=length
            results.append({'A':A,'reverse':reverse,'menu':menu,'words':words,'symbols':symbols,'sha256':h.hexdigest()})
    return results

def make_object(p,N,method='A',cert=None):
    if method=='A':maps=maps_a(p,N);pairs=pairs_a(maps)
    else:
        from oracle821 import reconstruct
        maps,pairs=reconstruct(p,N)
    if cert is None:cert=trivial_certificate(p-1,pairs)
    return {'p':p,'N':N,'reset':0,'labels':list(range(N)),'reachability':'one-selected-full-cycle',
            'maps':maps,'pairs':pairs,'certificate':copy.deepcopy(cert),
            'roundtrips':roundtrips(maps,cert['lower'])}

def summary(obj,independent=False):
    p,N=obj['p'],obj['N'];require((p,N) in CELLS,'cell')
    require(obj['reset']==0 and obj['reachability']=='one-selected-full-cycle','reachability-premise')
    if independent:
        from oracle821 import reconstruct,check_tree,physical_roundtrips
        maps,pairs=reconstruct(p,N)
    else:maps=maps_a(p,N);pairs=pairs_a(maps)
    reach_check(maps,N)
    labels=obj['labels'];require(sorted(labels)==list(range(N)),'label-bijection')
    named_maps=[[labels[y] for y in row] for row in maps]
    named_pairs=[[b,d,x,labels[y] if y>=0 else -1] for b,d,x,y in pairs]
    require(obj['maps']==named_maps,'physical-maps')
    require(obj['pairs']==named_pairs,'complete-physical-pairs')
    cert=obj['certificate']
    if independent:L,U,nodes=check_tree(p-1,pairs,cert)
    else:L,U,nodes=verify_a(p-1,pairs,cert)
    rt=physical_roundtrips(p,N,cert['lower']) if independent else roundtrips(maps,cert['lower'])
    require(obj['roundtrips']==rt,'physical-roundtrips')
    status='CERTIFIED_MAXIMUM' if L==U and not cert['capped'] else ('THRESHOLD_CERTIFIED/BOUNDS_ONLY' if all(L>=k or U<k for k in (27,30)) else 'BOUNDS_ONLY')
    return {'p':p,'N':N,'L':L,'U':U,'status':status,'threshold27':'YES' if L>=27 else 'NO' if U<27 else 'UNKNOWN',
            'threshold30':'YES' if L>=30 else 'NO' if U<30 else 'UNKNOWN',
            'map_states':(p-1)*N,'pair_state_comparisons':(p-1)*(p-2)//2*N,
            'pairs':len(pairs),'edges':sum(r[2]>=0 for r in pairs),'nodes':nodes,'capped':cert['capped'],
            'graph_sha256':digest(named_pairs),'maps_sha256':digest(named_maps),'labels_sha256':digest(labels),'certificate_sha256':digest(cert),
            'roundtrip_words':sum(r['words'] for r in rt),'roundtrip_symbols':sum(r['symbols'] for r in rt)}

def finalize(obj):
    try:return {'errors':[],'summary':summary(obj)}
    except (ValueError,KeyError,TypeError,IndexError) as e:return {'errors':[str(e)],'summary':None}

def render(decision):
    return '# Fixed-menu first-return certificate\n\n```json\n'+encoded(decision).decode()+'```\n'

def parse(report):
    prefix='# Fixed-menu first-return certificate\n\n```json\n'
    require(report.startswith(prefix) and report.endswith('```\n'),'report-framing')
    result=json.loads(report[len(prefix):-4]);require(set(result)=={'errors','summary'},'report-schema')
    return result

def consume(obj,report):
    try:
        parsed=parse(report);expected={'errors':[],'summary':summary(obj,True)}
        require(parsed==expected,'report-or-decision-altered')
        return {'status':'ACCEPT','summary':expected['summary']}
    except (ValueError,KeyError,TypeError,IndexError,json.JSONDecodeError) as e:
        return {'status':'FAILED_CONTROL','error':str(e)}

def pipeline(obj):
    decision=finalize(obj);report=render(decision);consumed=consume(obj,report)
    return decision,report,consumed
