"""Fresh answer reveal, full independent replay and exact outcome recount."""
from marathon59_decode_common import *
from marathon59_decode_check import consume_report,physical_encode,inverse,states,emission,legal_key
from marathon59_decode_readability import independent_features
import itertools

def exhaustive_again(packet):
    """Second implementation of the finite census, using literal physical states."""
    name=packet['model'];crib=packet['crib'];ct=packet['ciphertext'];hits=[];visited=0;prefix=0
    if name=='C1':
        internal=((u,v,r) for u in range(1,27) if math.gcd(u,27)==1
                  for v in range(27) for r in range(27))
    else:
        internal=((phase,) for phase in range(19683))
    for fields in internal:
        visited+=1;k=list(fields)+[1,0]
        state=states(name,k);prev=82;ys=[]
        for a in crib[:2]:
            prev,state=emission(name,k,state,prev,a);ys.append(prev)
        dy=(ys[1]-ys[0])%83;dc=(ct[0][1]-ct[0][0])%83
        if not dy or not dc:continue
        multiplier=dc*pow(dy,-1,83)%83;offset=(ct[0][0]-multiplier*ys[0])%83
        okay=True
        for t,a in enumerate(crib[2:],2):
            prev,state=emission(name,k,state,prev,a)
            if (multiplier*prev+offset)%83!=ct[0][t]:okay=False;break
        if not okay:continue
        prefix+=1;key=list(fields)+[multiplier,offset]
        pt=inverse(name,key,ct)
        if pt is None or pt[0][:len(crib)]!=crib:continue
        assert physical_encode(name,key,pt)==ct
        hits.append(dict(key=key,plaintext=pt))
    return hits,dict(internal_visited=visited,crib_survivors=prefix,full_legal=len(hits))

def recertify(parent,null):
    assert [len(b) for b in parent]==L==[len(b) for b in null]
    changed=0
    for b in range(9):
        assert sorted(parent[b])==sorted(null[b])
        assert parent[b][:OPEN[b]+1]==null[b][:OPEN[b]+1]
        assert all(null[b][t]!=null[b][t+1] for t in range(L[b]-1))
        diff=sum(a!=c for a,c in zip(parent[b],null[b]));assert diff>0;changed+=diff
    for i,j,f in TREE:
        for p in [parent,null]:
            assert p[i][:f]==p[j][:f] and p[i][f]!=p[j][f]
    return dict(independent_invariants_pass=True,changed_positions=changed,
        nine_histograms=9,exact_opening_relations=36,late_blocks_used=0)

