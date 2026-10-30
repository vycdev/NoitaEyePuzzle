"""Pre-registered decisions and the actual report finalizer, step 531."""
from common import *
from fractions import Fraction as Q

def poisson_tail(probabilities, wins):
    # Exact copy of 525: inclusive rational Poisson-binomial upper tail.
    dp=[Q(1)]
    for p in probabilities:
        nxt=[Q(0)]*(len(dp)+1)
        for k,v in enumerate(dp):nxt[k]+=v*(1-p);nxt[k+1]+=v*p
        dp=nxt
    return sum(dp[wins:],Q(0))

def chance_band(ps):
    # Equal-tailed central 95% predictive band, inclusive endpoints.
    dp=[poisson_tail(ps,k)-poisson_tail(ps,k+1) for k in range(len(ps)+1)]
    lo=next(k for k in range(len(dp)) if sum(dp[:k+1])>=Q(1,40))
    hi=next(k for k in range(len(dp)) if sum(dp[:k+1])>=Q(39,40))
    return [lo,hi]

def power_prediction(widths,p):
    ps=[Q(1,w) for w in widths];n=len(ps)
    critical=next((k for k in range(n+1) if poisson_tail(ps,k)<Q(1,100)),n+1)
    power=poisson_tail([p]*n,critical)
    return dict(n=n,critical_wins=critical,chance_expected=float(sum(ps)),chance_expected_exact=str(sum(ps)),chance_band95=chance_band(ps),predicted_p=float(p),predicted_p_exact=str(p),power=float(power),power_exact=str(power),passed=power>=Q(4,5))

def decide(d):
    if not d.get('control',False):return 'FAILED_CONTROL'
    if d.get('incomplete'):return 'INCOMPLETE'
    s=d.get('power')
    if s is None:return 'INCOMPLETE'
    if not s['passed']:return 'PRIOR_TOO_WEAK_N7'
    p=d.get('pilot')
    if p is None:return 'INCOMPLETE'
    if not p['passed']:return 'UNPOWERED_CONDITIONAL'
    r=d.get('rung')
    if r is None:return 'INCOMPLETE'
    if not r['complete'] or not r['nulls_clean']:return 'TIEBREAK_NONE'
    if Q(r['exact_p_value'])<Q(1,100):return 'TIEBREAK_PASS'
    if Q(r['exact_p_value'])<Q(1,10):return 'TIEBREAK_WEAK'
    return 'TIEBREAK_NONE'

def rest_decision(verdict,n9):
    resting=verdict in ('PRIOR_TOO_WEAK_N7','UNPOWERED_CONDITIONAL','TIEBREAK_NONE')
    eligible=bool(n9 and n9['extrapolated_seconds']<3600)
    return dict(N7_rests=resting,N9_timing_eligible=eligible,rule='N7 rests on any of the three specified negative verdicts; N9 continuation requires block-based extrapolated full time strictly below 3600 seconds. This does not itself authorize a new task.')

