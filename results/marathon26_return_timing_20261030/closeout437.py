from experiment437 import *

def independent_hazard(S):
    risk=[0]*64;first=[0]*64;returns=[0]*64;opp=[0]*64
    for i in range(len(S)):
        for j in range(i):
            unequal=[p for p,(a,b) in enumerate(zip(S[i],S[j])) if a!=b]
            if not unequal or unequal[0]==0:continue
            d=unequal[0];positions=list(range(d+1,min(d+65,len(S[i]),len(S[j]))));equals=[p for p in positions if S[i][p]==S[j][p]];f=equals[0] if equals else math.inf
            for p in positions:
                ell=p-d-1;opp[ell]+=1;returns[ell]+=p in equals;risk[ell]+=p<=f;first[ell]+=p==f
    return dict(risk=risk,first=first,returns=returns,opportunities=opp)

def stage6():
    start=clock('Stage6 placement start');v=read('VERDICT.json');assert v['verdict']=='PILOT_STOP'
    save('STAGE5_NOT_RUN.json',dict(stage='Main',status='NOT_RUN_BY_FROZEN_GATE',reason='No B effect excludes0 while meeting less-than-half normalized S2 cross-effect. Eight cells pass scalar screen but global B-power prerequisite fails. No main source group was drawn.'))
    z=read('PILOT_AGGREGATE.json');near=[]
    for a,c in z['cells'].items():
        if a in ['K0','OR0'] or a.endswith('_NULL'):continue
        gates=corner(dict(cells={'K0':z['cells']['K0'],a:c}),[a])[a]
        if sum(not x for x in gates.values())==1:near.append(dict(arm=a,gates=gates,E8=c['E8']['median'],S2=c['S2']['median'],triangle=c['triangle_agreements']['median'],joint=c['joint'],n=c['n']))
    counts={l:6806*2**(A-3) for l,A in [('en',27),('fi',30)]};bits={l:math.log2(n) for l,n in counts.items()}
    save('PLACEMENT.json',dict(status='PILOT_ONLY_NOT_CORNER',near_corner_descriptive=near,key_counts=counts,key_bits=bits,below_2_40={l:n<=2**40 for l,n in counts.items()},proof='All6806 affine83-face decks are distinct. For each of A-3 non-anchor letters, generator/inverse (or identity/reflection) are different permutations, so the full ordered action table reveals that independent binary choice. Anchors and public geometry,A,B add no key bits. The key tuple contains the deck, so table/deck products are injective. PRNG sampling is not claimed uniform.',interpretation='The amplitude dial permits pilot scalar near-corners, but the timing dial fails the paired power rule. These key spaces are below2^40; no confirmed corner, compute burst, exhaustive Eye search or recovery decoder is authorized. Main n32 floor claims remain unavailable.'))
    report();assert clock('Stage6 placement complete')-start<=900

