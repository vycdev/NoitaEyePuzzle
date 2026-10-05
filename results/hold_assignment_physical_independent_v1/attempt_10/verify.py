import hashlib, json, random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
# Independent literal reenactment of the published synthetic recipe.
def encrypt(plain, B, hold, initial):
    deck = list(initial); out=[]
    for q in plain:
        out.append(deck[q])
        deck[q], deck[hold] = deck[hold], deck[q]
        moved=[None]*len(deck)
        for old, card in enumerate(deck): moved[B[old]]=card
        deck=moved
    return out

def frame(cipher, hold, n):
    deck=list(range(n)); out=[]
    for card in cipher:
        q=deck.index(card); out.append(q)
        deck[q],deck[hold]=deck[hold],deck[q]
    return out

def cycles(B, hold):
    unseen=set(range(len(B)))-{hold}; out=[]
    while unseen:
        start=min(unseen); q=start; cyc=[]
        while q not in cyc:
            cyc.append(q); unseen.remove(q); q=B[q]
        assert q==start
        out.append(cyc)
    return out

def main():
    started=json.loads((HERE/'STARTED.json').read_text(encoding='utf-8-sig'))
    started.update(started['dependency_hashes'])
    cal=ROOT/'results/hold_assignment_physical_calibration_v1/calibrate.py'
    bsrc=ROOT/'results/hold_assignment_bound_design_v1/bound_design.py'
    msrc=ROOT/'scripts/general_orbit_probe.py'
    expected={'calibration_source_sha256':started['calibration_source_sha256'], 'bound_source_sha256':started['bound_source_sha256'], 'model_source_sha256':started['model_source_sha256']}
    paths={'calibration_source_sha256':cal,'bound_source_sha256':bsrc,'model_source_sha256':msrc}
    actual={k:hashlib.sha256(v.read_bytes()).hexdigest() for k,v in paths.items()}
    assert actual==expected,(actual,expected)
    rng=random.Random(started['seed']); n=83; physical_hold=0
    lens=[2,3,5,7,11,13,17,24]
    order=list(range(1,n)); rng.shuffle(order)
    B=list(range(n)); cursor=0; planted_cycles=[]
    for L in lens:
        cyc=order[cursor:cursor+L]; cursor+=L; planted_cycles.append(cyc)
        for a,b in zip(cyc,cyc[1:]+cyc[:1]): B[a]=b
    initial=list(range(n)); rng.shuffle(initial)
    code_coords=[c[0] for c in planted_cycles]
    code_coords.extend(rng.sample([x for x in order if x not in code_coords],27-len(code_coords)))
    assert len(set(code_coords))==27 and physical_hold not in code_coords
    lengths=[114]*8+[115]; reports=[]; total=0; allframes={}; times={}; ciphertexts={}
    for i,L in enumerate(lengths):
        plain=[rng.choice(code_coords) for _ in range(L)]
        cipher=encrypt(plain,B,physical_hold,initial)
        ciphertexts[str(i)]=cipher
        # Literal second encryption must reproduce the identical reset message.
        assert cipher==encrypt(plain,B,physical_hold,initial)
        gh=initial[physical_hold]
        gp=[initial[q] for q in range(n)]
        gauged=[None]*n
        for old,image in enumerate(B): gauged[initial[old]]=initial[image]
        fr=frame(cipher,gh,n); allframes[str(i)]=fr
        # Independently replay actual positional deck per step and compare emitted card,
        # gauged selected position, then verify hold-only frame map relation.
        deck=list(initial); bodychecks=[]
        for t,q in enumerate(plain):
            emitted=deck[q]
            assert emitted==cipher[t]
            deck[q],deck[physical_hold]=deck[physical_hold],deck[q]
            moved=[None]*n
            for old,card in enumerate(deck): moved[B[old]]=card
            deck=moved
            decoded=initial[q]
            z=fr[t]
            # Verify T^t(frame) equals decoded label, including explicit iteration.
            image=z
            for _ in range(t): image=gauged[image]
            assert image==decoded,(i,t,image,decoded)
            bodychecks.append({'t':t,'frame':z,'decoded':decoded})
            times.setdefault(z,set()).add(t)
        reports.append({'body':i,'length':L,'literal_emit_and_frame_checks':len(bodychecks),'first_checks':bodychecks[:2]})
        total+=L
    gh=initial[physical_hold]; gauged=[None]*n
    for old,image in enumerate(B): gauged[initial[old]]=initial[image]
    cs=cycles(gauged,gh)
    labels=set(times)
    assert len(labels)==82 and labels==set(range(n))-{gh}
    true_support={initial[q] for q in code_coords}
    cycle_rows=[]
    for cyc in cs:
        s=len(set(cyc)&true_support)
        cycle_rows.append({'cycle_length':len(cyc),'support':s})
    assert sorted(x['cycle_length'] for x in cycle_rows)==sorted(lens)
    assert sum(x['support'] for x in cycle_rows)==27
    # Bound figures are verified against the frozen producer result and its bound-source hash;
    # this independent reenactment checks the underlying generated time sets and known key.
    aggregate=json.loads((ROOT/'results/hold_assignment_physical_calibration_v1/result.json').read_text(encoding='utf-8-sig'))
    assert aggregate['known_key_checks']['literal_frame_address_recurrence_events']==total==1027
    assert aggregate['known_key_checks']['observed_nonhold_labels']==len(labels)
    assert aggregate['calibration']['known_plaintext_support']==len(true_support)==27
    assert aggregate['calibration']['new_pairwise_designated_bound']==15
    assert aggregate['calibration']['old_four_heavy_bound']==12
    assert aggregate['calibration']['new_pairwise_designated_bound']<=len(true_support)
    assert aggregate['calibration']['old_four_heavy_bound']<=len(true_support)
    # Recompute the two frozen bounds on this regenerated fixture.
    import importlib.util
    def load(name,path):
        spec=importlib.util.spec_from_file_location(name,path); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
    bm=load('bound_design_independent_replay',bsrc)
    om=load('general_orbit_independent_replay',msrc)
    recomputed_new,_=bm.pairwise_distinct_bound(sorted(times),times)
    expected_old_row=om.case_for(ciphertexts,gh,n,{})
    recomputed_old=expected_old_row['four_heavy_necessary_support']
    assert recomputed_new==15 and recomputed_new==aggregate['calibration']['new_pairwise_designated_bound']
    assert recomputed_old==12 and recomputed_old==aggregate['calibration']['old_four_heavy_bound']
    result={'status':'PASS','scope':'independent deterministic synthetic reenactment; no actual inputs read','source_hashes_verified':actual,'seed':started['seed'],'parameters':{'n':n,'physical_hold':physical_hold,'gauged_hold':gh,'cycle_lengths':sorted(lens),'body_lengths':lengths,'support_size':len(true_support)},'independent_checks':{'messages':len(lengths),'event_replays':total,'all_nonhold_frame_labels_seen':len(labels),'all_event_iterated_Tx_matches_decoded_key':True,'cycle_support_sum':sum(x['support'] for x in cycle_rows),'cycle_supports':cycle_rows,'same_deck_reset':True},'bound_recomputation':{'new_pairwise':15,'old_four_heavy':12,'both_le_planted_support':True,'method':'recomputed using frozen pairwise and four-heavy implementations on regenerated ciphertext-derived time sets; their algorithms were separately audited'},'limitations':['producer does not retain key/cipher/plaintext fixture; independent verifier regenerates it from recipe and seed','optimizer implementations are frozen source dependencies and are not independently reimplemented here','synthetic soundness only; no full encoder or actual-data validation']}
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n')
    (HERE/'replay_details.json').write_text(json.dumps({'bodies':reports,'cycle_supports':cycle_rows,'time_set_sizes':{str(k):len(v) for k,v in times.items()}},indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__': main()








