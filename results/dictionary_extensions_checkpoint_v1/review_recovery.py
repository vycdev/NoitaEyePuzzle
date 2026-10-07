"""Independent full scalar decoding of saved constructed key-recovery witnesses."""
import hashlib
import json
import random
import sys
from datetime import datetime,timezone
from pathlib import Path

OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[1]
TRIAL=ROOT/'results/fixed_insertion_recovery_v1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(name,value):
    with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(value,f,indent=2);f.write('\n')

def scalar_decode(deck,k,key,cipher):
    inverse={v:ch for ch,v in key.items()};state=list(deck);text=[]
    for label in cipher:
        r=state.index(label)
        if r not in inverse:raise AssertionError('Emitted rank outside recovered character key')
        text.append(inverse[r])
        # Adjacent swaps are independent of the producer's pop/insert operation.
        while r<k:state[r],state[r+1]=state[r+1],state[r];r+=1
        while r>k:state[r],state[r-1]=state[r-1],state[r];r-=1
    return ''.join(text)

def main():
    selected=[TRIAL/a/n for a in ['attempt4','attempt5','attempt6'] for n in ['recover.py','STARTED.json','EXECUTION.json','RESULT.json']]
    selected += [ROOT/'results/fixed_insertion_root_v1/RESULT.json',ROOT/'results/fixed_insertion_root_v1/STARTED.json',
        ROOT/'results/fixed_insertion_design_v1/attempt_03/STARTED.json',ROOT/'results/fixed_insertion_design_v1/attempt_03/COMPLETION.json']
    save('RECOVERY_REVIEW_STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),'source_sha256':sha(Path(__file__)),
        'pins':{p.relative_to(ROOT).as_posix():sha(p) for p in selected},
        'menu':'Three saved fixed eight-plant trials: source pins, identical generated targets, scalar adjacent-swap decoding for every MATCH, used-character injectivity and full permutation, count observable output labels. No Eye/snapshot/raw/ninth/private/source books.'})
    save('RECOVERY_REVIEW_EXECUTION.json',{'utc':datetime.now(timezone.utc).isoformat()})
    kernel=ROOT/'results/fixed_insertion_root_v1';ks=read(kernel/'STARTED.json');kr=read(kernel/'RESULT.json')
    assert ks['source_sha256']==kr['source_sha256']==sha(kernel/'controls.py') and kr['status']=='PASS'
    peer=ROOT/'results/fixed_insertion_design_v1/attempt_03';ps=read(peer/'STARTED.json');pc=read(peer/'COMPLETION.json')
    assert sha(peer/'affine_control.py')==ps['driver_sha256'].lower()
    assert pc['status']=='PASS' and pc['affine_repeat_rank_checks']==22 and pc['event_count']==42
    rows=[];messages=events=0;first_cases=None
    for attempt in ['attempt4','attempt5','attempt6']:
        folder=TRIAL/attempt;start=read(folder/'STARTED.json');r=read(folder/'RESULT.json')
        assert start['source_sha256']==r['source_sha256']==sha(folder/'recover.py')
        assert r['status']=='COMPLETE' and len(r['cases'])==8
        counts={'MATCH':0,'UNKNOWN':0,'EXCLUDED':0};matched_events=matched_bodies=0
        if first_cases is None:first_cases=r['cases']
        for i,c in enumerate(r['cases']):
            old=first_cases[i]
            menu=start['case_menu'][i]
            assert all(c[key]==menu[key] for key in ['config','replicate','seed','N','m','k'])
            assert list(map(len,c['ciphertext_bodies']))==menu['body_lengths']
            assert (c['config'],c['replicate'],c['seed'])==(old['config'],old['replicate'],old['seed'])
            assert c['plaintext_bodies']==old['plaintext_bodies'] and c['ciphertext_bodies']==old['ciphertext_bodies']
            assert len(c['plaintext_bodies'])==len(c['ciphertext_bodies'])
            counts[c['status']]+=1
            if c['status']!='MATCH':continue
            w=c['witness'];n=c['N'];deck=w['initial_deck'];key=w['rank_map'];k=w['insertion_rank']
            assert type(k)is int and 0<=k<n and sorted(deck)==list(range(n))
            used=set(''.join(c['plaintext_bodies']))
            assert set(key)==used and len(set(key.values()))==len(key) and all(type(v)is int and 0<=v<n for v in key.values())
            for plain,cipher in zip(c['plaintext_bodies'],c['ciphertext_bodies']):
                assert len(plain)==len(cipher)
                assert scalar_decode(deck,k,key,cipher)==plain
                matched_bodies+=1;matched_events+=len(cipher)
            rows.append({'attempt':attempt,'config':c['config'],'replicate':c['replicate'],'N':n,
                'bodies':len(c['plaintext_bodies']),'events':sum(map(len,c['ciphertext_bodies'])),
                'observed_labels':len(set(x for body in c['ciphertext_bodies'] for x in body)),
                'used_plaintext_characters':len(used),'insertion_rank':k,'status':'FULL_LITERAL_WITNESS_PASS'})
        assert counts==r['counts']
        messages+=matched_bodies;events+=matched_events
    final=read(TRIAL/'attempt6/RESULT.json')
    save('RECOVERY_REVIEW_RESULT.json',{'status':'PASS_SCOPED_REVIEW','goal':'ACTIVE_UNSOLVED',
        'earlier_counts':read(TRIAL/'attempt4/RESULT.json')['counts'],'final_counts':final['counts'],
        'complete_map_enumeration_counts':read(TRIAL/'attempt5/RESULT.json')['counts'],
        'literal_messages_checked_across_three_trials':messages,'literal_events_checked_across_three_trials':events,
        'witnesses':rows,'core_rank_checks':kr['total_repeat_rank_checks'],
        'independent_affine_control_receipt':'results/fixed_insertion_design_v1/attempt_03/COMPLETION.json',
        'limitations':['Known plaintext is supplied; this does not infer unknown text.',
            'Later trials improve the implementation on the same generated controls, not blind validation.',
            'All eight plants use central insertion depths; broader insertion depths need their own recovery calibration.',
            'A valid reencryption key need not identify unobserved initial-order details uniquely.',
            'No actual Eye data was accessed and this mechanism is not established as the intended cipher.'],
        'eye_solution':False})
    print(json.dumps({'status':'PASS_SCOPED_REVIEW','final_counts':final['counts'],'literal_bodies':messages,'literal_events':events}))

if __name__=='__main__':
    if sys.flags.optimize:raise ValueError('Optimized Python')
    main()
