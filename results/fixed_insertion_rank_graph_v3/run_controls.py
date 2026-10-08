import hashlib, importlib.util, itertools, json, random
from pathlib import Path
ROOT=Path('results/fixed_insertion_rank_graph_v3')
SRC=Path('results/fixed_insertion_exact_v2/solver.py')
PIN='7bff47c0645e1580ad8e5e3ffc671c08e45b44c99748a9a300631fdf75461d86'
assert hashlib.sha256(SRC.read_bytes()).hexdigest()==PIN
spec=importlib.util.spec_from_file_location('pure_solver', SRC)
mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
N=83; K=41; LENGTHS=[98,102,117,101,136,123,118,119]
ALPH='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123'

def encrypt(deck, key, plain):
    d=list(deck); out=[]
    for ch in plain:
        r=key[ch]; c=d[r]; out.append(c); d.pop(r); d.insert(K,c)
    return out


def preflight_all_menus():
    plans=[]
    pos_seeds=list(range(2026100750,2026100756))
    null_seeds=list(range(2026100760,2026100766))
    ms=[20,20,26,26,30,30]
    for idx,seed in enumerate(pos_seeds):
        rng=random.Random(seed); m=ms[idx]
        deck=list(range(N)); rng.shuffle(deck)
        chars=list(ALPH[:m]); assert len(chars)==m
        ranks=rng.sample(range(N),m); key=dict(zip(chars,ranks))
        assert len(key)==m and len(set(key.values()))==m
        bodies=['A'+''.join(rng.choice(chars) for _ in range(ln-1)) for ln in LENGTHS]
        ciphers=[encrypt(deck,key,b) for b in bodies]
        plans.append(('positive',seed,m,bodies,ciphers,key,deck))
    for seed in null_seeds:
        rng=random.Random(seed); ciphers=[[0]+[rng.randrange(N) for _ in range(ln-1)] for ln in LENGTHS]
        plans.append(('negative_iid_uniform',seed,None,None,ciphers,None,None))
    assert len(plans)==12
    assert [p[1] for p in plans if p[0]=='positive']==pos_seeds
    assert [p[2] for p in plans if p[0]=='positive']==ms
    assert [p[1] for p in plans if p[0]=='negative_iid_uniform']==null_seeds
    for kind,seed,m,bodies,ciphers,key,deck in plans:
        assert len(LENGTHS)==8 and sum(LENGTHS)==914
        assert len(ciphers)==8 and len({len(x) for x in ciphers})==8
        assert [len(x) for x in ciphers]==LENGTHS
        assert len({x[0] for x in ciphers})==1
        if kind=='positive':
            assert len(key)==m and len(set(key.values()))==m
            assert all(b[0]=='A' and set(b)<=set(key) for b in bodies)
            assert sorted(deck)==list(range(N))
        else:
            assert all(x[0]==0 for x in ciphers)
    return plans

PREFLIGHT_PLANS=preflight_all_menus()

def ref_edge_possible(d):
    # Exact subset-sum DP over abs coefficients: signed sum zero iff half total is reachable.
    weights=[abs(x) for x in d]; total=sum(weights)
    if total % 2: return False
    reach={0}
    for w in weights: reach |= {x+w for x in tuple(reach)}
    return total//2 in reach