def render(d):
    v=decide(d);s=d.get('stage1');p=d.get('pilot_detail');r=d.get('rung_detail');n=d.get('n9');a=d.get('audit',{})
    out=['# Conditional language-prior tie-breaking at N7 — step 531','',f'**Verdict: {v}.** No literal readable text appeared. All plaintexts are synthetic vowel/consonant/space classes; no Eye input was read, hashed or fitted.','',
    'Owner/orchestrator direction, lane 2. Conservative start **2026-10-30 06:12:32 UTC**; hard cap 12,600 measured monotonic seconds on the never-sleep Mac. One numerical worker and one thread per numerical library; task-local ignored caches and bulk files. PRIORITY.json records the lower-priority request. Shared ledgers, maps, README, AGENTS and other pending files are untouched.','',
    '## Freeze and controls','',
    'PROTOCOL.json was written before any new case. It fixes N=7, L=13, the complete step-525 enumerator, exact Fraction A weights, byte-pinned 448 B2 source model and training-only word-shape detector. A material tie requires truth in the exact A maximum set and an alternative differing in more than 2% of all 125 characters under every global naming. The full A tie width w is retained, including gate-equivalent classes. Exact B2 global class-MAP truth is a win; a B2 choice outside the A tie is a loss.','',
    'All verdict branches and boundaries are exercised through this actual finalizer before new generation. The first two original step-518 oracle fixtures compare complete class sets and integer coefficient counts with the independent Python scatter decoder; any mismatch means FAILED_CONTROL. COPY_PINS.json preserves the source origins, SOURCE_REBUILD_ORIGINAL.json preserves the earlier independent corpus/model rebuild, and FINAL_AUDIT.json checks the frozen bytes.','',
    'Conditional selection sees only sealed A outputs and evaluator truth membership/distances. It never sees B2 scores. Every generated candidate is retained with a reason (material tie, untied, nonmaterial tie, or strict A miss). After collection, all candidate and null B2 outputs are sealed together before any B2 win or margin grading. Answers and solver inputs occupy separate directories. This is procedural separation within one executor, not OS-enforced blinding.','',
    '## Stage 1: exact power prediction','']
    if s:
        out+=['| Diagnostic source | Kept/generated | B2 wins | Chance expectation | One-sided p | Truth-minus-best-rival margin, bits (min / Q1 / median / Q3 / max) | Mean margin |','|---|---:|---:|---:|---:|---|---:|']
        for arm,x in s['samples'].items():
            m=x['margin_bits'];out.append(f"| {arm} | {x['n']}/{x['generated']} | {x['wins']}/{x['n']} | {x['chance_expected']:.9g} | {x['p_value']:.9g} | {' / '.join(f'{z:.9g}' for z in m['quantiles'])} | {m['mean']:+.9g} |")
        z=s['prediction'];out+=['',f"The pre-registered POS estimate is **p_POS={z['predicted_p_exact']} ({z['predicted_p']:.6%})**, using only the 40 fresh B2-sampled material ties. The earlier held-out-book calibration is a separate diagnostic, not pooled into a different source law. At n=40, the exact 1/w Poisson-binomial null requires **{z['critical_wins']} wins** for strict p<.01. Exact binomial alternative power at the plug-in p_POS is **{z['power']:.6%}** (required ≥80%). The same 40 observed POS tie widths define the prospective null schedule. This is a plug-in prediction, not a confidence guarantee on unknown power.",'',
        'Margins use the full finite B2 class weights and all latent/naming marginalizations, with the unchanged scorer’s Float64 arithmetic. The normalization cancels in each truth-versus-best-A-tied-rival log-posterior difference; zero means a numerical B2 tie. Exact refers to exhaustive catalogues and unchanged finite sums, not arbitrary-precision transcendental arithmetic. Per-rival margins, exact win indicators, posterior bits gained and selection records are in STAGE1.json; bulk class arrays remain ignored.','']
    else:out+=['Not completed; see control or limit receipt.','']
    out+=['## Stages 2 and 3','']
    if p:
        out+=['| Conditional pilot arm | Material/generated | B2 wins | Chance wins | One-sided exact p | 95% chance band |','|---|---:|---:|---:|---:|---|']
        for arm,x in p['arms'].items():out.append(f"| {arm} | {x['n']}/{x['generated']} | {x['wins']} | {x['chance_expected']:.9g} | {x['p_value']:.9g} | {x['chance_band95']} |")
        out+=['',f"Pilot status: **{'PASS' if p['passed'] else 'UNPOWERED_CONDITIONAL'}**; POS−NEG wins {p['difference']}; clean nulls {p['nulls_clean_count']}/12. Passing requires 20 ties per arm within 80 generated, POS p<.05, POS−NEG≥3, NEG inside its inclusive 95% chance band, and clean nulls.",'']
    else:out+=['Conditional pilot POS/NEG/REAL: **NOT RUN**, as required by the Stage 1 stop. Their wins, p-values and null outcomes are unmeasured, not zero.','']
    if r:
        x=r['summary'];out+=[f"Sealed REAL rung: **{v}**, {x['wins']}/{x['n']} wins versus {x['chance_expected']:.9g} chance, exact one-sided p={x['p_value']:.12g}; clean nulls {r['nulls_clean_count']}/12. Mean equivalent truth-posterior bits gained per tie: {x['posterior_gain_bits']['mean']:+.9g}; realized choice-rate enrichment: {x['choice_enrichment_bits']:+.9g} bits/tie.",'']
    else:out+=['Sealed REAL rung: **NOT RUN**, per the preceding gate. No recovery-gate credit or actual-input authorization.','']
    out+=['## Stage 4: N9 timing and rest rule','']
    if n:
        out+=[f"One N9 packet, same L=13 source geometry: **{n['status']}** in {n['stats']['seconds']:.6f} seconds. Completed shuffle/reader blocks {n['stats']['blocks']}/{n['full_shuffle_reader_blocks']} ({n['fraction']:.9%}); legal tuple fraction {n['tuple_fraction']:.9%}. Linear full-time extrapolation: **{n['extrapolated_seconds']:.6f} seconds ({n['extrapolated_seconds']/3600:.6f} hours) per packet**, with tuple-based estimate {n['tuple_extrapolated_seconds']:.6f} seconds. One packet and traversal order limit this estimate; no partial N9 catalogue is graded.",'']
    else:out+=['N9 probe incomplete; see the named limit receipt.','']
    rest=rest_decision(v,n);out+=[f"Pre-registered rest decision: N7 rests = **{rest['N7_rests']}**; N9 timing eligible (<1 hour/packet) = **{rest['N9_timing_eligible']}**. Eligibility does not establish N9 language-prior power or authorize Eye fitting.",'',
    '## Audit and scope','',f"Final audit: **{a.get('status','not available')}**; {a.get('planted_truths',0)} planted truth memberships, {a.get('representatives',0)} independently re-encrypted catalogue representatives, {a.get('seals',0)} input/output seals. No modification of historical experiments, steps 523/524 paths, other clones or shared ledgers. No private fixture or historical Eye answer access, game/save/login, external posting/contact, package installation, unrelated-process intervention, system/power settings or event-log access occurred. No cipher SIGNAL, Tier 2 promotion, model weight change or owner recovery-gate credit follows. The owner’s 98% plus proven-equivalence gate is unchanged.",'',
    'Compact receipts and copied task-local code are in results/language_prior_tiebreak_conditional_n7_20261030/. Bulk catalogues, evaluator answers, model/dictionary, native tables and binaries are ignored; GENERATED_MANIFEST.json records their sizes and SHA-256 hashes. REPRODUCE.md gives commands and all seed namespaces.','',
    f"Charged checkpoint: {d.get('clock',{}).get('awake_seconds')} seconds, UTC {d.get('clock',{}).get('utc')}. Closeout stays inside the same cap.",'']
    if d.get('blocker'):out+=['Genuine limit or external blocker: '+d['blocker'],'']
    out+=['NEXT: '+d.get('next','Choose the next synthetic test from the frozen rest rule.'),'']
    return '\n'.join(out)

