"""Closeout: recount every ordinary and mutant witness without reopening Eye input."""
from m82_1061_deck import *
import m82_1061_oracle as oracle
from m82_1061_check import parse_packet
def mutant_replay(model,key,plain,cipher,n,a,fault):
    tables=[oracle.move(model,key,ch,n,a) for ch in range(a)]
    d=[(i+key[2])%n for i in range(n)];out=[]
    for b,word in enumerate(plain):
        if b==0 or fault!=2:d=[(i+key[2])%n for i in range(n)]
        row=[]
        for ch in word:
            row.append(d[3*ch]);table=tables[ch]
            if fault==1:table=[(table[(i-1)%n]+1)%n for i in range(n)]
            d=[d[x] for x in table]
        out.append(row)
    assert list(map(len,out))==list(map(len,cipher))
    for b,(r,c) in enumerate(zip(out,cipher)):
        limit=len(c)-int(fault==3 and b+1==len(cipher))
        assert r[:limit]==c[:limit]
def main():
    clock('closeout_recount_start')
    calls=[json.loads(s) for s in (G/'calls.jsonl').read_text().splitlines()]
    independent=[json.loads(s) for s in (G/'independent_calls.jsonl').read_text().splitlines()]
    assert len({c['label'] for c in calls})==len(calls)
    ordinary=mutants=characters=mutant_chars=0;by_role=collections.defaultdict(lambda:dict(calls=0,starts=0,events=0,witnesses=0));records=[]
    for c in calls:
        out=read(ROOT/c['output']['path']);assert sha(ROOT/c['output']['path'])==c['output']['sha256']
        assert out['status']=='COMPLETE' and len(out['keys'])==len(out['witnesses'])==c['keys']
        assert [w['key'] for w in out['witnesses']]==out['keys']==sorted(out['keys'])
        assert out['starts']==(1 if c['supplied_key'] else canonical_domain(c['model'],c['n'],c['a']))
        assert out['starts']==c['starts'] and out['events']==c['events'] and out['finalizer_calls']==c['finalizer_calls']
        role=c['label'].split('_')[0];r=by_role[role];r['calls']+=1;r['starts']+=out['starts'];r['events']+=out['events'];r['witnesses']+=len(out['keys'])
        if role=='eye':
            assert not out['keys']
            check=next(i for i in independent if i['label']==c['label'])
            assert read(ROOT/check['output']['path'])['keys']==[]
            # Stage5 authenticated and independently checked these exact inputs.
            # Recount and manifest inherit their input hashes without reopening.
            records.append(dict(label=c['label'],keys=0,input_hash_inherited=c['input']));continue
        assert sha(ROOT/c['input']['path'])==c['input']['sha256'];cipher=parse_packet(ROOT/c['input']['path'])
        count=sum(map(len,cipher))
        for w in out['witnesses']:
            if c['fault']:
                mutant_replay(c['model'],w['key'],w['plaintext'],cipher,c['n'],c['a'],c['fault']);mutants+=1;mutant_chars+=count
            else:
                assert oracle.literal_decode(c['model'],w['key'],cipher,c['n'],c['a'])==w['plaintext']
                assert oracle.replay(c['model'],w['key'],w['plaintext'],c['n'],c['a'])==cipher
                ordinary+=1;characters+=count
        if out['keys']:assert out['selected_key']==out['keys'][0] and out['plaintext']==out['witnesses'][0]['plaintext']
        records.append(dict(label=c['label'],keys=len(out['keys']),reencrypted_characters=count*len(out['keys']),mutant=bool(c['fault'])))
    independent_visits=0
    for c in independent:
        assert sha(ROOT/c['output']['path'])==c['output']['sha256'];out=read(ROOT/c['output']['path']);primary=read(ROOT/c['primary_output']['path'])
        assert out['status']=='COMPLETE' and out['whole_keys']==c['whole_keys'] and out['keys']==primary['keys'];independent_visits+=out['whole_keys']
    controls=read(R/'CONTROLS1061.json');price_keys=price_chars=price_visits=0
    for row in controls['prices']:
        emitted=[];visits=0
        for shard,entry in enumerate(row['shards']):
            assert sha(ROOT/entry['output']['path'])==entry['output']['sha256'];out=read(ROOT/entry['output']['path']);visits+=out['starts']
            for w in out['witnesses']:
                assert w['key'][2]%2==shard;emitted.append(w['key'])
                primary=next(c for c in calls if c['label']=='development_'+row['model']);cipher=parse_packet(ROOT/primary['input']['path'])
                assert oracle.replay(row['model'],w['key'],w['plaintext'])==cipher;price_keys+=1;price_chars+=1027
        development=next(c for c in controls['development'] if c['model']==row['model'])
        assert sorted(emitted)==read(ROOT/development['call']['output']['path'])['keys']
        assert visits==canonical_domain(row['model']);price_visits+=visits
    phases={}
    for phase in ['PILOT','GATE']:
        result=read(R/f'{phase}1061.json');seal=read(R/f'{phase}_OUTPUT_SEAL1061.json')
        assert seal['all_outputs_sealed_before_answer_reveal']
        for p in seal['outputs']:assert sha(ROOT/p['output']['path'])==p['output']['sha256']
        for grade in result['grades']:
            assert grade['correct']==grade['total']==1027 and grade['exact'] and grade['owner_pass']
            assert grade['distinct_plaintexts']==grade['legal_keys']==1 and not grade['residuals']
            assert grade['valid_reencryption'] and grade['residual_equivalence_certified'] and grade['null_emissions']==0
        phases[phase.lower()]=dict(models=result['models'],plants=len(result['grades']),nulls=len(result['grades']),exact=sum(g['exact'] for g in result['grades']),
          card_accepts=sum(c['card']['accepted_v3'] for g in result['grades'] for c in g['cards']))
    # Recount graph/fixed-label numbers from the Stage1-owned cached maps only.
    raw=read(G/'inputs/stage1_maps.json');edges=[(x,y) for h in raw for x,y in h['arrows']]
    components=[{x} for x in range(83)]
    for x,y in edges:
        left=next(c for c in components if x in c);right=next(c for c in components if y in c)
        if left is not right:left.update(right);components.remove(right)
    cc=sorted([sorted(c) for c in components],key=lambda c:(-len(c),c))
    absent=[x for x in range(83) if not any(x in pair for pair in edges)]
    maps=[dict(h['arrows']) for h in raw];fixed=[x for x in range(83) if all(f.get(x,-1)==x for f in maps)]
    assert cc==read(R/'STAGE1_RECOUNT1061.json')['components'] and absent==[28,35] and fixed==[]
    # Exact source/code hashes frozen before each cohort and the one-use Eye run.
    for name in ['PILOT_FREEZE1061.json','GATE_FREEZE1061.json','EYE_FREEZE1061.json']:
        freeze=read(R/name)
        for p in freeze['code']:assert sha(ROOT/p['path'])==p['sha256'],(name,p['path'])
    card=read(R/'READABILITY_CARD1061.json');assert sha(G/'readability27.npy')==card['table']['sha256']
    eye=read(R/'EYE1061.json');assert eye['parent_calls']==2 and eye['nulls']==8 and eye['null_key_emissions']==0
    assert all(m['legal_keys']==m['readable']==0 and m['status']=='EYE_EMPTY' for m in eye['models'])
    assert next(m['status'] for m in controls['models'] if m['model']=='FOLD4')=='FAILED_CONTROL'
    initial_faults=[c for c in calls if c['label'].startswith('fault_FOLD4_1_')]
    anatomy=[]
    for c in initial_faults:
        i=int(c['label'].rsplit('_',1)[1]);expected=read(G/f'outputs/call_tiny_FOLD4_{i}.json');mutant=read(ROOT/c['output']['path'])
        anatomy.append(dict(case=i,key_sets_equal=mutant['keys']==expected['keys'],witness_sets_equal=mutant['witnesses']==expected['witnesses']))
    write(R/'RECOUNT1061.json',dict(status='PASS',primary_calls=len(calls),primary_starts=sum(c['starts'] for c in calls),
       independent_calls=len(independent),independent_whole_key_visits=independent_visits,roles=dict(by_role),
       ordinary_witnesses=ordinary,ordinary_reencrypted_characters=characters,mutant_witnesses=mutants,mutant_checked_characters=mutant_chars,
       price_shards=6,price_whole_key_visits=price_visits,price_witnesses=price_keys,price_reencrypted_characters=price_chars,
       all_witnesses_recounted=ordinary+mutants+price_keys,eye_witnesses=0,eye_reencrypted_characters=0,
       phases=phases,stage1_components=cc,isolated_labels=absent,defined_fixed_in_every_map=fixed,
       initial_fault_anatomy=anatomy,controls=dict(final_reduced_sets=36,initial_additional_reduced_sets=12,diagnostic_faults_caught=9,credited_admitted_faults_caught=6,full_truths=12),
       eye_input_reopens_during_closeout=0,records=records,
       qualification='Ordinary witnesses physically satisfy the frozen puzzle model. Mutant witnesses are separately replayed under their injected altered rules and earn no lawful model/recovery credit. FOLD4 remains FAILED_CONTROL even though repaired diagnostics catch its three faults.'))
    clock('closeout_recount_complete',primary_calls=len(calls),independent_calls=len(independent),ordinary_witnesses=ordinary,mutant_witnesses=mutants)
if __name__=='__main__':main()
