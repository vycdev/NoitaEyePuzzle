"""Independent literal replay, frozen seed reconstruction and exact recount."""
from ks1116_evaluate import *
def replay_record(f,m,ct,key):
    f.write(' '.join(map(str,[m['n'],m['A'],m['m'],m['s'],len(m['edges']),len(ct)]))+'\n')
    for e in m['edges']:f.write(' '.join(map(str,e))+'\n')
    f.write(' '.join(map(str,key['inverse_naming']))+'\n'+' '.join(map(str,key['h']))+'\n')
    for row in ct:f.write(str(len(row))+' '+' '.join(map(str,row))+'\n')
def verify():
    clock('stage5_verify_before');base=read(R/'PINS1116.json')
    for p in base['files']:assert sha(ROOT/p['path'])==p['sha256'],p['path']
    owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert hashlib.sha256(owner.encode()).hexdigest()==base['owner_gate_sha256']
    frozen=read(R/'PILOT_FREEZE1116.json')
    for name in ['solver','binary']:assert sha(ROOT/frozen[name]['path'])==frozen[name]['sha256']
    supplement=read(R/'MAP_UNSHARED_SUPPLEMENT1116.json');assert supplement['status']=='PASS'and supplement['comparisons']==16
    controls=read(R/'CONTROLS1116.json');records=[]
    for r in controls['reduced']:
        actual=read(ROOT/r['result']['output']['path']);m=r['model'];ct=r['packet'];assert len(expand(m,actual,ct))==r['legal_keys'];records.extend((m,ct,k)for k in actual['keys'])
    for r in controls['supplied_key']:
        source=read(ROOT/r['artifact']['path']);records.extend((source['model'],source['ciphertext'],k)for k in source['result']['keys'])
    seal=read(R/'PILOT_INPUT_SEAL1116.json');outputs=read(R/'PILOT_OUTPUT_SEAL1116.json');members={m['uid']:m['model']for m in read(R/'MEMBERS1116.json')};recounts=[]
    for row in outputs['rows']:
        for k in ['input','output']:
            p=row['result'][k];assert sha(ROOT/p['path'])==p['sha256']
        r=read(ROOT/row['result']['output']['path']);ct=read(ROOT/seal['cases'if row['kind']=='plant'else'nulls'][row['case']]['packet']['path'])['ciphertext'];m=members[row['uid']];count=exact_keys(m,ct,r)
        assert sum(p['visited']for p in r['profile'])==r['nodes']
        assert sum(p['legal']-p['naming_branches']-p['map_branches']for p in r['profile'])==r['canonical_leaves']
        if r['status']!='CAPPED':assert sum(p['children']for p in r['profile'])==r['nodes']-1
        else:assert sum(p['children']for p in r['profile'])>=r['nodes']-1
        records.extend((m,ct,k)for k in r['keys']);recounts.append(dict(kind=row['kind'],case=row['case'],uid=row['uid'],status=r['status'],exact_key_total=count if r['status']!='CAPPED'else None,partial_key_lower_bound=count,canonical_leaves=r['canonical_leaves']))
    for packet in seal['cases']:
        a=read(ROOT/packet['answer']['path']);records.append((a['model'],a['ciphertext'],dict(inverse_naming=inverse(a['naming']),h=a['h'])))
    write(R/'RECOUNT1116.json',dict(status='PASS',rows=recounts,call_count=len(recounts),count_convention='Exact Python integer sum of factorial(unobserved glyphs)*K^(unused letters) for every canonical physical leaf. Native floating totals are previews. Capped calls have lower bounds only. No complete total is inferred from Knuth estimates.'))
    inp=G/'literal_replay.txt'
    with inp.open('w')as f:
        f.write(str(len(records))+'\n')
        for m,ct,k in records:replay_record(f,m,ct,k)
    subprocess.run(['clang++','-O2','-std=c++17',str(ROOT/'scripts/ks1116_literal.cpp'),'-o',str(G/'literal')],check=True)
    physical=json.loads(subprocess.check_output([str(G/'literal'),str(inp)],text=True));write(R/'INDEPENDENT_REPLAY1116.json',dict(**physical,input=pin(inp),source=pin(ROOT/'scripts/ks1116_literal.cpp'),binary=pin(G/'literal'),includes='Every emitted reduced/control key, all pilot leaf representatives, four supplied full-size controls and four fresh true plant witnesses. Independent literal swap-then-rotate physical arrays.'))
    # Reconstruct source draws byte-for-byte without a new freshness audit or
    # network download. Original normalized source bytes are frozen inputs.
    source=read(R/'SOURCES1116.json');books=[q['book']for q in source['books']]
    for q in source['books']:
        for k in ['raw','normalized']:assert sha(ROOT/q[k]['path'])==q[k]['sha256']
    seeds=[]
    for case,packet in enumerate(seal['cases']):
        clock('stage5_seed_replay_before',case=case);original=read(ROOT/packet['answer']['path']);rebuild=natural_pool(original['model'],original['seed'],books);rebuild['member_uid']=original['member_uid'];rebuild['catalogue_rank']=original['catalogue_rank']
        # JSON objects stringify book-ID keys. Compare the exact frozen bytes,
        # including their original serialization order, instead of Python types.
        serialized=(json.dumps(rebuild,indent=2,sort_keys=True)+'\n').encode()
        assert serialized==(ROOT/packet['answer']['path']).read_bytes(),'Regenerated planted answer bytes differ'
        parent=read(ROOT/packet['packet']['path'])['ciphertext'];assert parent==rebuild['ciphertext'];null,cert=strict_null(parent,1116250000+case);old=read(ROOT/seal['nulls'][case]['packet']['path']);assert null==old['ciphertext']and json.dumps(cert,sort_keys=True)==json.dumps(old['certificate'],sort_keys=True)
        seeds.append(dict(case=case,plant_seed=original['seed'],null_seed=1116250000+case,plant_exact=True,null_exact=True,rejection_history_exact=True,characters=sum(L),null_changes=cert['changes']))
    write(R/'SEED_REPLAY1116.json',dict(status='PASS',rows=seeds,source_hashes_exact=True,plants=4,nulls=4,characters=4*sum(L),new_draws=0))
    clock('stage5_verify_complete',literal_keys=physical['keys'],literal_characters=physical['characters'],seed_plants=4,seed_nulls=4)
if __name__=='__main__':verify()
