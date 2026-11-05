"""Four public-book parents per retained puzzle prior, nulls counted first."""
from m79_1044_io import *
from m79_1044_reference import physical
import statistics
clock('stage2_pilot_before')
assert read(R/'CONTROLS1044.json')['status']=='PASS'
write(R/'PILOT_PROTOCOL1044.json',dict(status='FROZEN_BEFORE_PLANTS',parents_per_candidate=4,nulls_per_parent=4,
    books=[56600,56601],model='A27 A4; nine body resets; same1027lengths; all36forks;18copied34-letter source windows; random x,k and one of32framing-derived namings',
    seeds='source1044200000+100*m+i; key1044205000+100*m+i; null1044210000+400*m+4*i+k',
    order='Generate all four parents and16nulls; count all nulls over32namings before counting parents; seal outputs; only then read answer files.',
    wrong_configuration='Full finite (s,d,x,k) tuples other than the supplied true(q,x,k), including all nominal aliases of another q. Exact same-q/same-word aliases excluded from wrong denominator.',
    success='truth survives>=3/4 AND (median fraction wrong tuples killed>=.8 OR packet-level null survival<=4/16). Missing mandatory framing facts invalidate that parent; no redraw.',
    information='No plaintext letter, opening menu, true keyword or true recipe index is supplied to the counts consumer. Each packet has the candidate full naming only; all729words visited.',
    blinding='Input/answer files separated; compiled counter receives numerical ciphertext/q only. Shared filesystem and generating controller mean procedural separation, not OS-enforced blindness. No language judge.'))
