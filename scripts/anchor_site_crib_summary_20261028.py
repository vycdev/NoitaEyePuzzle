"""Compact synthetic results, independently verified witnesses and cost accounting."""
import sys
sys.dont_write_bytecode=True
import json,math,statistics
from collections import Counter
from anchor_site_crib_run_20261028 import ROOT,OUT,GEN,clock,pin
from anchor_site_crib_audit_20261028 import legal,encrypt,decrypt
LEVELS=['opening','32','64','96']
def read(p):return json.loads(p.read_text())
def put(name,x):
    with (OUT/name).open('x') as f:json.dump(x,f,indent=2);f.write('\n')

def summary():
    clock('Before final independent summaries')
    audit=read(OUT/'FRESH_AUDIT.json')['rows'];ident=read(OUT/'IDENTIFIABILITY.json')['rows']
    identby={(str(r['id']),rr['level']):rr for r in ident for rr in r['rows']}
    rows=[];witnesses=0
    for r in audit:
        _,i,lev=r['name'].split('_');truth=read(GEN/'answers'/f'fresh_{i}.json');p=read(GEN/'inputs'/f'fresh_{i}_{lev}.json');A=p['A'];local=identby[i,lev]
        for w in local['witnesses']:
            k=w['key'];assert legal(k,A);pt=decrypt(k,p['ciphertext']);assert pt is not None and encrypt(k,pt)==p['ciphertext']
            assert all(pp[:len(kk)]==kk for pp,kk in zip(pt,p['known']));diff=[t for t,(a,b) in enumerate(zip(sum(pt,[]),sum(truth['plaintext'],[]))) if a!=b]
            assert diff==w['changed_positions'];witnesses+=1
        unused=A-len(set(sum(truth['plaintext'],[])));absent=83-len(set(sum(p['ciphertext'],[])))
        orbitkey=math.factorial(r['unanchored_names'])*(82-A)**unused*math.factorial(absent)
        readbanks=83*math.comb(83-A,A)//(83-A)
        totalkeys=readbanks*math.factorial(A)*(82-A)**A*math.factorial(82)
        rows.append(dict(**r,local_compatible_keys=local['local_compatible_distinct_keys'],local_compatible_plaintexts=local['local_compatible_distinct_plaintexts'],
            certified_nonfixed_component_counts={c:len(v) for c,v in local['certified_nonfixed_component_indices'].items()},
            unused_plaintext_letters=unused,absent_ciphertext_labels=absent,
            certified_global_key_lower_bound=str(max(orbitkey,local['local_compatible_distinct_keys'])),
            certified_global_plaintext_lower_bound=str(max(int(r['certified_plaintext_orbit_lower_bound']),local['local_compatible_distinct_plaintexts'])),
            unconditioned_legal_key_upper_bound_log2=math.log2(totalkeys),global_exact_counts='UNKNOWN; no exhaustive count or forced-entry claim'))
    partial=[]
    for lev in LEVELS:
        q=[r for r in rows if r['level']==lev];sat=[r for r in q if r['status']=='SAT'];times=[r['seconds'] for r in q]
        partial.append(dict(level=lev,cases=len(q),complete=len(sat),success_98=sum(r['success_98'] for r in q),exact=sum(r['exact'] for r in q),
            by_language={l:dict(cases=sum(r['language']==l for r in q),success_98=sum(r['success_98'] and r['language']==l for r in q),exact=sum(r['exact'] and r['language']==l for r in q)) for l in ['en','fi']},
            known=q[0]['known'],distinct_known_trie_events={'opening':42,'32':179,'64':467,'96':755}[lev],
            seconds_range=[min(times),max(times)],seconds_median=statistics.median(times),correct_characters=[r['correct_characters'] for r in q],
            overall_accuracy=sum(r['correct_characters'] for r in sat)/(1027*len(sat)) if sat else None,
            normalized_component_agreement_totals={c:dict(correct=sum(r['normalized_component_agreement'][c]['correct'] for r in sat),total=sum(r['normalized_component_agreement'][c]['total'] for r in sat)) for c in ['read','dest','phi']},
            certified_key_lower_bound_range=[min(int(r['certified_global_key_lower_bound']) for r in q),max(int(r['certified_global_key_lower_bound']) for r in q)],
            certified_plaintext_lower_bound_range=[min(int(r['certified_global_plaintext_lower_bound']) for r in q),max(int(r['certified_global_plaintext_lower_bound']) for r in q)],
            certified_nonfixed_counts_range={c:[min(r['certified_nonfixed_component_counts'][c] for r in q),max(r['certified_nonfixed_component_counts'][c] for r in q)] for c in ['read','dest','phi']}))
    wrong=read(OUT/'WRONG_EXACT.json')['rows'];wp=[];prefixw=[]
    for e in wrong:
        r=read(ROOT/e['output']['path']);p=read(GEN/'inputs'/f"{e['name']}.json")
        for k in r['solutions']:
            assert legal(k,p['A']);assert encrypt(k,p['known'])==[cc[:len(kk)] for cc,kk in zip(p['ciphertext'],p['known'])]
            prefixw.append(dict(name=e['name'],key={c:k[c] for c in ['read','dest','phi']}))
    for lev in LEVELS:
        q=[r for r in wrong if r['name'].endswith('_'+lev)];counts=Counter(r['status'] for r in q);inherited=[]
        for i in range(8):
            prefix=[r for r in wrong if r['name'].split('_')[1]==str(i) and LEVELS.index(r['name'].split('_')[2])<=LEVELS.index(lev)]
            cert=next((r['name'] for r in prefix if r['status']=='INFEASIBLE'),None)
            if cert:inherited.append(dict(case=i,certificate=cert))
        wp.append(dict(level=lev,direct_status_counts=dict(counts),certified_reject_including_shorter_prefix=len(inherited),certificates=inherited,
            seconds_range=[min(r['seconds'] for r in q),max(r['seconds'] for r in q)],mean_seconds=statistics.mean(r['seconds'] for r in q),
            serial_guesses_per_second=len(q)/sum(r['seconds'] for r in q),prefix_feasible=sum(r['found_keys']>0 for r in q)))
    wf=read(OUT/'WRONG_FULL.json')['rows'];fullaccept=[]
    for e in wf:
        r=read(ROOT/e['output']['path']);p=read(GEN/'inputs'/f"{e['name']}.json")
        if r['status']=='SAT':
            assert legal(r,p['A']);assert encrypt(r,r['plaintext'])==p['ciphertext'];assert all(pp[:len(kk)]==kk for pp,kk in zip(r['plaintext'],p['known']));fullaccept.append(e['name'])
    full=read(OUT/'FULL_EXACT.json')['rows'];put('FULL_EXACT_SEAL.json',dict(outputs=[r['output'] for r in full],clock=clock('Exact diagnostic outputs sealed')))
    exact_audit=[]
    for e in full:
        rr=read(ROOT/e['output']['path']);p=read(GEN/'inputs'/f"{e['name']}.json")
        assert rr['status']!='INFEASIBLE', 'True planted key is a full-model witness'
        accuracies=[]
        for k in rr['solutions']:
            assert legal(k,p['A']) and encrypt(k,k['plaintext'])==p['ciphertext'];assert all(pp[:len(kk)]==kk for pp,kk in zip(k['plaintext'],p['known']))
            ident=e['name'].split('_')[1];truth=read(GEN/'answers'/f'fresh_{ident}.json')
            accuracies.append(sum(a==b for a,b in zip(sum(k['plaintext'],[]),sum(truth['plaintext'],[]))))
        exact_audit.append(dict(name=e['name'],status=rr['status'],correct_characters=accuracies,success_98=any(n>=1007 for n in accuracies)))
    total_short=sum(r['seconds'] for r in audit if r['level'] in ['opening','32'])
    cost=dict(background_priority='Inherited owner-loop background priority; native requests own-thread QOS_CLASS_BACKGROUND and nice wrapper; four single-thread native workers; CP-SAT one worker per process',
        minimum_tested_successful_crib='64 characters in every body:576 known characters,467 unique prefix events;33..63 untested;not a universal necessary bound',
        exact_opening_prefix_guesses_per_worker_second=wp[0]['serial_guesses_per_second'],
        full_opening_pipeline_guesses_per_worker_second=len(wf)/sum(r['seconds'] for r in wf),
        four_worker_saturated_guesses_per_second=4*len(wf)/sum(r['seconds'] for r in wf),
        full_opening_100000_guesses_serial_worker_days=100000*180/86400,
        full_opening_100000_guesses_four_worker_days=100000*180/86400/4,
        completed_correct_opening_attacks=0,completed_wrong_full_accepts=len(fullaccept),wrong_full_trials=len(wf),
        false_accept='Observed wrong opening prefix fits and unresolved cases are given separately. No population false-accept estimate or practical end-to-end attack cost is identified; no matched recovery nulls/gate run.',
        independent_case_limiter='Plants reuse4EN/1FI natural opening roots; wrong cribs drawn from17EN/1FI roots in separate books; balanced stratified8-case conditional screen, not unrestricted language sampling')
    put('WRONG_PREFIX_WITNESSES.json',dict(rows=prefixw,independent_reencryption='PASS'))
    put('SUMMARY.json',dict(partial=partial,per_case=rows,wrong_prefix=wp,wrong_full_accepted=fullaccept,wrong_full_trials=len(wf),full_exact_status_counts=dict(Counter(r['status'] for r in full)),
        full_exact_accuracy_audit=exact_audit,exact_alternative_witnesses_independently_verified=witnesses,cost=cost,gate_ready=False,gate_credit=0,eye_access=False,clock=clock('All scientific summaries checkpoint')))
    print(json.dumps(dict(partial=partial,wrong_prefix=wp,wrong_full_accepted=fullaccept,cost=cost),indent=2),flush=True)
if __name__=='__main__':summary()
