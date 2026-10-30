"""One actual finalizer, shared by fixture rehearsals and the final report."""
from common import *

def poisson_tail(probabilities, wins):
    # Exact rational Poisson-binomial distribution, inclusive upper tail.
    from fractions import Fraction as Q
    dp=[Q(1)]
    for p in probabilities:
        nxt=[Q(0)]*(len(dp)+1)
        for k,v in enumerate(dp):nxt[k]+=v*(1-p);nxt[k+1]+=v*p
        dp=nxt
    return sum(dp[wins:],Q(0))

def decide(data):
    if data.get('incomplete'):return 'INCOMPLETE'
    if not data.get('control',False):return 'FAILED_CONTROL'
    if not data.get('qualified',False):return 'NO_MISS_REGIME_N7'
    p=data.get('pilot')
    if not p:return 'INCOMPLETE'
    if p['difference']<4:return 'UNPOWERED'
    if not (p['positive']>=8 and p['mean_gain']>0 and p['nulls_clean']):return 'PILOT_ONLY'
    r=data.get('rung')
    if not r:return 'INCOMPLETE'
    if r['exact_valid']>=24 and r['nulls_clean']:return 'RUNG_C_PASS'
    if r['material_n']>0 and r.get('significant',r['p_value']<.01) and r['nulls_clean']:return 'TIEBREAK_PASS'
    return 'PILOT_ONLY'

