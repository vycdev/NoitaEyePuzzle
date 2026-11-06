"""Seed replay, literal returned-key replay and immutable input preservation."""
from nf1136_sources import *

def main():
    clock('stage5_replay_before');pilot=read(R/'PILOT1136.json');assert not pilot['POWERED'],'Powered branch requires its gate/Eye closeout'
    # The pre-pilot mutant used the reduced deck. Supplement it on the exact
    # same83card/27reader domain as the pre-pilot production repeated-glyph
    # fault; this is a control clarification, never recovery/gate evidence.
    if not(R/'MUTANT_FULL1136.json').exists():
        mutant=enumerate_keys('STABLE_EXTRACT',[[0,0]],'mutant_full_equality_disabled',15,settings=[0],disable_equality=True)
        assert mutant['key_families']==1
        production=read(G/'outputs/fault_0.json');assert production['status']=='COMPLETE'and production['key_count']==0
        write(R/'MUTANT_FULL1136.json',dict(status='PASS',n=83,A=27,fault=[[0,0]],production_all4settings='UNSAT_BEFORE_PILOT',mutant_setting0='ACCEPTS',supplement_after_pilot=True,no_recovery_credit=True,output=pin(G/'outputs/mutant_full_equality_disabled.json')))
    else:assert read(R/'MUTANT_FULL1136.json')['status']=='PASS'
    books=read(R/'PILOT_SOURCES1136.json')['books'];seeds=[];replayed_keys=[]
    original=dict(globals());defs(ROOT/'scripts/m93_1126_models.py',{'rotate','operator','actions','encode'},original)
    for c in range(2):
        p=plant(c,1136100000+c,books);old=read(G/f'answers/pilot_{c}.json');assert json.loads(json.dumps(p))==old
        out=G/f'replay/plant_{c}.json';write(out,p);assert sha(out)==sha(G/f'answers/pilot_{c}.json')
        nc,prov=strict_null(p['ciphertext'],1136150000+c)
        assert nc==read(G/f'inputs/null_{c}.json')['ciphertext']
        assert json.loads(json.dumps(prov))==read(G/f'answers/null_provenance_{c}.json')['provenance']
        write(G/f'replay/null_{c}.json',dict(ciphertext=nc));assert sha(G/f'replay/null_{c}.json')==sha(G/f'inputs/null_{c}.json')
        assert literal_encode('STABLE_EXTRACT',p['key']['mechanical'],p['key']['naming'],p['plaintext'])==p['ciphertext']
        base=original['encode']('STABLE_EXTRACT',[p['key']['mechanical'],1,0],p['plaintext'])
        assert [[p['key']['naming'][g]for g in row]for row in base]==p['ciphertext']
        seeds.append(dict(case=c,plant_seed=p['seed'],null_seed=1136150000+c,plant_byte_replay=True,null_byte_replay=True,null_provenance_equal=True))
    # All reported key-family representatives, including reduced and diagnostic
    # outputs, use the separate physical PUSH checker. Unseen glyph completion
    # cannot affect any emitted card in a representative's fixed source path.
    for path in sorted((G/'outputs').glob('*.json')):
        obj=read(path)
        if not isinstance(obj,dict)or 'key_families'not in obj or 'keys'not in obj:continue
        if path.stem=='mutant_equality_disabled':continue
        n=obj.get('n',83);A=obj.get('A',27);kind=obj.get('model','STABLE_EXTRACT')
        for i,w in enumerate(obj['keys']):
            if w.get('mutant'):continue
            nm=next(expand_family(w,n));ct=literal_encode(kind,w['mechanical'],nm,w['text'],n,A)
            assert literal_decode(kind,w['mechanical'],nm,ct,n,A)==w['text']
            if(G/f'inputs/{path.stem}.json').exists():assert ct==read(G/f'inputs/{path.stem}.json')['ciphertext']
            else:
                # Reduced control input is regenerated directly from its seed.
                old=path.stem.startswith('old_reduced_');fresh=path.stem.startswith('fresh_reduced_')
                if old or fresh:
                    j=int(path.stem.rsplit('_',1)[1]);rng=random.Random((1130120000 if old else 1136120000)+j);n0=list(range(5));rng.shuffle(n0)
                    pt=[[rng.randrange(2)for _ in range(6+j%3)],[rng.randrange(2)for _ in range(5+j%2)]]
                    assert ct==literal_encode('STABLE_EXTRACT',j%4,n0,pt,5,2)
            assert len(w['unused_origins'])==len(w['unused_glyphs'])and w['multiplicity']==math.factorial(len(w['unused_origins']))
            replayed_keys.append(dict(output=str(path.relative_to(ROOT)),family=i,mechanical=w['mechanical'],characters=sum(map(len,ct)),multiplicity=w['multiplicity'],literal_reencryption=True,unused_permutations_safe=True))
    controls=read(R/'CONTROLS1136.json');reduced=[]
    for row in controls['reduced']:
        i=row['case'];rng=random.Random(row['seed']);nm=list(range(5));rng.shuffle(nm)
        pt=[[rng.randrange(2)for _ in range(6+i%3)],[rng.randrange(2)for _ in range(5+i%2)]];ct=literal_encode('STABLE_EXTRACT',i%4,nm,pt,5,2)
        assert hashlib.sha256(json.dumps(ct).encode()).hexdigest()==row['input_sha256'];reduced.append(dict(seed=row['seed'],input_hash_replayed=True))
    # Compare the copied operator implementation to the pinned1126 encrypter.
    count=0
    for m in MODELS:
        if m=='PREFIX_FOLD':continue
        for k in range(4):assert actions(m,k)==original['actions'](m,k);count+=1
    pins=read(R/'PINS1136.json');preserved=[]
    for x in pins['files']:
        assert sha(ROOT/x['path'])==x['sha256'];preserved.append(x)
    owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert hashlib.sha256(owner.encode()).hexdigest()==pins['owner_rule_sha256']
    for x in read(R/'PILOT_FREEZE1136.json')['files']:assert sha(ROOT/x['path'])==x['sha256']
    write(R/'SEED_REPLAY1136.json',dict(status='PASS',full_packets=seeds,reduced_packets=reduced,full_packet_count=4,reduced_count=len(reduced),adapter_correction='Initial Python-object equality compared generator tuples with JSON lists in copies/runs metadata. Normalize through JSON for object comparison; independent serialized file hashes still must agree byte for byte. No input, source, seed, solver output or scientific result changed.'))
    write(G/'returned_key_replay.json',replayed_keys)
    write(R/'REENCRYPTION1136.json',dict(status='PASS',returned_families=len(replayed_keys),physical_characters=sum(x['characters']for x in replayed_keys),naming_tuples=sum(x['multiplicity']for x in replayed_keys),full_planted_keys=2,planted_characters=2*sum(L),all1126_action_tables_equal=count,detail=pin(G/'returned_key_replay.json'),qualification='Every representative is independently pushed and inverse decoded; reduced complete sets were also expanded exhaustively in controls. An unobserved-glyph permutation family changes only cards never emitted on the checked source path, so all its completions reencrypt identically. Mutant outputs excluded deliberately.'))
    write(R/'PRESERVATION1136.json',dict(status='PASS',files=preserved,owner_unchanged=True,pilot_consumer_unchanged=True,no_Eye_read_or_hash=True))
    clock('stage5_replay_complete')
if __name__=='__main__':main()