def audit():
    start=clock('Closeout full replay start')
    for p in read('COPIES.json'):
        assert pin(ROOT/p['source'])['sha256']==p['sha256']==pin(ROOT/p['copy'])['sha256']
    assert (OUT/'source_factory426.cjs').read_bytes()==(ROOT/'results/marathon22_s2_late_returns_20261030/source.cjs').read_bytes()
    for p in read('EXECUTION_SEAL.json')['pins']:assert pin(p['path'])==p
    qs=rows(GEN/'pilot_packets.jsonl');ss=rows(GEN/'pilot_scores.jsonl');new=[];chars=0
    for q,s in zip(qs,ss):
        assert independent_hazard(q['S'])==s['hazard']==anatomy(q['S'])
        if not q['control']:chars+=verify437(q)
    # Regenerate the entire exporter using identical public seeds and source salt.
    dst=GEN/'replay_pilot_packets.jsonl';assert not dst.exists();e=env();e['EDIT_NAMESPACE']='437000000'
    with (GEN/'replay_pilot.log').open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker437.cjs'),str(GEN/'pilot_jobs.json'),str(dst),str(time.time()+600)],cwd=ROOT,env=e,stdout=f,stderr=f,timeout=600,check=True)
    assert dst.read_bytes()==(GEN/'pilot_packets.jsonl').read_bytes()
    trials=read('PILOT_PROTOCOL.json')['trials'];arms=read('PILOT_PROTOCOL.json')['arms'][1:];val=validate(qs,ss,arms,trials)
    orig=read('PILOT_BOOTSTRAP.json');b,ix,by=boot(ss,arms,trials,'pilot');assert b==orig
    olddial=read('DIALS.json');assert factorial(by,trials,ix)==olddial
    assert finalizer(ss,arms)==read('PILOT_AGGREGATE.json')
    # Full scoring replay includes all supplied-token annotations and primary hazards.
    for q,s in zip(qs,ss):
        core=score(q)
        assert all(s[k]==v for k,v in core.items())
    lines=['|Cell|First h1–4|First h5–8|Recurrent rate1–4|Recurrent rate5–8|Equal-token return rate|Distinct actions|','|---|---:|---:|---:|---:|---:|---|'];hc={}
    for a in read('PILOT_PROTOCOL.json')['arms']:
        cs=[s for s in ss if s['id']==a];pool={k:[sum(s['hazard'][k][j] for s in cs) for j in range(64)] for k in ['risk','first','returns','opportunities']}
        h=lambda num,den,lo,hi:sum(pool[num][lo:hi])/sum(pool[den][lo:hi]) if sum(pool[den][lo:hi]) else None
        hf=[h('first','risk',0,4),h('first','risk',4,8)];rf=[h('returns','opportunities',0,4),h('returns','opportunities',4,8)];eq=sum(s['equal_token_returns'] for s in cs)/sum(s['equal_token_opportunities'] for s in cs);act=[s['distinct_actions'] for s in cs]
        hc[a]=dict(pooled=pool,first_h=hf,recurrent_rate=rf,equal_token_return_rate=eq,distinct_actions=act,scope='Unequal postfork states never merge on shared suffixes; some different letters already have identical action tables at the fork. This is quantified, not described as universal fork divergence.')
        fmt=lambda x:'undefined' if x is None else f'{x:.6g}'
        lines.append('|'+a+'|'+'|'.join(fmt(x) for x in hf+rf+[eq])+'|'+str(sorted(set(act)))+'|')
    save('PILOT_HAZARD.json',dict(cells=hc,report=lines))
    observed=json.loads((GEN/'pilot_packets.jsonl.IO.json').read_text());assert not any('/scratch/' in p or p.endswith('/data/derived/messages.json') or 'EYE_INPUT' in p or 'EYE_REPEAT_MAP' in p for p in observed)
    inputpins=[pin(p) for p in observed if '/generated/pilot_jobs.json' not in p];save('INPUT_AUDIT.json',dict(status='PASS',synthetic_worker_files=inputpins,Eye_arrays_read_only_by='eye_opportunities437.py in Stage1; not hashed or included here.',source_factory_byte_copy_matches_runtime=True,code_files_can_contain_unused_historical_scalars=True,selection_uses_only_frozen_targets=True))
    save('FINAL_VALIDATION.json',dict(status='PASS',packets=len(qs),originals=len(qs)//2,nulls=len(qs)//2,independent_physical_characters=chars,all_exported_packet_bytes_replayed=True,all_core_score_fields_replayed=True,independent_first_hazard_and_recurrent_counts=True,bootstrap_and_dial_tables_replayed=True,copies_unchanged=True,source_factory_matches_exact_copy=True,validation=val))
    close=dict(charged_seconds=clock('Closeout replay complete'),workers=1,numerical_threads=1,own_children_complete=True,no_main_draw=True,no_fitting_or_recovery_credit=True,delivery_deviation='Stage3 was committed before pilot. Its first push was rejected by a concurrent lane; the pilot started before that asynchronous rejection was collected. The stage3+stage4 checkpoints were then rebased and pushed together. The scientific freeze predates all pilot draws; no scientific setting or result changed. This deviated from successful-push-before-next-stage ordering.',historical_discovery_correction=read('ACCESS_PROTOCOL.json')['discovery_correction'])
    save('CLOSEOUT.json',close)
    v=read('VERDICT.json');v.update(reason='All3 calibrated controls pass; all5 B-on-E8 intervals include0 and per-group first-hazard ratios have undefined denominators, so none pass the frozen B-power rule. Main gated off.',next='Test an alphabet-injective version of the letter-staircase agreement-gap prior, separating identical-action fork pairs from genuinely unequal postfork decks on fresh synthetic groups.');save('VERDICT.json',v)
    report()
    # Add compact substantive analysis to pure renderer output through its own saved supplement.
    supplement='\n'.join(['','## Pilot hazard and placement limits','',*lines,'','The per-group first-hazard ratio is undefined whenever its5–8 first-return denominator has zero events; every family contains at least one such group. The frozen complete-case factorial rule therefore gives no ratio-power credit. Pooled hazards above are descriptive and do not replace that registered test. Every B effect on E8 has a95% paired interval containing0.','', 'The literal first-return intervals on the Eye overlap. Its recurrent lag1–4 rate is4/144=.027778 versus11/144=.076389 at5–8; those reference intervals also overlap. Whole-group uncertainty cannot be estimated from one Eye group. K0 recurrent opportunities are identical to the Eye, so opportunity reweighting cannot explain its E8 gap.','', 'The proposed universal decreasing-hazard theorem is refuted. The geometry/transport proposal remains possible in principle; this pilot supplies no independent timing-lever evidence. WF00,WF10 andWF11 are descriptive one-condition-off pilot near-corners, with the E8 median above.227; n8 observations are not main confirmation.','', 'Distinct-action counts expose a limitation: common-generator BG/SF can give several letters the same action. A shared suffix does not merge unequal decks, but different fork letters may have equal immediate postfork decks. The next experiment should remove this action aliasing before attributing delayed agreements to transport alone.',''])
    (OUT/'REPORT_SUPPLEMENT.md').write_text(supplement)
    repro='''# Reproduction, step437

Use PATH=/Users/vycdev/eyeloop/venv/bin:$PATH and PYTHONDONTWRITEBYTECODE=1.
All worker calls use node --single-threaded --v8-pool-size=1, numerical threads1.
Run study437.py stage0, hazard437.py, theory437.py, design437.py,
experiment437.py pilot, closeout437.py stage6, closeout437.py audit in that order.
Each generating command assumes fresh owned generated destinations. Historical
426 source edits use namespace271000000 for exact replay; new source edits use
437000000 and trials437100000+. Legacy fixed source/reference salts are unchanged.
The sole Eye census refuses to overwrite its aggregate receipt. Do not repeat it
for routine replay: EYE_OPPORTUNITIES.json contains every allowed descriptive
denominator needed to reproduce the analysis. Never hash/export the Eye arrays.
The closed pilot is PILOT_STOP, so experiment437.py main_stage is gate-forbidden.
Public corpora are read from lane1; no other clone is written. All newly generated
packets, replay streams and artificial branch fixtures are ignored under generated/.
Frozen score rows and seeds, source/code SHA256 pins, generated size/SHA256 manifest,
exact copy receipts and full scientific limitations are committed locally.
'''
    (OUT/'REPRODUCE.md').write_text(repro)
    # Final deterministic report rendering includes the fixed supplement.
    write_final_report()
    save('GENERATED_MANIFEST.json',dict(files=[pin(p) for p in sorted(GEN.rglob('*')) if p.is_file()],scope='Owned ignored generated artifacts only; no Eye arrays or binaries.'))
    assert clock('Closeout cap check')-start<900

def write_final_report():
    report();doc=REPORT.read_text();supp=(OUT/'REPORT_SUPPLEMENT.md').read_text() if (OUT/'REPORT_SUPPLEMENT.md').exists() else ''
    before,nxt=doc.rsplit('\nNEXT:',1);REPORT.write_text(before+supp+'\nNEXT:'+nxt)
    save('REPORT_VALIDATION.json',dict(status='PASS',report=pin(REPORT),renderer=pin(OUT/'study437.py'),supplement=pin(OUT/'REPORT_SUPPLEMENT.md'),rebuild='closeout437.write_final_report()'))

if __name__=='__main__':globals()[sys.argv[1]]()
