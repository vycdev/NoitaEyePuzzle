"""Independent literal reencryption, seed replay and exact integer recount."""
from ks1119_evaluate import *
def replay_record(f,m,ct,key):
    f.write(' '.join(map(str,[m['n'],m['A'],m['m'],m['s'],len(m['edges']),len(ct)]))+'\n')
    for e in m['edges']:f.write(' '.join(map(str,e))+'\n')
    f.write(' '.join(map(str,key['inverse_naming']))+'\n'+' '.join(map(str,key['h']))+'\n')
    for row in ct:f.write(str(len(row))+' '+' '.join(map(str,row))+'\n')
def verify():
    clock('stage5_verify_before');base=read(R/'PINS1119.json');changed=[]
    for p in base['files']:assert sha(ROOT/p['path'])==p['sha256'],p['path']
    owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert hashlib.sha256(owner.encode()).hexdigest()==base['owner_gate_sha256']
    frozen=read(R/'PILOT_FREEZE1119.json')
    for k in ['solver','binary','source_law']:assert sha(ROOT/frozen[k]['path'])==frozen[k]['sha256']
    records=[];controls=read(R/'CONTROLS1119.json');old=read(ROOT/'results/kshare_1116_20261106/CONTROLS1116.json')
    for i,row in enumerate(controls['reduced']):
        m=old['reduced'][i]['model'];ct=old['reduced'][i]['packet']
        for which in ['on','off']:
            r=read(ROOT/row[which]['output']['path']);assert len(expand(m,r,ct))==row['keys'];records.extend((m,ct,k)for k in r['keys'])
        ct=[r[:2+i%3]for r in ct];r=read(ROOT/row['window']['output']['path']);records.extend((m,ct,k)for k in r['keys'])
    for row in controls['supplied_key']:
        a=read(ROOT/row['fixture']['path']);r=read(ROOT/row['result']['output']['path']);records.extend((a['model'],a['ciphertext'],k)for k in r['keys'])
    members={r['uid']:r['model']for r in read(R/'MEMBERS1119.json')};seal=read(R/'PILOT_INPUT_SEAL1119.json');outputs=read(R/'PILOT_OUTPUT_SEAL1119.json');counts=[]
    for row in outputs['rows']:
        for k in ['input','output']:assert sha(ROOT/row['result'][k]['path'])==row['result'][k]['sha256']
        r=read(ROOT/row['result']['output']['path']);ct=read(ROOT/seal['cases'if row['kind']=='plant'else'nulls'][row['case']]['packet']['path'])['ciphertext'];ct=[r[:row['W']]for r in ct]if row['W']else ct;m=members[row['uid']];count=exact_keys(m,ct,r)
        assert sum(p['visited']for p in r['profile'])==r['nodes']
        assert sum(p['legal']-p['naming_branches']-p['map_branches']for p in r['profile'])==r['canonical_leaves']
        if r['status']in ['COMPLETE','EMPTY']:assert sum(p['children']for p in r['profile'])==r['nodes']-1
        else:assert sum(p['children']for p in r['profile'])>=r['nodes']-1
        records.extend((m,ct,k)for k in r['keys']);counts.append(dict(arm=row['arm'],W=row['W'],kind=row['kind'],case=row['case'],uid=row['uid'],status=r['status'],complete_key_count=count if r['status']in ['COMPLETE','EMPTY']else None,found_key_lower_bound=count))
    # Every engineering leaf, including any new formerly-capped completions.
    engineering_recounts=[]
    for row in read(R/'ENGINEERING1119.json')['calls']:
        r=read(ROOT/row['output']['path']);txt=(ROOT/row['old']['input']['path']).read_text().split();at=14+2*int(txt[4]);B=int(txt[at]);at+=1;ct=[]
        for b in range(B):ln=int(txt[at]);at+=1;ct.append(list(map(int,txt[at:at+ln])));at+=ln
        count=exact_keys(members[row['uid']],ct,r);engineering_recounts.append(dict(kind=row['kind'],case=row['case'],uid=row['uid'],status=r['status'],complete_key_count=count if r['status']in ['COMPLETE','EMPTY']else None,found_key_lower_bound=count))
        records.extend((members[row['uid']],ct,k)for k in r['keys'])
    # Inherited complete pilot calls have no keys in1116; explicitly check all.
    assert all(not read(ROOT/r['output']['path'])['keys']for r in controls['inherited_complete'])
    for packet in seal['cases']:
        a=read(ROOT/packet['answer']['path']);records.append((a['model'],a['ciphertext'],dict(inverse_naming=inverse(a['naming']),h=a['h'])))
        result=read(G/f'calls/truth_witness{packet["case"]}.json');records.extend((a['model'],a['ciphertext'],k)for k in result['keys'])
    write(R/'RECOUNT1119.json',dict(status='PASS',calls=counts,engineering=engineering_recounts,method='Exact Python integer factorial(unobserved glyphs)*3^(unused letters) per canonical physical leaf; SAT/capped totals are lower bounds only. Native floating counts are previews.'))
    inp=G/'literal_replay.txt'
    with inp.open('w')as f:
        f.write(str(len(records))+'\n')
        for m,ct,key in records:replay_record(f,m,ct,key)
    subprocess.run(['clang++','-O2','-std=c++17',str(ROOT/'scripts/ks1116_literal.cpp'),'-o',str(G/'literal')],check=True)
    replay=json.loads(subprocess.check_output([str(G/'literal'),str(inp)],text=True));write(R/'INDEPENDENT_REPLAY1119.json',dict(**replay,input=pin(inp),source=pin(ROOT/'scripts/ks1116_literal.cpp'),binary=pin(G/'literal'),scope='Every reported reduced, supplied-key, window witness, engineering and pilot leaf; all four true plants and supplied-key witnesses. Independent swap-then-rotate literal arrays.'))
    sources=read(R/'SOURCES1119.json');books=[r['book']for r in sources['books']]
    for source in sources['books']:
        for k in ['raw','normalized']:assert sha(ROOT/source[k]['path'])==source[k]['sha256']
    seeds=[]
    for i,packet in enumerate(seal['cases']):
        clock('stage5_seed_replay_before',case=i);a=read(ROOT/packet['answer']['path'])
        # Independent source provenance: concatenate the disclosed intervals.
        for b in range(9):
            pos=0;chars=''
            for w in sorted((w for w in a['source']['windows']if w['body']==b),key=lambda w:w['body_start']):
                assert w['body_start']==pos;source=(G/f"books/A27_{w['book']}.txt").read_text();chars+=source[w['offset']:w['offset']+w['length']];pos+=w['length']
            assert pos==L[b]and chars==''.join(ABC[v]for v in a['plaintext'][b])
        rebuild=fragmented(a['model'],a['seed'],books);rebuild['member_uid']=random.Random(a['seed']).choice(IDS)
        assert (json.dumps(rebuild,indent=2,sort_keys=True)+'\n').encode()==(ROOT/packet['answer']['path']).read_bytes(),'Planted answer bytes differ'
        child,cert=strict_null(rebuild['ciphertext'],1119250000+i);oldnull=read(ROOT/seal['nulls'][i]['packet']['path']);assert list(map(len,child))==L and all(collections.Counter(x)==collections.Counter(y)for x,y in zip(rebuild['ciphertext'],child));assert all(lcp(child[x],child[y])==k for x,y,k in TREE)and [x==y for x,y in zip(child[0][:49],child[1][:49])]==MASK;assert not any(x==y for row in child for x,y in zip(row,row[1:]));assert child==oldnull['ciphertext']and json.dumps(cert,sort_keys=True)==json.dumps(oldnull['certificate'],sort_keys=True)
        seeds.append(dict(case=i,plant_exact=True,null_exact=True,history_exact=True,changes=cert['changes'],characters=sum(L)))
    write(R/'SEED_REPLAY1119.json',dict(status='PASS',plants=4,nulls=4,characters=4*sum(L),rows=seeds,source_hashes_exact=True,new_draws=0))
    clock('stage5_verify_complete',keys=replay['keys'],characters=replay['characters'],seed_plants=4,seed_nulls=4)
if __name__=='__main__':verify()