def render(data):
    verdict=decide(data);cal=data.get('calibration',{});pilot=data.get('pilot_detail');rung=data.get('rung_detail')
    out=['# Language-prior rung (c), N7 short texts and material ties — step 525','',f'**Verdict: {verdict}.** No literal readable text appeared. All plaintexts are synthetic vowel/consonant/space classes. No Eye input was read, hashed or fitted.','',
    'Owner/orchestrator direction, lane 2. Conservative start **2026-10-30 05:58:39 UTC**; hard cap 12,600 measured monotonic seconds on the never-sleep Mac. One numerical worker and all numerical pools fixed to one. Lower priority is requested once, with its result in PRIORITY.json. All new files are task-local; shared ledgers, maps, README, AGENTS and other pending files are untouched.','',
    '## Freeze and controls','',
    'PROTOCOL.json was written before any calibration, pinning copied step 518 enumerator, exact baseline A, byte-identical B2 order-5 scorer/model and training-only word-shape detector. Q1 is unchanged: choose the shortest length with exact A accuracy at most 50% and median complete catalogue at least 4. If no Q1 length qualifies, Q2 chooses the shortest length with at least 25% material ties. A material tie requires truth in the exact top-weight A set and an alternative more than 2% different under **every** global naming. Ties within 2% are gate-equivalent, never material misses. Every allowed verdict and decision boundary was rehearsed through this finalizer before Stage 2.','',
    'SMOKE.json reruns two of 518’s original N5 oracle fixtures, comparing complete anonymous class sets and integer coefficient counts to an independent Python scatter decoder. Any mismatch stops FAILED_CONTROL. Source reconstruction checks all original book hashes and reproduces the 448 model bytes. Calibration evaluates A only, never B2.','',
    '## N7 ambiguity profile','',
    '| L | Characters | A exact accuracy | Median catalogue | Catalogue range | Strict misses | Tie misses | Truth top ties | Material ties | Top tie width range |','|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    for c in cal.get('cells',[]):
        out.append(f"| {c['L']} | {c['characters']} | {c['accuracy']}/32 | {c['median_catalogue']:g} | {c['catalogue_range'][0]}–{c['catalogue_range'][1]} | {c['strict_misses']} | {c['tie_misses']} | {c['truth_top_ties']} | {c['material_ties']}/32 | {c['tie_width_range'][0]}–{c['tie_width_range'][1]} |")
    out+=['',f"Selected L: **{cal.get('selected_L', 'none')}**, via **{cal.get('hurdle', 'none')}**. All five lengths use 32 excluded seeds (16 EN/16 FI), regenerated at each length with 518’s length-specific motif/fork/noise geometry; the extra body keeps 8 symbols. Strict misses mean truth lies below the exact A maximum. Tie misses mean lexical A chose another class while truth shares that maximum. Truth-top-ties and material ties may overlap correct lexical choices. CALIBRATION.json contains per-case distances, exact rational weights, full tie widths and truth membership.",'',
    'Complete finite enumeration includes zero-source classes. A uses exact TC key masses and the uniform-latent correlated source likelihood, with exact Fraction comparisons and lexical ties. B2 changes only the source likelihood to the unchanged 448 pooled Markov surrogate, marginalizing all source geometry and six global namings. One global naming aligns the complete nine-body packet. All catalogue witnesses must re-encrypt exactly; no discovered subset or capped N7 search is graded.','',
    '## Pilot and fresh rung','']
    if pilot:
        out+=['| Arm | A exact | B2 exact | Material cases | B2 material wins | Expected tie-chance wins | Positive gains | Mean posterior gain (bits) |','|---|---:|---:|---:|---:|---:|---:|---:|']
        for arm,s in pilot['arms'].items():
            out.append(f"| {arm} | {s['A_correct']}/12 | {s['B2_correct']}/12 | {s['material_n']} | {s['material_wins']} | {s['chance_expected']:.6f} | {s['positive']}/12 | {s['mean_bits']:+.9f} |")
        out+=['',f"POS−NEG material-win difference: **{pilot['binding']['difference']}** (required ≥4); REAL positive gains **{pilot['binding']['positive']}/12**, mean **{pilot['binding']['mean_gain']:+.9f} bits** (required ≥8 and >0); clean random-symbol nulls **{pilot['nulls_clean']}/12**. Pilot status: **{pilot['status']}**.",'',
        'POS samples independent reset base, motif and BE strings from the exact B2 model, then applies the same source geometry and 12% substitutions. NEG substitutes independent pooled-B2 unigram symbols for those latent strings, keeping frequencies and construction matched. REAL uses held-out public book windows. Each arm has 12 fresh independent keys; all 36 plants and 12 random-ciphertext null outputs are sealed together before any grading. No artificial conditioning on A ties is applied. The pilot is a power check, not recovery-gate credit.','']
    else:out+=['Pilot arms POS, NEG and REAL: **NOT RUN**, per failed calibration hurdles.','']
    if rung:
        s=rung['summary'];out+=[f"Fresh rung: **{s['B2_correct']}/32** exact B2 classes, **{rung['binding']['exact_valid']}/32** valid ≥98% exact-class choices; clean nulls **{rung['nulls_clean']}/32**. Material-tie wins **{s['material_wins']}/{s['material_n']}**, expected chance **{s['chance_expected']:.9f}**, exact one-sided Poisson-binomial p **{rung['binding']['p_value']:.12g}** (rational `{rung['exact_p_value']}`).",'']
    else:out+=['Fresh rung: **NOT RUN**, score unmeasured/32. Stage 3 is permitted only after all pilot requirements pass.','']
    if data.get('n9'):
        t=data['n9'];out+=[f"N9 fallback: {t.get('status')}; enumerated fraction {t.get('fraction')}, extrapolated full seconds {t.get('extrapolated_seconds')}. Fraction measures completed shuffle/reader blocks, with tuple fraction reported separately. Timing is conditional on this one packet and traversal order.",'']
    out+=['The pre-registered TIEBREAK_PASS test uses material cases only: each trial’s chance probability is exactly 1/w for the full A top-tie width w, and the inclusive upper tail is evaluated by rational Poisson-binomial dynamic programming. A B2 choice outside the A tie set counts as a loss. Clean matched nulls are required for any positive rung verdict. The null word-shape detector tries all six namings, words of length ≥4, training count ≥5; readable requires ≥5 eligible words and ≥80% hits. This is a shape proxy, not literal word recovery.','',
    '## Audit and limits','',
    'Outputs for every complete stage are sealed before evaluator answers are read for grading. Solver input files contain ciphertext and parameters only; answers occupy a separate evaluator directory. This is procedural separation within one executor, not OS-enforced blinding. Bulk catalogues, answers, executable, dictionary and source cache stay ignored, with SHA-256/size hashes in GENERATED_MANIFEST.json. REPRODUCE.md gives exact commands. FINAL_AUDIT.json rechecks copied-source pins, stage seals, planted truth membership and independent physical re-encryption of every catalogue representative.','',
    'No external posting/contact, Eye/private fixture/historical Eye answer access, game/save/login, installation, unrelated-process intervention, system/power settings or power/event-log access occurred. Paths for steps 524, 523 and 506 were not touched. No cipher SIGNAL, model-weight change, Tier 2 promotion or owner recovery-gate/actual-input authorization follows from this small synthetic rung. The owner’s standing 98% plus proven-equivalence gate remains unchanged.','',
    f"Charged checkpoint: {data.get('clock',{}).get('awake_seconds')} seconds; UTC {data.get('clock',{}).get('utc')}. Closeout remains under the same cap.",'',f"NEXT: {data.get('next', 'Use the measured material-tie profile to choose the next independent synthetic power test.')}",'']
    if data.get('blocker'):out+=['External blocker or limit: '+data['blocker'],'']
    return '\n'.join(out)

def finalize(data,fixture=None):
    text=render(data);v=decide(data)
    if fixture:
        save(f'generated/finalizer_fixtures/{fixture}.json',dict(verdict=v,report_sha256=hashlib.sha256(text.encode()).hexdigest()))
    else:
        (REPO/'notes/LANGUAGE_PRIOR_RUNG_C_N7_SHORT_TIEBREAK_20261030.md').write_text(text)
        save('VERDICT.json',dict(verdict=v,clock=data['clock'],next=data['next']))
        cells=data.get('calibration',{}).get('cells',[])
        numbers='; '.join(f"L{c['L']}: A {c['accuracy']}/32, median {c['median_catalogue']:g}, material {c['material_ties']}/32" for c in cells)
        pending=f"| Step 525 / Tier 1 | Short N7 texts and a pre-registered material-tie hurdle allow B2 to add information beyond A. | Exact exhaustive N7 catalogues; Q1 then Q2; POS/NEG/REAL power pilot before a fresh rung. | {v}: {numbers}. | [Report](../LANGUAGE_PRIOR_RUNG_C_N7_SHORT_TIEBREAK_20261030.md); no literal readable text or owner-gate credit. |\n\nWe measured how often short synthetic texts leave genuinely different plaintext classes tied under the exact baseline, then applied the frozen pilot decision. The verdict is {v}; no literal readable text appeared and no Eye input was used.\n"
        (REPO/'notes/pending/step525_IDEAS_ROWS.md').write_text(pending)
    return v

def rehearse():
    good=dict(control=True,qualified=True,pilot=dict(difference=4,positive=8,mean_gain=.1,nulls_clean=True),rung=dict(exact_valid=24,nulls_clean=True,material_n=12,p_value=.02))
    fixtures=[('FAILED_CONTROL',{**good,'control':False}),('NO_MISS_REGIME_N7',{**good,'qualified':False}),('UNPOWERED',{**good,'pilot':{**good['pilot'],'difference':3}}),('PILOT_ONLY_REAL',{**good,'pilot':{**good['pilot'],'positive':7}}),('PILOT_ONLY_NULL',{**good,'pilot':{**good['pilot'],'nulls_clean':False}}),('RUNG_C_PASS',good),('TIEBREAK_PASS',{**good,'rung':dict(exact_valid=23,nulls_clean=True,material_n=12,p_value=.0099)}),('PILOT_ONLY_RUNG',{**good,'rung':dict(exact_valid=23,nulls_clean=True,material_n=12,p_value=.01)}),('PILOT_ONLY_RUNG_NULL',{**good,'rung':dict(exact_valid=32,nulls_clean=False,material_n=12,p_value=.001)}),('INCOMPLETE',{**good,'incomplete':True})]
    outcomes={}
    for name,d in fixtures:
        expected='PILOT_ONLY' if name.startswith('PILOT_ONLY') else name
        got=finalize(d,name);assert got==expected,(name,got);outcomes[name]=got
    from fractions import Fraction as Q
    assert poisson_tail([Q(1,2)]*10,10)==Q(1,1024)
    assert poisson_tail([Q(1,2),Q(1,3)],1)==Q(2,3)
    assert poisson_tail([],0)==1
    save('FINALIZER_REHEARSAL.json',dict(status='PASS',actual_finalizer=True,fixtures=outcomes,exact_PB_checks=True,checkpoint=clock('finalizer_rehearsal_checkpoint')))