def finalize(d,fixture=None):
    report=render(d);v=decide(d)
    if fixture:save(f'generated/finalizer_fixtures/{fixture}.json',dict(verdict=v,report_sha256=hashlib.sha256(report.encode()).hexdigest()))
    else:
        (REPO/'notes/LANGUAGE_PRIOR_TIEBREAK_CONDITIONAL_N7_20261030.md').write_text(report)
        save('VERDICT.json',dict(verdict=v,rest=rest_decision(v,d.get('n9')),next=d['next'],checkpoint=d['clock']))
        s=d.get('stage1');z=s['prediction'] if s else {}
        pending=f"| Step 531 / Tier 1 | Frozen B2 selects truth more often than chance on material A ties at N7. | Conditional-on-ties exact power prediction, gated sealed pilot/rung; one N9 timing packet. | {v}; p_POS={z.get('predicted_p')}, power={z.get('power')}; N9 seconds/packet={d.get('n9',{}).get('extrapolated_seconds')}. | [Report](../LANGUAGE_PRIOR_TIEBREAK_CONDITIONAL_N7_20261030.md); no literal readable text or owner-gate credit. |\n\nWe measured how much the frozen language prior helps when the exact baseline leaves materially different synthetic texts tied, and applied the frozen power stop. The verdict is {v}; no literal readable text appeared, and the separate N9 probe measured the cost of a larger exact catalogue.\n"
        (REPO/'notes/pending/step531_IDEAS_ROWS.md').write_text(pending)
    return v

def rehearse():
    good=dict(control=True,power=dict(passed=True),pilot=dict(passed=True),rung=dict(complete=True,nulls_clean=True,exact_p_value='1/1000'))
    cases=[('FAILED_CONTROL',{**good,'control':False}),('INCOMPLETE',{**good,'incomplete':True}),('PRIOR_TOO_WEAK_N7',{**good,'power':dict(passed=False)}),('UNPOWERED_CONDITIONAL',{**good,'pilot':dict(passed=False)}),('TIEBREAK_PASS',good),('TIEBREAK_WEAK',{**good,'rung':dict(complete=True,nulls_clean=True,exact_p_value='1/100')}),('TIEBREAK_NONE',{**good,'rung':dict(complete=True,nulls_clean=True,exact_p_value='1/10')}),('TIEBREAK_NONE_NULL',{**good,'rung':dict(complete=True,nulls_clean=False,exact_p_value='1/1000')}),('TIEBREAK_NONE_CAP',{**good,'rung':dict(complete=False,nulls_clean=True,exact_p_value='1/1000')}),('INCOMPLETE_POWER',dict(control=True)),('INCOMPLETE_PILOT',dict(control=True,power=dict(passed=True))),('INCOMPLETE_RUNG',dict(control=True,power=dict(passed=True),pilot=dict(passed=True)))]
    outcomes={}
    for name,d in cases:
        expected='TIEBREAK_NONE' if name.startswith('TIEBREAK_NONE') else 'INCOMPLETE' if name.startswith('INCOMPLETE') else name
        got=finalize(d,name);assert got==expected;outcomes[name]=got
    assert poisson_tail([Q(1,2)]*10,10)==Q(1,1024)
    assert poisson_tail([Q(1,2),Q(1,3)],1)==Q(2,3)
    assert poisson_tail([],0)==1
    assert not power_prediction([2]*40,Q(1,2))['passed']
    assert power_prediction([2]*40,Q(1))['passed']
    assert not rest_decision('PRIOR_TOO_WEAK_N7',dict(extrapolated_seconds=3600))['N9_timing_eligible']
    assert rest_decision('PRIOR_TOO_WEAK_N7',dict(extrapolated_seconds=3599))['N9_timing_eligible']
    save('FINALIZER_REHEARSAL.json',dict(status='PASS',actual_finalizer=True,fixtures=outcomes,exact_PB_checks=True,checkpoint=clock('stage0_rehearsal_checkpoint')))
