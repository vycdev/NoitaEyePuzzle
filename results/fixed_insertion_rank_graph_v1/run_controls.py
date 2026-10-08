import hashlib, importlib.util, itertools, json, random
from pathlib import Path
ROOT=Path('results/fixed_insertion_rank_graph_v1')
SRC=Path('results/fixed_insertion_exact_v2/solver.py')
PIN='7bff47c0645e1580ad8e5e3ffc671c08e45b44c99748a9a300631fdf75461d86'
assert hashlib.sha256(SRC.read_bytes()).hexdigest()==PIN
spec=importlib.util.spec_from_file_location('pure_solver', SRC)
mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
N=83; K=41; LENGTHS=[98,102,117,101,136,123,118,119]
ALPH='ABCDEFGHIJKLMNOPQRSTUVWXYZ'

def encrypt(deck, key, plain):
    d=list(deck); out=[]
    for ch in plain:
        r=key[ch]; c=d[r]; out.append(c); d.pop(r); d.insert(K,c)
    return out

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
# Six plants: two per alphabet size; one seeded shuffled deck/key and two reset bodies each.
positive_seeds=list(range(2026100750,2026100756))
for idx,seed in enumerate(positive_seeds):
    rng=random.Random(seed); m=[20,20,26,26,30,30][idx]
    deck=list(range(N)); rng.shuffle(deck)
    chars=list(ALPH[:m]); pool=[r for r in range(N) if r!=K]; rng.shuffle(pool)
    key={'A':K}; key.update({ch:r for ch,r in zip(chars[1:],pool[:m-1])})
    li=(2*idx)%len(LENGTHS); lens=[LENGTHS[li],LENGTHS[(li+1)%len(LENGTHS)]]
    bodies=[]
    for ln in lens:
        bodies.append('A'+''.join(rng.choice(chars) for _ in range(ln-1)))
    ciphers=[encrypt(deck,key,p) for p in bodies]
    assert ciphers[0][0]==ciphers[1][0]
    labels,verts,adj,certs,clique=graph_for(ciphers)
    true=planted_true_ranks(deck,key,bodies)
    pivot=ciphers[0][0]; side={lab:int(deck.index(lab)<K) for lab in range(N) if lab!=pivot}
    for cb in ciphers:
        d=list(deck); labs,forms=mod.exprs(cb,N)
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
    controls.append({'kind':'positive','seed':seed,'N':N,'k':K,'alphabet_size':m,'initial_deck':deck,'rank_key':key,'plaintext_bodies':bodies,'ciphertext_bodies':ciphers,'body_lengths':lens,'common_first_cipher_label':ciphers[0][0],'true_event_ranks':true,'eligible_event_count':sum(len(v['events']) for v in verts),'deduplicated_row_count':len(verts),'edge_count':sum(map(len,adj))//2,'greedy_clique':clique,'clique_lower_bound':len(clique),'clique_le_m':len(clique)<=m,'vertices':verts,'adjacency_hex':hex_adjacency(adj),'edge_certificates':certs})
# Six iid-null tape controls; 8 supplied lengths are used cyclically as paired bodies.
negative_seeds=list(range(2026100760,2026100766))
for idx,seed in enumerate(negative_seeds):
    rng=random.Random(seed); first=0
    li=(2*idx)%len(LENGTHS); lens=[LENGTHS[li],LENGTHS[(li+1)%len(LENGTHS)]]
    ciphers=[]
    for ln in lens: ciphers.append([first]+[rng.randrange(N) for _ in range(ln-1)])
    labels,verts,adj,certs,clique=graph_for(ciphers)
    controls.append({'kind':'negative_iid_uniform','seed':seed,'N':N,'cipher_bodies':ciphers,'body_lengths':lens,'common_first_cipher_label':first,'eligible_event_count':sum(len(v['events']) for v in verts),'deduplicated_row_count':len(verts),'edge_count':sum(map(len,adj))//2,'greedy_clique':clique,'clique_lower_bound':len(clique),'vertices':verts,'adjacency_hex':hex_adjacency(adj),'edge_certificates':certs})
summary=[]
for c in controls:
    summary.append({k:c[k] for k in ('kind','seed','body_lengths','common_first_cipher_label','eligible_event_count','deduplicated_row_count','edge_count','greedy_clique','clique_lower_bound') if k in c} | ({'alphabet_size':c['alphabet_size'],'clique_le_m':c['clique_le_m']} if c['kind']=='positive' else {}))
(ROOT/'controls.json').write_text(json.dumps(controls,separators=(',',':'))+'\n',encoding='utf-8')
(ROOT/'REPORT.json').write_text(json.dumps({'status':'PASS_SYNTHETIC_GRAPH_CALIBRATION','source_sha256':PIN,'scope':'generated controls only','method':'exact pairwise subset-sum edges; independent DP verification; deterministic greedy multistart clique, no global maximum claim','positive_true_rank_edge_check':'all claimed edges separated every represented planted event rank','summary':summary},indent=2)+'\n',encoding='utf-8')
print(json.dumps(summary,indent=2))


