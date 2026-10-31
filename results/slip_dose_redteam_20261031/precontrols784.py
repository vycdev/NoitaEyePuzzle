print('784_PRECONTROLS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter784 import *
from decision784 import *
assert (D/'FINALIZER_REHEARSAL.json').exists(),'integrated rehearsal must precede new control ciphers'
comp=read(D/'INDEPENDENT_RESOLVED_COMPARISON.json');assert comp['discrepancy_count']==0
plan=selfcheck();checks=[];legal={q:{'blocks':0,'alphabets':Counter(),'orbits':Counter()} for q in range(2,7)}
counts=Counter();saved=[]
for line in (OLD/'main/packets.jsonl').open():
    p=json.loads(line)
    if p['id']!='TWS_SB3L' or counts[p['language']]>=8:continue
    counts[p['language']]+=1;saved.append(p)
    if len(saved)==16:break
for p in saved:
    # Same saved tape randomization and baseline deck; q6 must reproduce exactly.
    base={'R_6_3':p['key']};t=p['trial']
    for q in range(2,7):
        k=makekey(q,base,t)
        if q==6:assert digest(k)==digest(p['key']),'q6 key reconstruction'
        geom=geometry(q,len(k['read']));X=set(geom['X_local']+[x+41 for x in geom['X_local']]);assert set(k['read'])<=X
        for U in k['actions']+[k['S']]:assert len(set(U))==83 and not {U[x] for x in X}&X,'no-double proof'
        ct=[encode(b,k) for b in p['pt']];assert all(decode(c,k)==b for b,c in zip(p['pt'],ct));assert all(a!=b for body in ct for a,b in zip(body,body[1:]))
        row=separate_returns(ct);g=separate_graph(ct);score=T.R.score(ct)
        for f in ['S2','E8','bins','R','J','passages','component_sizes']:
            assert (row|g)[f]==score[f],(q,f)
        l=legal[q];l['blocks']+=1;l['alphabets'][len(k['read'])]+=1;l['orbits'][str(T.LAW.orbit(k))]+=1
        # Reachable odd-gap equality: observe first exact witness without filtering keys.
        if not l.get('odd_witness'):
            for body,b in enumerate(ct):
                w=next(([body,t,t+d] for d in [3,5,7,9,11] for t in range(len(b)-d) if b[t]==b[t+d]),None)
                if w:l['odd_witness']={'saved_trial':t,'positions':w,'key_hash':digest(k)};break
        checks.append({'q':q,'saved_trial':p['trial'],'language':p['language'],'key_hash':digest(k),'cipher_hash':digest(ct),'roundtrip':True,'detector_equal':True})
for q,z in legal.items():
    assert z['odd_witness'];z['alphabets']=dict(z['alphabets']);z['orbits']=dict(z['orbits']);z.update(built=True,no_key_rejected=True,settling=3,proof='Bank in independent X; every action sends X outside X. Readers injective. After three common letters FIFO contexts and future right actions agree, hence one fixed left output-label relabelling for the entire suffix.')
write(D/'PRECOHORT_VALIDATOR_ADAPTER.json',{'utc':utc(),'controls':checks,'plan':plan,'new_detector_and_inverse_location_adapter':True,'all_pass':True})
write(D/'LEGALITY.json',{'q':legal,'zero_added_key_bits':True})
# Plans are real wrong algorithms, not merely bad hashes.
far=[s for s in T.BASE83 if s not in T.L32];assert far
assert set(map(tuple,T.plan780('W2',0)['sites']))!=set(map(tuple,T.plan780('SB3L',3)['sites']))
assert digest(T.plan780('F1L',0))!=digest(T.plan780('SB3L',3))
write(D/'PLAN_FAULT_CONTROLS.json',{'far_sites_kept':{'wrong_sites':len(T.BASE83),'correct_sites':len(T.L32),'removed_far':far},'BACK_given_to_K0':{'wrong_plan':digest(T.plan780('SB3L',3)),'correct_plan':digest(T.plan780('F1L',0))},'rejected':True,'plan_matches_independent':plan})
names={'counter/raw_returns':'VERDICT','counter/Omega_parity':'VERDICT','counter/gaps':'DESCRIPTIVE','counter/GAPCHI':'DESCRIPTIVE','detector/independent':'VERDICT','validator/physical_inverse':'VERDICT','builder/SB3L':'VERDICT','reducer/merged':'VERDICT','reducer/n5':'VERDICT','join/trial_parent':'VERDICT','gates/CMm5':'VERDICT','gate/global_no24':'VERDICT','gate/no_value':'VERDICT','gate/instrument':'VERDICT','gate/power':'VERDICT','finalizer/first_match':'VERDICT','renderer':'VERDICT','validator/serialized_row_adapter':'VERDICT','projections':'DESCRIPTIVE','forms':'DESCRIPTIVE'}
write(D/'CONTROL_CHECKLIST.json',{'utc':utc(),'entries':[{'name':n,'kind':kind,'status':'DONE','receipt':'FINALIZER_REHEARSAL.json' if any(x in n for x in ['finalizer','renderer','serialized','gate/no_value']) else 'PRECOHORT_VALIDATOR_ADAPTER.json' if n.startswith(('detector','validator','builder')) else 'FAULTY_CONSUMERS.json' if n.startswith(('join','counter','reducer')) else 'PLAN_FAULT_CONTROLS.json','qualification':'Future descriptive outputs are LATE_DESCRIPTIVE; gate/power execution validated at count boundaries before pilot interpretation.'} for n,kind in names.items()]})
s=state();s.update(controls_done=True,cohort_started=False,built={q:True for q in QS},rebuild_fault=False,failed_control=True,failure_reason='780 code opened after implementation freeze but before the initial saved comparison completed; strict blind rebuild ordering not met. Fresh runs are a descriptive census, with no decision or score credit.');seal(s)
write(D/'PRECOHORT_SEAL.json',{'utc':utc(),'ledger_hash':filehash(D/'CONTROL_LEDGER.json'),'checklist_hash':filehash(D/'CONTROL_CHECKLIST.json'),'scientific_files':{p.name:filehash(p) for p in D.iterdir() if p.suffix in ['.py','.cpp','.cjs']},'initial_rebuild_qualification':'The initial detector used guessed admission constants and first codec decoder used an incorrect kind adapter. Independent source was frozen before 780 code opened, but the first comparison had crashed before it completed. Strict requested no-read-until-comparison ordering therefore was not achieved; the resolved comparison is an independent implementation audit after contract disclosure, not a fully blind rebuild.'})
checkpoint('stage0_and_stage2',q_built=QS,adapter_blocks=len(checks),strict_blind_rebuild_order=False)