def main():
    checkpoint('stage5_before_answer_reveal_and_independent_recount')
    start=time.monotonic();seal=read(R/'OUTPUT_SEAL.json');commit=read(R/'INPUT_COMMITMENT.json')
    assert seal['all_outputs_sealed_before_answer_reveal']
    assert seal['input_commitment_sha256']==sha(R/'INPUT_COMMITMENT.json')
    assert sha(R/'ADMISSION.md')==commit['admission_sha256']
    for row in seal['rows']:
        assert sha(G/'outputs'/f"{row['label']}.json")==row['output_sha256']
    reveal=datetime.datetime.now(datetime.timezone.utc).isoformat()
    assert reveal>seal['utc']
    results=[];recounts=[];inspection=[];maxdiff=0.;equivalences=[]
    for row in seal['rows']:
        label=row['label'];name,idx,kind=label.split('_');idx=int(idx)
        inp=read(G/'inputs'/f'{label}.json');out=read(G/'outputs'/f'{label}.json')
        answerfile=G/'answers'/f'{name}_{idx}.json'
        assert sha(answerfile)==commit['answers'][answerfile.name]
        answer=read(answerfile)  # First evaluator answer reveal after all eight seals.
        decision=consume_report(inp,out)
        assert decision['pass_consumer'],(label,decision)
        recomputed,counts=exhaustive_again(inp)
        old={(tuple(c['key']),digest(c['plaintext'])) for c in out['candidates']}
        new={(tuple(c['key']),digest(c['plaintext'])) for c in recomputed}
        assert out['status']=='EXHAUSTIVE' and old==new,(label,len(old),len(new))
        assert counts['internal_visited']==out['internal_domain']==out['stats'][0]
        assert counts['crib_survivors']==out['stats'][1]
        v3_accepted=[];unique={}
        for c in out['candidates']:
            f=independent_features(c['plaintext'])
            for key,value in f.items():
                if isinstance(value,bool):assert value==c['features'][key]
                else:
                    difference=abs(value-c['features'][key]);maxdiff=max(maxdiff,difference)
                    assert difference<1e-7,(label,key,difference)
            if f['accepted_v3']:v3_accepted.append(c['key'])
            unique[digest(c['plaintext'])]=dict(plaintext=c['plaintext'],features=f)
        for h,c in unique.items():
            inspection.append(dict(label=label,plaintext_sha256=h,complete_bodies=text_packet(c['plaintext']),
                accepted_v3=c['features']['accepted_v3']))
        r=dict(label=label,model=name,index=idx,kind=kind,status=out['status'],
            complete=True,legal_keys=len(out['candidates']),readable_v3_candidates=len(v3_accepted),
            v3_keys=v3_accepted,all_candidates_independently_reencrypted=True,
            supplied_literal_positions=8,implied_supplied_positions=36,unsupplied_positions=991,
            search_seconds=out['seconds'])
        if kind=='PLANT':
            truth=answer['plaintext']
            assert legal_key(name,answer['key'])
            assert physical_encode(name,answer['key'],truth)==inp['ciphertext']
            selected=out['candidates'][out['selected']] if out['selected'] is not None else None
            selected_pt=selected['plaintext'] if selected else None
            same=sum(selected_pt[b][t]==truth[b][t] for b in range(9) for t in range(L[b])) if selected else 0
            unsup=sum(selected_pt[b][t]==truth[b][t] for b in range(9) for t in range(L[b])
                if (b,t) not in implied_crib_positions()) if selected else 0
            residual=[OFF[b]+t for b in range(9) for t in range(L[b])
                if selected and selected_pt[b][t]!=truth[b][t]]
            certificate=bool(selected and physical_encode(name,selected['key'],selected_pt)==inp['ciphertext'])
            r.update(correct_characters=same,total_characters=1027,exact=same==1027,
                at_least_98_percent=same/1027>=.98,unsupplied_correct=unsup,unsupplied_exact=unsup==991,
                original_key_recovered=bool(selected and selected['key']==answer['key']),
                residual_differences=len(residual),residual_equivalence_certified=certificate,
                physical_reencryption=certificate,selected_key=selected['key'] if selected else None,
                selected_v3=selected['features']['accepted_v3'] if selected else False,
                recovery_criterion=same/1027>=.98 and certificate)
            equivalences.append(dict(label=label,residual_positions=residual,
                certificate='A legal recovered key physically encrypts all nine recovered bodies to the identical planted ciphertext.',
                plaintext_sha256=digest(selected_pt) if selected else None,
                ciphertext_sha256=digest(inp['ciphertext']),key=r['selected_key'],valid=certificate,
                trivial_residual_class_for_this_output=len(residual)==0))
        else:
            parent=read(G/'inputs'/f'{name}_{idx}_PLANT.json')['ciphertext']
            r['null_invariants']=recertify(parent,inp['ciphertext'])
            r['parent_true_key_null_legal']=inverse(name,answer['key'],inp['ciphertext']) is not None
            r['null_readable_alternatives']=[dict(key=c['key'],plaintext_sha256=digest(c['plaintext']),
                accepted_v3=c['features']['accepted_v3']) for c in out['candidates']]
            r['exhaustive_no_readable_candidates']=not v3_accepted and not out['candidates']
        results.append(r)
        recounts.append(dict(label=label,pass_consumer=True,exact_key_and_text_set_agrees=True,**counts))
    summaries={}
    for name in ['C1','K1']:
        rows=[r for r in results if r['model']==name];plants=[r for r in rows if r['kind']=='PLANT'];nulls=[r for r in rows if r['kind']=='NULL']
        success=all(r['recovery_criterion'] for r in plants) and all(r['exhaustive_no_readable_candidates'] for r in nulls)
        partial=any(r['unsupplied_correct']>0 and r['physical_reencryption'] for r in plants)
        summaries[name]=dict(label='PILOT_RECOVERS' if success else 'PILOT_PARTIAL' if partial else 'PILOT_FAILS',
            plants=len(plants),exact_plants=sum(r['exact'] for r in plants),
            plants_98_plus_equivalence=sum(r['recovery_criterion'] for r in plants),
            exact_null_rejections=sum(r['exhaustive_no_readable_candidates'] for r in nulls),
            nulls=len(nulls),capped_calls=sum(r['status']!='EXHAUSTIVE' for r in rows),
            recovered_unsupplied=sum(r['unsupplied_correct'] for r in plants),
            unsupplied_total=1982)
    write(R/'PILOT.json',dict(rows=results,summaries=summaries,answer_reveal_utc=reveal,
        output_seal_utc=seal['utc'],all_outputs_sealed_first=True,
        readability_rule='Unchanged step917 A27 v3; report-only; not Finnish.',
        equivalence_certificates=equivalences,owner_gate_run=False,eye_run=False,
        cadence_completed=True,scope='Two-plant synthetic crib pilots, no family exclusion or actual-input authorization.'))
    write(R/'RECHECK.json',dict(pass_recheck=True,rows=recounts,
        all_recovered_keys_replayed=True,all_named_domains_independently_exhausted_via_label_elimination=True,
        output_selection_recounted=False,max_readability_feature_difference=maxdiff,
        all_null_invariants_independently_recounted=True,seconds=time.monotonic()-start,
        code_independence='Independent Python literal next-output inverse and matrix state update; native and forward encoder not imported. Same author, definitions and T model shared.'))
    # Recompute ranking from independently checked features, not a stored selected flag.
    for row in seal['rows']:
        out=read(G/'outputs'/f"{row['label']}.json")
        expected=min(range(len(out['candidates'])),key=lambda j:(
            -independent_features(out['candidates'][j]['plaintext'])['score'],out['candidates'][j]['key'])) if out['candidates'] else None
        assert expected==out['selected']
    check=read(R/'RECHECK.json');check['output_selection_recounted']=True;write(R/'RECHECK.json',check)
    write(G/'COMPLETE_OUTPUT_INSPECTION.json',inspection)
    for case in inspection:
        print(case['label'],'v3=',case['accepted_v3'],flush=True)
        for b,text in enumerate(case['complete_bodies']):print(f'  body{b}: {text}',flush=True)
    print(canon(summaries),flush=True)
    charge('stage5_independent_exhaustion_replay_and_grading',time.monotonic()-start)
    checkpoint('stage5_recount_complete',summaries=summaries)

if __name__=='__main__':main()