summaries=[];certificates=[];parent_metadata=[];supplied=[]
for mi,model in enumerate(KEPT):
    clock('stage2_pilot_candidate_before',candidate=model)
    configs=configurations(model);parents=[];nulls=[];answers=[];sourcepins=[]
    for i in range(4):
        seed=1044200000+100*mi+i;src=source_packet('A27',56600+i%2,seed)
        assert source_provenance(src)==1027
        rng=random.Random(1044205000+100*mi+i);cfg=configs[rng.randrange(32)];w=[rng.randrange(27),rng.randrange(27),0,0]
        ct=physical('M61_A4',83,27,w,cfg['q'],text=src['plaintext'])[1]
        assert physical('M61_A4',83,27,w,cfg['q'],ct=ct)[0]==src['plaintext']
        validate_framing(ct);assert set(sum(ct,[]))==set(range(83))
        assert all(x!=y for body in ct for x,y in zip(body,body[1:]))
        hits=independent_blocks(ct);native=native_blocks(ct)
        assert sorted(native,key=lambda h:(h['i'],h['j'],h['s'],h['u'],h['t']))==hits
        parentpath=G/f'inputs/pilot_parent_{model}_{i}.json';write(parentpath,dict(ciphertext=ct))
        sourcepath=G/f'answers/pilot_source_{model}_{i}.json';write(sourcepath,src)
        answerpath=G/f'answers/pilot_answer_{model}_{i}.json';write(answerpath,dict(w=w,q=cfg['q'],config=cfg['id'],text=src['plaintext']))
        answers.append(answerpath);parents.append(ct);sourcepins.append(pin(sourcepath))
        copied_iso=sum(equivalent(ct[b][s:s+n],ct[c][t:t+n]) for b,s,c,t,n in src['pairs'])
        parent_metadata.append(dict(candidate=model,parent=i,seed=seed,input=pin(parentpath),source=pin(sourcepath),answer=pin(answerpath),detected_blocks=len(hits),copied_plaintext_pairs=18,copied_pairs_ciphertext_isomorph=copied_iso))
        for k in range(4):
            child,cert=null_packet(ct,1044210000+400*mi+4*i+k,hits)
            nullpath=G/f'inputs/pilot_null_{model}_{i}_{k}.json';write(nullpath,dict(ciphertext=child))
            cert.update(candidate=model,parent=i,replicate=k,input=pin(nullpath));certificates.append(cert);nulls.append(child)
    # Every null is counted over the entire candidate menu before any parent.
    npackets=[packet(ct,c['q']) for ct in nulls for c in configs]
    nout,nrec=batch('pilot_nulls_'+model,npackets)
    write(R/f'PILOT_NULL_SEAL_{model}1044.json',dict(status='SEALED_BEFORE_PARENT_COUNTS',output=nrec['output'],inputs=nrec['input'],packet_survivors=sum(any(nout[32*i+j]['survivor_ids'] for j in range(32)) for i in range(16)),null_parents=16))
    pout,prec=batch('pilot_parents_'+model,[packet(ct,c['q']) for ct in parents for c in configs])
    write(R/f'PILOT_OUTPUT_SEAL_{model}1044.json',dict(status='SEALED_BEFORE_ANSWER_GRADING',parent_output=prec['output'],null_output=nrec['output'],answer_pins=[pin(p) for p in answers]))
    true_kept=0;wrong_killed=[];grades=[]
    for i,path in enumerate(answers):
        ans=read(path);trueid=27*ans['w'][0]+ans['w'][1]
        own=pout[32*i+ans['config']];kept=trueid in own['survivor_ids'];true_kept+=kept
        wrongtotal=wronglive=0
        for j,c in enumerate(configs):
            sameq=c['q']==ans['q'];wrongtotal+=729-int(sameq)
            wronglive+=len(pout[32*i+j]['survivor_ids'])-int(sameq and trueid in pout[32*i+j]['survivor_ids'])
        killed=(wrongtotal-wronglive)/wrongtotal;wrong_killed.append(killed)
        grades.append(dict(parent=i,truth_kept=kept,wrong_configurations=wrongtotal,wrong_surviving=wronglive,wrong_kill_fraction=killed))
        supplied.append(dict(candidate=model,parent=i,truth_survives=kept,physical_roundtrip=True,characters=1027))
    nullsurvive=sum(any(nout[32*i+j]['survivor_ids'] for j in range(32)) for i in range(16))
    passed=true_kept>=3 and (statistics.median(wrong_killed)>=.8 or nullsurvive<=4)
    row=dict(candidate=model,status='PASS' if passed else 'FAIL_POWER',truth_survival=true_kept,parents=4,null_survival=nullsurvive,null_packets=16,null_configuration_survivors=sum(bool(x['survivor_ids']) for x in nout),median_wrong_configuration_kill=statistics.median(wrong_killed),grades=grades,parent_counter=prec,null_counter=nrec,source_pins=sourcepins)
    summaries.append(row)
    write(R/'PILOT1044.json',dict(status='IN_PROGRESS',candidates=summaries,supplied_key_truths=supplied,parent_metadata=parent_metadata))
    clock('stage2_pilot_candidate_complete',candidate=model,status=row['status'],truths=true_kept,null_survivors=nullsurvive,wrong_kill=row['median_wrong_configuration_kill'])
write(R/'PILOT_NULL_CERTIFICATES1044.json',dict(status='PASS',certificates=certificates,detector='Every parent native947 detector equals independent959 exhaustive detector',nulls=len(certificates),redraws=0))
write(R/'PILOT1044.json',dict(status='COMPLETE',candidates=summaries,supplied_key_truths=supplied,parent_metadata=parent_metadata,passing=[r['candidate'] for r in summaries if r['status']=='PASS'],source_scope='Fresh draws on exposed two English books, not fresh books; copied spans and disclosed prose seams. Never owner recovery credit.'))
with (ROOT/'notes/MARATHON79_20261105.md').open('a') as f:
    f.write('\nStage 2 controls pass:48complete reduced sets (12per candidate),256production/reference recipe comparisons at7and83cards, eight brute-selected recipe faults and two action-consumer faults. Each reduced root is checked against all7!card namings by a separate physical oracle. Pilots use16new public-book parents,16,432characters and64certified structural nulls; full numeric outputs are sealed before grading.\n')
    for row in summaries:f.write(f"\n* {row['candidate']}: {row['status']}, truth {row['truth_survival']}/4, null packets {row['null_survival']}/16, median wrong-key kill {row['median_wrong_configuration_kill']:.8%}.\n")
clock('stage2_complete',passing=[r['candidate'] for r in summaries if r['status']=='PASS'])
checkpoint('stage2 complete brute controls and four-parent null-first pilots')