def graph_for(cipher_bodies):
    event_rows=[]; byrow={}
    for bi,cb in enumerate(cipher_bodies):
        labels,forms=mod.exprs(cb,N)
        for t,f in enumerate(forms):
            if f is None: continue
            a,co=f
            assert 2*a+sum(co.values())==N-1
            row=tuple(co.get(label,0) for label in labels)
            item={'body':bi,'time':t,'cipher_label':cb[t]}
            byrow.setdefault(row,[]).append(item)
    rows=sorted(byrow)
    vertices=[{'id':i,'coefficients_nonzero':[[j,v] for j,v in enumerate(row) if v], 'events':byrow[row]} for i,row in enumerate(rows)]
    adj=[set() for _ in rows]
    certificates=[]
    for i in range(len(rows)):
        for j in range(i+1,len(rows)):
            d=tuple(a-b for a,b in zip(rows[i],rows[j]))
            total=sum(map(abs,d)); possible=ref_edge_possible(d)
            if not possible:
                adj[i].add(j); adj[j].add(i)
                certificates.append({'u':i,'v':j,'difference_nonzero':[[p,x] for p,x in enumerate(d) if x], 'abs_sum':total,'half_target':None if total%2 else total//2,'edge':True})
    # Independent verifier: bitset subset-sum, distinct from the set-based DP above.
    for cert in certificates:
        target=cert['abs_sum']//2
        reach=1
        for _,value in cert['difference_nonzero']:
            weight=abs(value); reach |= reach << weight
        assert not ((reach >> target) & 1), ('edge certificate failed independent bitset DP',cert['u'],cert['v'])
    # Greedy multistart exactly as frozen in STARTED.
    best=[]
    for start in range(len(rows)):
        clique=[start]; candidates=set(adj[start])
        while candidates:
            v=min(candidates,key=lambda z:(-sum(1 for w in adj[z] if w in candidates),z))
            clique.append(v); candidates.intersection_update(adj[v])
        if len(clique)>len(best) or (len(clique)==len(best) and clique<best): best=clique
    return labels,vertices,adj,certificates,best

def hex_adjacency(adj):
    return [format(sum(1<<v for v in ns),'x') for ns in adj]

def planted_true_ranks(initial, key, bodies):
    result=[]
    for bi,plain in enumerate(bodies):
        d=list(initial); ranks=[]
        for ch in plain:
            r=key[ch]; c=d[r]; ranks.append(r); d.pop(r); d.insert(K,c)
        result.append(ranks)
    return result

controls=[]
# Six plants: two per alphabet size; one seeded shuffled deck/key and eight common-reset bodies each.
positive_seeds=list(range(2026100750,2026100756))
for idx,seed in enumerate(positive_seeds):
    rng=random.Random(seed); m=[20,20,26,26,30,30][idx]
    deck=list(range(N)); rng.shuffle(deck)
    chars=list(ALPH[:m]); assert len(chars)==m
    ranks=rng.sample(range(N),m); key=dict(zip(chars,ranks))
    assert len(key)==m and len(set(key.values()))==m
    lens=list(LENGTHS)
    bodies=[]
    for ln in lens:
        bodies.append('A'+''.join(rng.choice(chars) for _ in range(ln-1)))
    assert len(lens)==8 and lens==LENGTHS and sum(lens)==914
    ciphers=[encrypt(deck,key,p) for p in bodies]
    assert len(ciphers)==8 and len({cb[0] for cb in ciphers})==1
    labels,verts,adj,certs,clique=graph_for(ciphers)
    true=planted_true_ranks(deck,key,bodies)
    pivot=ciphers[0][0]; first_rank=key[bodies[0][0]]
    post_first=list(deck); post_first.pop(first_rank); post_first.insert(K,pivot)
    side={lab:int(post_first.index(lab)<K) for lab in range(N) if lab!=pivot}
    for cb in ciphers:
        d=list(post_first); labs,forms=mod.exprs(cb,N)
        for t,(c,f) in enumerate(zip(cb,forms)):
            literal_rank=d.index(c)
            if f is not None:
                a,co=f; affine_rank=a+sum(v*side[lab] for lab,v in co.items())
                assert affine_rank==literal_rank,(seed,t,affine_rank,literal_rank)
            d.pop(literal_rank); d.insert(K,c)
    # Every graph edge must separate planted ranks for any two represented event rows.
    def true_rank_for_event(e): return true[e['body']][e['time']]
    for edge in certs:
        ru={true_rank_for_event(e) for e in verts[edge['u']]['events']}
        rv={true_rank_for_event(e) for e in verts[edge['v']]['events']}
        assert len(ru)==len(rv)==1 and next(iter(ru))!=next(iter(rv)), (seed,edge['u'],edge['v'])
    controls.append({'kind':'positive','seed':seed,'N':N,'k':K,'alphabet_size':m,'initial_deck':deck,'rank_key':key,'plaintext_bodies':bodies,'ciphertext_bodies':ciphers,'body_lengths':lens,'body_count':len(lens),'total_body_events':sum(lens),'common_first_cipher_label':ciphers[0][0],'true_event_ranks':true,'eligible_event_count':sum(len(v['events']) for v in verts),'deduplicated_row_count':len(verts),'edge_count':sum(map(len,adj))//2,'greedy_clique':clique,'clique_lower_bound':len(clique),'clique_le_m':len(clique)<=m,'vertices':verts,'adjacency_hex':hex_adjacency(adj),'edge_certificates':certs})
# Six iid-null tape controls; every case has all eight independently reset bodies.
negative_seeds=list(range(2026100760,2026100766))
for idx,seed in enumerate(negative_seeds):
    rng=random.Random(seed); first=0
    lens=list(LENGTHS)
    assert len(lens)==8 and lens==LENGTHS and sum(lens)==914
    ciphers=[]
    for ln in lens: ciphers.append([first]+[rng.randrange(N) for _ in range(ln-1)])
    assert len(ciphers)==8 and len({cb[0] for cb in ciphers})==1
    labels,verts,adj,certs,clique=graph_for(ciphers)
    controls.append({'kind':'negative_iid_uniform','seed':seed,'N':N,'cipher_bodies':ciphers,'body_lengths':lens,'body_count':len(lens),'total_body_events':sum(lens),'common_first_cipher_label':first,'eligible_event_count':sum(len(v['events']) for v in verts),'deduplicated_row_count':len(verts),'edge_count':sum(map(len,adj))//2,'greedy_clique':clique,'clique_lower_bound':len(clique),'vertices':verts,'adjacency_hex':hex_adjacency(adj),'edge_certificates':certs})
summary=[]
for c in controls:
    summary.append({k:c[k] for k in ('kind','seed','body_lengths','common_first_cipher_label','eligible_event_count','deduplicated_row_count','edge_count','greedy_clique','clique_lower_bound') if k in c} | ({'alphabet_size':c['alphabet_size'],'clique_le_m':c['clique_le_m']} if c['kind']=='positive' else {}))
(ROOT/'controls.json').write_text(json.dumps(controls,separators=(',',':'))+'\n',encoding='utf-8')
(ROOT/'REPORT.json').write_text(json.dumps({'status':'PASS_SYNTHETIC_GRAPH_CALIBRATION','source_sha256':PIN,'scope':'generated controls only','method':'exact pairwise subset-sum edges; independent DP verification; deterministic greedy multistart clique, no global maximum claim','positive_true_rank_edge_check':'all claimed edges separated every represented planted event rank','menu_assertions':{'body_count':8,'body_lengths':LENGTHS,'total_body_events':914},'summary':summary},indent=2)+'\n',encoding='utf-8')
print(json.dumps(summary,indent=2))


