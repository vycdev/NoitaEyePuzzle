"""Replay owned puzzle seeds and literal keys; write compact closeout evidence."""
from kc1152_campaign import *
def main():
    clock('stage6_replay_before');check_freeze();ns=source_api();source_rows=[];key_rows=[];null_rows=[]
    for kind,base in [('pilot',1152100000),('gate',1152400000)]:
        for i in range(4):
            truth=read(G/f'answers/{kind}{i}.json');src=truth['source'];fresh=ns['packet']('A27',src['book'],base+i,False)
            assert fresh==src and ns['provenance'](src)==1027
            rng=random.Random(base+i+10000);w=[rng.randrange(27),rng.randrange(27)];q=list(range(83))
            for c in sorted({color('BLOCK3',y) for y in range(83)}):
                group=[p for p in range(83) if color('BLOCK3',p)==c];shuffled=group[:];rng.shuffle(shuffled)
                for y,p in zip(group,shuffled):q[y]=p
            assert w==truth['word'] and q==truth['q']
            ct=read(G/f'inputs/{kind}{i}.json')['ciphertext'];assert physical(src['plaintext'],w,q)==ct
            result=read(G/f'outputs/{kind}{i}.json');assert len(result['keys'])==1
            selected=result['keys'][0];assert physical(selected['plaintext'],selected['word'],selected['q'])==ct
            assert selected['plaintext']==src['plaintext']
            source_rows.append(dict(kind=kind,case=i,source_seed=base+i,book=src['book'],source_characters=1027,source_replay=True,key_replay=True,input=pin(G/f'inputs/{kind}{i}.json')))
            key_rows.append(dict(kind=kind,case=i,planted_and_selected_physical_reencryption=True,characters=2054,exact_plaintext=True))
            null_rows.append(audit_null(kind,i,ct))
    eye=read(R/'EYE_VERDICT1152.json');ct=read(G/'inputs/Eye.json')['ciphertext']
    for i in range(4):null_rows.append(audit_null('Eye',i,ct))
    rates=read(R/'RANDOM_RATES1152.json')
    for group in rates['rows']:
        # Seed replay only, no second search or regrading of the capped call.
        samples=[random_packet_for_replay(r['seed'],group['kind']=='opening_conditioned') for r in group['rows']]
        assert len(samples)==64 and all(list(map(len,x))==L for x in samples)
    # Verify pre-plant procedural seals against final output bytes.
    seal=read(R/'GATE_OUTPUT_SEAL1152.json')
    for row in seal['rows']+seal['nulls']:assert pin(ROOT/row['output']['path'])==row['output']
    write(R/'REPLAY1152.json',dict(status='PASS',source_seeds=source_rows,source_characters=8216,selected_and_planted_key_replays=key_rows,physical_reencrypted_characters=16432,strict_nulls=null_rows,strict_null_count=12,random_input_seed_replays=128,gate_output_seals_unchanged=True,decoder_frozen_pins_unchanged=True,Eye_original_imports=eye['original_Eye_imports'],repeat_Eye_solver_calls=0,scope='Separate physical card implementation and source-seed replay by the same executor; no independent-human or OS-enforced blinding claim. Capped iid call not retried.'))
    manifest=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
    write(R/'GENERATED_MANIFEST1152.json',dict(files=manifest,total_bytes=sum(p['bytes'] for p in manifest),regenerate='PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/kc1152_stage0.py; declare routes as DECLARATIONS1152 including pre-count BLOCK3extension; kc1152_count.py --controls; kc1152_count.py; kc1152_k0count.py; kc1152_supplement.py; kc1152_campaign.py build/freeze; commit/push; pilot; gate; kc1152_eye.py freeze; commit/push; run; kc1152_close.py. Fresh-run guards intentionally reject overwriting original inputs/outputs; use a separately reviewed owned destination to reproduce without touching original evidence.',dependencies='Python3.12, python-sat(Glucose4), numpy, clang++17; one numerical worker and one library thread; no packages installed.',all_writes_owned=True))
    clock('stage6_replay_checkpoint',source_characters=8216,physical_reencrypted_characters=16432,strict_nulls=12)
def random_packet_for_replay(seed,conditioned):
    from kc1152_eye import random_packet
    x=random_packet(seed,conditioned);assert x==random_packet(seed,conditioned);return x
def audit_null(kind,i,parent):
    stem=f'{kind}_null{i}';ip=G/f'inputs/{stem}.json';op=G/f'outputs/{stem}.json';cp=G/f'outputs/{stem}_cert.json'
    child=read(ip)['ciphertext'];cert=read(cp);framing(child)
    changed=0
    for b,(old,new) in enumerate(zip(parent,child)):
        assert collections.Counter(old)==collections.Counter(new)
        assert new[:OPEN[b]+1]==old[:OPEN[b]+1]
        assert all(x!=y for x,y in zip(new,new[1:]));changed+=sum(x!=y for x,y in zip(old,new))
    assert changed>0 and cert['label']=='NULL_CERTIFIED'
    def pat(row):
        seen={};return [seen.setdefault(x,len(seen)) for x in row]
    for w in cert['witnesses']:
        b,c=w['body_pair'];s,t=w['starts'];n=w['length'];left=child[b][s:s+n];right=child[c][t:t+n]
        assert pat(left)==pat(right) and n-len(set(left))==w['repeat_strength']
        assert sum(x==y for x,y in zip(left,right))==w['literal']
    if kind!='Eye':
        for b,s,c,t,n in read(G/f'inputs/{kind}{i}_meta.json')['pairs']:assert pat(child[b][s:s+n])==pat(child[c][t:t+n])
    assert read(op)['status']=='UNSAT'
    return dict(kind=kind,case=i,seed=cert['seed'],changed_cells=changed,histograms=True,openings_and_forks=True,no_doubles=True,parent_isomorph_witnesses=len(cert['witnesses']),output=pin(op),certificate=pin(cp))
if __name__=='__main__':main()
