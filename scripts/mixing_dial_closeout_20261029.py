"""Independent saved-packet checks and compact research closeout."""
from mixing_dial_flatness_20261029 import ROOT,OUT,GEN,START,GRID,CAPS,read,put,pin,clock,verify,quant,rank
import json, math, pathlib, sys
import numpy as np
from scipy.stats import spearmanr

NEXT='Freeze a total version of eyeVariant that handles zero optional-copy draws, then run four fresh confirmatory cohorts without replacing failed draws.'
def loadrows(name):return [json.loads(s) for s in (GEN/name).read_text().splitlines()]
def stopped_receipt():
    if (OUT/'CONFIRM.json').exists():return
    jobs=json.loads((GEN/'confirm_jobs.json').read_text());rows=loadrows('confirm_packets.jsonl');failed=jobs[len(rows)]
    clockrows=[json.loads(s) for s in (OUT/'CLOCK.jsonl').read_text().splitlines()]
    t0=next(r['awake_seconds'] for r in clockrows if r['stage']=='4 before')
    t1=next(r['awake_seconds'] for r in clockrows if r['stage']=='stage4 FAILURE checkpoint')
    put('CONFIRM.json',dict(status='STOP_SOURCE_UNPACKABLE',n_requested=1600,n_completed=len(rows),failed_job=failed,reason='Unchanged eyeVariant returns UNPACKABLE when original R1 optional motif memberships are all absent. This return precedes forced-copy insertion. No replacement, retry, later cell, or sensitivity encryption followed.',cells=[dict(cell=i,m=m,requested=400,completed=sum(r['cell']==i for r in rows),status='INCOMPLETE' if i==0 else 'NOT_RUN',raw_p=None,corrected_p=None) for i,m in enumerate([8,4,16,'full'])],partial_descriptive=quant([r['flatness'] for r in rows]),partial_languages=dict(EN=sum(r['book']['language']=='en' for r in rows),FI=sum(r['book']['language']=='fi' for r in rows)),sensitivity_status='NOT_RUN',floor=8/401,formal_ranks_available=False,seconds=t1-t0))
    put('DEVIATIONS.json',dict(source_stop='Frozen stop obeyed at364/1600 confirm plants; no replacements or continuations. Historical exact source retained.',cache='A syntax compilation created one task-owned .pyc under scripts/__pycache__; it was immediately moved to this task generated/cache. No historical cache was changed.',reference='Old scalar rows do not retain number of>=4offset body pairs; marked unavailable, not regenerated.'))
def audit():
    verify();clock('validation before')
    names=['stage1','pilot','sweep','confirm','sensitivity'];checks=[];characters=0;max_error=0.;packets=0
    for name in names:
        p=GEN/(name+'_packets.jsonl')
        if not p.exists():continue
        rows=loadrows(p.name)
        for r in rows:
            S=r['S'];assert list(map(len,S))==[98,102,117,101,136,123,118,119,113]
            counts=[np.bincount(s,minlength=83) for s in S];c=sum(counts)
            assert len(c)==83 and sum(c)==1027
            x=float(sum((v-1027/83)**2/(1027/83) for v in c))
            error=abs(x-r['flatness']);max_error=max(max_error,error);assert error<1e-9
            assert all(a!=b for s in S for a,b in zip(s,s[1:]))
            assert r['roundtrip_characters']==1027;characters+=1027;packets+=1
            if 'H' in r:
                mask=[set() for _ in S]
                for h in r['H']:
                    mask[h['i']].update(range(h['start'],h['end']))
                    mask[h['j']].update(range(h['other_start'],h['other_end']))
                assert [[i in m for i in range(len(s))] for s,m in zip(S,mask)]==r['repeat_mask']
        groups=[]
        for m in dict.fromkeys(r['m'] for r in rows):
            a=[r for r in rows if r['m']==m];books=sorted(set(r['book']['id'] for r in a));en=sum(r['book']['language']=='en' for r in a)
            assert len(books)==9
            if name!='confirm':assert en==len(a)//2
            groups.append(dict(m=m,n=len(a),EN=en,FI=len(a)-en,books=books,balanced=en==len(a)//2))
        checks.append(dict(cohort=name,n=len(rows),groups=groups))
    # Recompute stage1 named statistics using direct expected-count formula and scipy Spearman.
    # Eye access here is only the already-produced packet, for the same frozen summary audit.
    stats=json.loads((GEN/'stage1_statistics.json').read_text())
    packets1=loadrows('stage1_packets.jsonl');eye=loadrows('eye_packets.jsonl')[0]
    comparisons=0
    for p,r in [(eye,read('STAGE1.json')['eye'])]+list(zip(packets1,stats)):
        S=p['S'];om=[set(range(n)) for n in [24,24,24,5,9,5,20,20,20]]
        rm=[{i for i,v in enumerate(s) if v} for s in p['repeat_mask']]
        masks={'b':om,'c':rm,'bc':[a|b for a,b in zip(om,rm)]}
        for name,mask in masks.items():
            flat=[x for s,m in zip(S,mask) for i,x in enumerate(s) if i not in m];N=len(flat);cc=[flat.count(x) for x in range(83)]
            x=sum((v-N/83)**2/(N/83) for v in cc)
            assert abs(x-r[name])<1e-9;assert N==r['kept'][name];comparisons+=1
        for name in ['all','bc']:
            mask=[set() for s in S] if name=='all' else masks['bc']
            cc=[np.bincount([x for i,x in enumerate(s) if i not in m],minlength=83) for s,m in zip(S,mask)]
            first=sum(np.bincount([x for i,x in enumerate(s) if i<len(s)//2 and i not in m],minlength=83) for s,m in zip(S,mask))
            second=sum(np.bincount([x for i,x in enumerate(s) if i>=len(s)//2 and i not in m],minlength=83) for s,m in zip(S,mask))
            for k,a,b in [('EW',sum(cc[::2]),sum(cc[1::2])),('halves',first,second)]:
                rho=float(spearmanr(a,b).statistic);assert abs(rho-r['persistence'][name][k]['rho'])<1e-12;comparisons+=1
    if (OUT/'CONFIRM.json').exists() and read('CONFIRM.json')['status']=='COMPLETE':
        a=loadrows('confirm_packets.jsonl')
        for r in read('CONFIRM.json')['rows']:
            rr=rank([p['flatness'] for p in a if p['cell']==r['cell']],155.447)
            assert rr['raw_p']==r['raw_p'] and min(1,4*rr['raw_p'])==r['corrected_p']
        assert 8/401<.05
    io=[]
    for name in ['stage1','packing','pilot','sweep','confirm','sensitivity']:
        f=GEN/(name+'_IO.json')
        if not f.exists():continue
        r=json.loads(f.read_text());assert not any('EYE_' in s or s=='data/derived/messages.json' or '/scratch/' in s for s in r['files']);io.append(r)
    put('VALIDATION.json',dict(status='PASS',synthetic_packets=packets,physical_and_roundtrip_characters=characters,adjacent_doubles=0,independent_flatness_max_error=max_error,independent_stage1_statistic_comparisons=comparisons,cohorts=checks,synthetic_IO_checks=io,eye_audit='Only saved stage1 packet, identical frozen b/c/bc and persistence summaries; no further original input read, key inference or text recovery.',historical_pins_unchanged=True,owner_gate_credit=0))
    clock('validation checkpoint')
def interval(x):return f"{x[0]:.3f}–{x[1]:.3f}"
def table(headers,rows):return ['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |']+['| '+' | '.join(map(str,r))+' |' for r in rows]
def fmt(x):return f'{x:.6g}' if isinstance(x,(float,int)) else str(x)
def bounds(x):return '['+', '.join(fmt(v) for v in x)+']'
def profile():
    s=read('SWEEP.json');selected=next(r for r in s['rows'] if r['m']==s['m_star']);refs=s['references'];rows=[]
    for k in ['passages','pairs_ge4','max_offsets','extras_ratio']:
        rr=[r[k]['central90'] for r in refs if k in r];v=selected[k]['median']
        rows.append(dict(feature=k,selected_median=v,reference_ranges=rr,verdict=('INSIDE' if min(x[0] for x in rr)<=v<=max(x[1] for x in rr) else 'OUTSIDE') if rr else 'UNAVAILABLE'))
    for k in ['closures','relations']:
        rows.append(dict(feature=k,selected_median_bounds=selected[k]['median_bounds'],reference_ranges=[r[k]['central90_outer'] for r in refs if k in r],verdict='INDETERMINATE_CENSORING'))
    a=[r for r in loadrows('sweep_rows.jsonl') if r['m']==s['m_star']]
    proven=sum(r['counter']['relations']>0 for r in a)
    put('ISOMORPH_COMPARISON.json',dict(m_star=s['m_star'],rows=rows,noncommuting_proven=proven,n=len(a),overall='Common passage/offset/extras median overlap is reported per feature; full fingerprint survival is not established because the historical pair-count reference is unavailable and closure/relation distributions are censored.',reference='Saved step74 eye-law rows only; no retired joint lookup or stability rerun.'))
def report():
    verify();clock('report before');s1=read('STAGE1.json');pilot=read('PILOT.json');s=read('SWEEP.json');c=read('CONFIRM.json');v=read('VALIDATION.json');iso=read('ISOMORPH_COMPARISON.json');elapsed=clock('report checkpoint')
    sha=read('PROTOCOL_SHA.json')['sha256'];e=s1['eye'];star=s['m_star']
    lines=['# Mixing dial and flatness — October 29, 2026','',
        '**No readable Eye text appeared. The frozen Stage 1 rule calls the excess persistent, but the extra clean-position check does not show persistent label bias.**','',
        f"Owner/orchestrator Tier 1. Start **{START.isoformat()}**; hard cap 10,800 measured awake seconds, including closeout. Report checkpoint **{elapsed:.3f} seconds**; later checks and Git time are in [CLOCK.jsonl](../results/mixing_dial_flatness_20261029/CLOCK.jsonl). No subagents, unknown-key fitting, owner-gate credit or Tier 2 promotion. AGENTS.md was not edited. **Stage 4 stopped on a source-generation failure after 364/1,600 requested plants; no confirmatory verdict is available.**",'',
        '## Frozen design and scope','',
        f"[PROTOCOL.json](../results/mixing_dial_flatness_20261029/PROTOCOL.json) SHA256 `{sha}` was sealed before plants. Trials use the new 28-million namespace, disjoint from steps 66–74. All nine pinned book hashes verified; every completed cohort contains all nine books and equal numbers of English and Finnish draws. The incomplete confirmation has 200 English and 164 Finnish plants because frozen job order exhausts English first. No downloads or installs were needed. These are finite-book, manufactured-opening source simulations, not unseen-source validation.",'',
        'The finite dial uses a common random 83-cycle, the existing separated read-bank prior, and one fixed letter-specific product of m independent random transpositions. Endpoints within each transposition differ; overlaps and cancellations between transpositions are allowed. A complete product is redrawn only to satisfy the historical universal no-adjacent-double condition. The same initial deck resets for each of nine bodies. Emission precedes the composed update S(T_b). The full endpoint is the exact historical full-XGAK prior, with its original update-before-slot-zero convention. It is a separate reference prior, not a proved limiting distribution of the finite dial. Common bases for finite m are paired at sweep trials; the two pilot groups and four confirmatory cells have fresh independent trial sets.','',
        'The source is unchanged step 68 eyeVariant: conditioned opening tree, 12 percent background changes, a public motif capped at 30 characters, four forced copies at lags 30 and 35, and optional copies with nominal membership 0.6. Sensitivity changes optional membership to 0.3 or 0.9 while retaining all four forced copies. No plant was replaced or selected by its ciphertext. The retired joint lookup and its reference-sample stability were not run.','',
        '## Stage 1: decomposition','',
        'Every statistic uses 83 bins and c1 bodies only. Pearson flatness is (83 Σ count² − N²)/N, with expected counts N/83. The opening mask removes each body’s longest shared prefix and retains the fork character: 151 positions, leaving 876. The repeat mask removes the 363 endpoints of nontrivial passage-only repeat-map classes, leaving 664. The union mask leaves 513. Plants use their own frozen-detector endpoint masks through the same statistics code. These masks do not certify plaintext equality.','']
    wanted=['flatness','b','c','bc','all.EW','all.halves','bc.EW','bc.halves']
    labels={'flatness':'All positions','b':'No shared openings (b)','c':'No repeat-map endpoints (c)','bc':'Neither opening nor repeat endpoints','all.EW':'E/W count correlation','all.halves':'First/second-half correlation','bc.EW':'Clean E/W correlation','bc.halves':'Clean half correlation'}
    lines+=table(['Statistic','Eye','Cycle3 median [90%]','Eye ≤ / ≥, n64','Full median [90%]','Eye ≤ / ≥, n64'],[[labels[k],fmt(next(r for r in s1['ranks'] if r['stat']==k)['eye']),*[z for m in ['cycle3','full'] for r in s1['ranks'] if r['m']==m and r['stat']==k for z in [f"{r['median']:.3f} [{interval(r['central90'])}]",f"{r['le']} / {r['ge']}"]]] for k in wanted])
    lines+=['',f"**Frozen verdict: {s1['verdict']}.** The opening-removed value {e['b']:.3f} is outside the full reference central 90 percent, so the required conjunction of (b) and (c) fails. The combined-removal value {e['bc']:.3f} lies inside its full reference range, and clean E/W persistence vanishes. Thus ‘persistent’ here means failure of that specific source-comparison stop rule; it does not establish a lasting label preference. The full study proceeded as frozen.",'',
        'The baseline permutes the second label-count vector 999 times within each packet, preserving each count distribution. Positive-correlation add-one p-values describe label alignment conditional on those counts; they are descriptive and uncorrected. E/W grouping has five east bodies and four west bodies. Half splits occur at floor(body length/2), then counts pool across bodies.','']
    lines+=table(['Positions','Split','Eye rho','Permutation median [90%]','Positive p'],[[name,k,f"{r['rho']:.6f}",f"{r['baseline']['median']:.6f} [{interval(r['baseline']['central90'])}]",r['positive_p']] for name in ['all','bc'] for k,r in e['persistence'][name].items()])
    lines+=['','Per-body Pearson values use that body’s own length, without pooling or a shared expected count. All ranks below are descriptive.','']
    names=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
    lines+=table(['Body','N','Eye X²','Cycle3 Eye ≤ / ≥','Full Eye ≤ / ≥'],[[name,n,f"{e['per_body'][i]:.3f}",*[f"{r['le']} / {r['ge']}" for m in ['cycle3','full'] for r in s1['ranks'] if r['m']==m and r['stat']==f'body{i}']] for i,(name,n) in enumerate(zip(names,[98,102,117,101,136,123,118,119,113]))])
    lines+=['','Top ten pooled Eye labels (zero-based IDs; ties by ID): '+', '.join(f"{r['label']}: {r['count']}" for r in e['top10'])+'. Expected pooled count is 1027/83 = 12.3735. Per-body top tens and all plant top tens are retained in the Stage 1 receipt and ignored generated statistics.','',
        '## Stage 2: power and validation','',
        f"Packing passed 200/200 at each nominal membership 0.3, 0.6 and 0.9. The independent 32-plant pilot medians were {pilot['summaries']['2']['median']:.3f} at m=2 and {pilot['summaries']['16']['median']:.3f} at m=16; two-sided asymptotic Mann–Whitney p={pilot['MW_p']:.8g}, below .01. All 64 pilot packets roundtripped, spanning {pilot['roundtrip_characters']:,} characters, with zero adjacent doubles. Key permutations and universal no-double bank conditions were checked before measurement.",'',
        '## Stage 3: mixing sweep','',
        f"Each grid value has {s['n_per_m']} fresh plants, half English and half Finnish. Quantiles use inverse empirical CDF, including the lower median. The published three-decimal Eye scalar 155.447 is used unchanged for all sweep/confirmatory comparisons. The smallest and largest grid values containing it in the central 90 percent are **{s['smallest']} and {s['largest']}**. The mandated closest-median selection gives **m*={star}**. This is descriptive grid selection using an already-exposed scalar, not key recovery or evidence of a unique parameter.",'']
    lines+=table(['m','Flatness median [90%]','No openings median [90%]','E/W rho median [90%]','Half rho median [90%]'],[[r['m'],*[f"{r[k]['median']:.3f} [{interval(r[k]['central90'])}]" for k in ['flatness','b','rho_EW','rho_halves']]] for r in s['rows']])
    lines+=['','The detector is the unchanged step 58 canonical cross-body detector. Extras exclude only exact A–E coordinates; denominator max(1,passages). A pair count means body pairs with at least four distinct offsets. All counts include accidental detector hits.','']
    lines+=table(['m','Passages median [90%]','≥4-offset pairs median [90%]','Max offsets median [90%]','Extras/passages median [90%]','Counter ok / ABOVE / cap'],[[r['m'],*[f"{r[k]['median']:.3f} [{interval(r[k]['central90'])}]" for k in ['passages','pairs_ge4','max_offsets','extras_ratio']],f"{r['closures']['exact']} / {r['closures']['ABOVE']} / {r['closures']['caps']}"] for r in s['rows']])
    lines+=['','The unchanged length-8 native counter has 120 seconds and two billion nodes per packet. Its historical early stop at 1,381 closures or 2,381 noncommuting relations is preserved. If that stop occurs, the offending count is a lower bound; the other count can remain unmeasured. Bounds below include every packet; Infinity denotes censoring. Partial values are never treated as exact distributions.','']
    lines+=table(['m','Closure median bounds','Closure central90 outer','Relation median bounds','Relation central90 outer'],[[r['m'],*[bounds(r[k][q]) for k in ['closures','relations'] for q in ['median_bounds','central90_outer']]] for r in s['rows']])
    lines+=['',f"At m*={star}, noncommuting relations are directly proven in {iso['noncommuting_proven']}/{iso['n']} plants. The comparison against saved step 74 cohorts is:",'']
    lines+=table(['Feature','Selected median / bounds','Cycle3, full central90 ranges','Result'],[[r['feature'],fmt(r.get('selected_median')) if 'selected_median' in r else bounds(r['selected_median_bounds']),'; '.join(bounds(x) for x in r['reference_ranges']) or 'not retained in old scalar rows',r['verdict']] for r in iso['rows']])
    lines+=['','**Full isomorph-fingerprint survival is not established.** The passage, maximum-offset and extras-ratio comparisons are determinate; historical four-offset-pair counts were not saved in the allowlisted scalar reference, and native closure/relation distributions are censored. These limitations are not replaced by the retired joint score. The compact receipt preserves per-feature conclusions.','',
        '## Stage 4: fresh confirmation','']
    if c['status']=='COMPLETE':
        lines+=['Four independent fresh 400-plant cells use the selected value, its two grid neighbours and a separate full-XGAK reference. The raw two-sided inclusive add-one rank p is min(1, 2(1+min(number≤Eye, number≥Eye))/401). Bonferroni multiplies by four. The smallest attainable corrected p is **8/401 = 0.0199501**, below .05.','']
        lines+=table(['Cell','m','Median [90%]','Eye ≤ / ≥','Raw p','Bonferroni4 p'],[[r['cell'],r['m'],f"{r['median']:.3f} [{interval(r['central90'])}]",f"{r['le']} / {r['ge']}",f"{r['raw_p']:.8f}",f"{r['corrected_p']:.8f}"] for r in c['rows']])
        lines+=['',f"**m*={star}: {'COMPATIBLE' if c['m_star_compatible'] else 'INCOMPATIBLE'} under the frozen corrected rule. Full-XGAK: {'INCOMPATIBLE' if c['full_incompatible'] else 'NOT REJECTED'}.** Compatibility is conditional on this source/key prior and finite statistic; it does not identify the cipher. The fresh reference could attain corrected significance by design, whether or not its observed rank does.",'','Copy-dose sensitivity is descriptive, with fixed four-copy cores and 128 balanced plants per dose.','']
        lines+=table(['Nominal optional membership','n','Flatness median [90%]'],[[r['nominal_membership'],r['n'],f"{r['median']:.3f} [{interval(r['central90'])}]"] for r in c['sensitivity']])
    else:
        lines += [f"**Stage 4 status: {c['status']}.** The failed source trial was **{c['failed_job']['trial']}**, cell {c['failed_job']['cell']} at m={c['failed_job']['m']}. The exact inherited eyeVariant source returns UNPACKABLE when all optional memberships are absent, before its adapter can insert the four forced copies. The 200-plan packing pilot did not encounter this rare boundary case. No key was generated for the failed draw.",'',
            f"The explicit stage-failure stop was obeyed after **{c['n_completed']}/1,600** plants: the selected cell has 364/400 and the other three cells were not started. There was no replacement draw, source-law repair, retry or sensitivity encryption. The partial sample is not language-balanced (200 EN,164 FI), so its descriptive median {c['partial_descriptive']['median']:.3f} [{interval(c['partial_descriptive']['central90'])}] is not substituted for the frozen 400-plant comparison.",'',
            '**All four confirmatory raw and corrected p-values are unavailable. The m* compatibility and full-XGAK incompatibility verdicts are unavailable.** The planned two-sided Bonferroni-four attainable floor was **8/401 = 0.0199501 < .05**, satisfying the design requirement; it was not realized in a completed cohort. Both nominal 0.3/0.9 sensitivity arms are NOT_RUN. [Failure receipt](../results/mixing_dial_flatness_20261029/CONFIRM.json) preserves counts, job and cause.']
    lines+=['','## Verification, timing and preservation','',
        f"Independent direct-formula replay checked {v['synthetic_packets']:,} synthetic packets and {v['physical_and_roundtrip_characters']:,} physically replayed/roundtripped characters; maximum flatness discrepancy {v['independent_flatness_max_error']:.3g}. An independent mask implementation and scipy Spearman verified {v['independent_stage1_statistic_comparisons']:,} Stage 1 summaries. All synthetic original-file I/O audits exclude Eye messages/maps and scratch. Only explicit Stage 1 mode opened the original Eye messages and named repeat map; a later audit used the saved packet for exactly those same frozen summaries. All historical pins and AGENTS.md match. No unrelated process, private fixture, historical answer, game/save, login, external post, power/system setting or event log was accessed.",'']
    clocks=[json.loads(x) for x in (OUT/'CLOCK.jsonl').read_text().splitlines()];timing=[]
    for i in range(5):
        rr=[r for r in clocks if r['stage'].startswith(str(i)+' ')]
        if rr:timing.append([i,f"{c['seconds'] if i==4 else rr[-1]['awake_seconds']-(0 if i==0 else rr[0]['awake_seconds']):.3f}",CAPS[i]])
    lines+=table(['Stage','Charged seconds','Cap seconds'],timing)
    lines+=['','All task writes, caches, logs and native build products are inside the repository. Only one compute child ran at a time; numerical libraries and Node compute pools were limited to one. No helper remains running. Ignored generated files have a committed size/hash manifest, exact commands and pinned sources in [REPRODUCE.md](../results/mixing_dial_flatness_20261029/REPRODUCE.md). Compact primary receipts are [STAGE1.json](../results/mixing_dial_flatness_20261029/STAGE1.json), [SWEEP.json](../results/mixing_dial_flatness_20261029/SWEEP.json), [CONFIRM.json](../results/mixing_dial_flatness_20261029/CONFIRM.json) and [VALIDATION.json](../results/mixing_dial_flatness_20261029/VALIDATION.json).','',f'NEXT: {NEXT}','']
    (ROOT/'notes/MIXING_DIAL_FLATNESS_20261029.md').write_text('\n'.join(lines))
    ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();pending=ROOT/'notes/pending';folded=[]
    if pending.exists():
        for p in sorted(pending.glob('*_IDEAS_ROWS.md')):old+='\n\n'+p.read_text();folded.append(str(p.relative_to(ROOT)));p.unlink()
    medians=', '.join(f"{r['m']}:{r['flatness']['median']:.2f}" for r in s['rows'])
    rows=[['2026-10-29 / Tier 1 / MDF-decomposition','Excess flatness remains after shared openings and repeat-map endpoints are removed.','64 fresh cycle3 and 64 full plants; identical deterministic masks and999 label permutations. ',f"UNCLEAR: b={e['b']:.3f},c={e['c']:.3f}; frozen persistent verdict; union={e['bc']:.3f} inside full; clean E/W rho={e['persistence']['bc']['EW']['rho']:.4f}.",'No proof of enduring label bias; descriptive known-target ranks.'],
          ['2026-10-29 / Tier 1 / MDF-power','Two versus sixteen transpositions visibly changes flatness.','200 packing per dose;32 independent plants per pilot arm.',f"NOTHING / no implementation discrepancy; pilot PASS p={pilot['MW_p']:.3g};64roundtrips/0doubles.",'No key recovery or owner-gate credit.'],
          ['2026-10-29 / Tier 1 / MDF-sweep','Intermediate action strength reaches Eye flatness and preserves isomorph features.','Seven fixed grid values,128balanced plants each; frozen detector/native length8.',f"UNCLEAR: medians {medians};m*={star};full fingerprint survival unestablished.",'Missing old pair-count scalar and censored native totals; no joint lookup.'],
          ['2026-10-29 / Tier 1 / MDF-confirm','Fresh400/cell permits corrected flatness testing.','m*,two neighbours,independent full;Bonferroni4;128 per sensitivity dose.','UNCLEAR / STOP_SOURCE:364/1600;0/4complete cells;all p-values and sensitivities unavailable;planned floor8/401=.0199501.','Zero optional-copy boundary in inherited source;no replacement/retry;no verdict.']]
    # Straightforward field rendering avoids formatting hidden implementation details in ledger prose.
    if c['status']=='COMPLETE':rows[-1][3]='UNCLEAR: corrected p='+', '.join(f"{r['corrected_p']:.6f}" for r in c['rows'])+'; floor 8/401=.0199501.'
    intro=[
        'On October 29, 2026, we tested how increasingly strong letter-specific card shuffles change artificial English and Finnish messages.',
        'Removing openings left a small excess in the Eye symbol counts, while removing both openings and repeated regions removed the clear label-persistence effect.',
        f"The middle of the fixed shuffle grid best matched the overall count pattern at {star} random swaps per letter.",
        'The larger confirmation stopped when the inherited artificial-text sampler produced an unpackable case, so its four corrected comparisons remain unavailable.',
        'No readable Eye text appeared, and the next task is to define the sampler at that boundary before a fresh confirmation.']
    section=['## Mixing dial and flatness — October 29, 2026','', 'Owner/orchestrator Tier 1; no fitted Eye keys/text, readable Eye output, owner-gate credit or Tier 2. [Report](MIXING_DIAL_FLATNESS_20261029.md).','']+table(['Date / tier / ID','Hypothesis and expected observation','Test','Result and numerical receipt','Limits'],rows)+['',f'NEXT: {NEXT}','','## Previous daily summary and ledger','']
    ledger.write_text('\n'.join(intro+['']+section)+old)
    data=ROOT/'data/research-map.json';mp=json.loads(data.read_text());node=next(n for n in mp['nodes'] if n['id']=='fingerprint-catalogue')
    node['title']='Mixing strength, source sensitivity and action-recovery bottleneck'
    node['description']+=' Mixing-dial follow-up separates opening/repeat effects and tests seven fixed transposition strengths before a source-stopped four-cell confirmation.'
    node['entryCondition']+=' Owner step75 authorizes deterministic Eye decomposition and published-scalar comparisons only; all cipher generation and validation synthetic.'
    node['rule']+=' Mixing dial: freeze source/grid/masks/ranks;32-per-arm MW p<.01 before128pergrid; m*closestmedian;400fresh/cell Bonferroni4 with floor8/401;copy-driven bANDc stop;no recovery credit.'
    node['observed']+=f" Mixing dial:64cycle3+64full decomposition;openingremovedEye{e['b']:.3f},repeatremoved{e['c']:.3f},union{e['bc']:.3f};frozenpersistent,cleancorrelation{e['persistence']['bc']['EW']['rho']:.4f}. Pilotp{pilot['MW_p']:.3g};896sweepplants;medians{medians};m*{star}. Confirmation stops364/1600 at zero-copy source boundary;0/4complete,allp/sensitivitiesunavailable;plannedfloor8/401. No readable Eye text."
    node['limits']+=' Dial uses conditional cycle-base prior; full is separate historical prior, not proven limiting prior. Combined mask removes apparent label persistence. Native totals censored and old>=4-offset-pair scalar unavailable, so full fingerprint survival unestablished. Selected scalar compatibility does not identify a mechanism. Retired joint lookup/stability not rerun.'
    node['next']=NEXT
    node['evidence'] += [dict(path='notes/MIXING_DIAL_FLATNESS_20261029.md',label='Frozen mixing dial, decomposition and source-stopped confirmation'),dict(path='results/mixing_dial_flatness_20261029/PROTOCOL.json',label='Pre-plant grid, masks, seeds, selection and stop rules'),dict(path='results/mixing_dial_flatness_20261029/CONFIRM.json',label='364-plant partial confirmation, zero-copy source failure and unavailable ranks')]
    data.write_text(json.dumps(mp,indent=2,ensure_ascii=True)+'\n')
    put('HOUSEKEEPING.json',dict(pending_folded=folded,pending_directory_existed=pending.exists(),AGENTS_unchanged=True,map_node_updated=node['id']))
    clock('report ledger checkpoint')
def manifests():
    put('GENERATED_MANIFEST.json',dict(files=[pin(p) for p in sorted(GEN.rglob('*')) if p.is_file()],rule='All bulk artifacts ignored; filenames enumerated only under this task-owned generated directory.'))
    put('CODE_MANIFEST.json',dict(files=[pin('scripts/'+n) for n in ['mixing_dial_flatness_20261029.py','mixing_dial_flatness_20261029.cjs','mixing_dial_closeout_20261029.py']]))
    text='''# Reproduce the frozen mixing dial

Run from the repository on Python 3.12 with numpy/scipy, Node and clang++.
All BLAS/Node/native computation is single-worker. The source audit lists the nine
public pinned files. No network or private/game data is needed.

The committed protocol is immutable. For a fresh destination, preserve the same
protocol and seeds; the original UTC anchors must be replaced explicitly for a new
timed reproduction, and that change must be recorded. The original commands were:

```
export PATH="$HOME/eyeloop/venv/bin:$PATH"
python scripts/mixing_dial_flatness_20261029.py freeze
python scripts/mixing_dial_flatness_20261029.py stage1
python scripts/mixing_dial_flatness_20261029.py stage2
python scripts/mixing_dial_flatness_20261029.py stage3
python scripts/mixing_dial_flatness_20261029.py stage4
python scripts/mixing_dial_closeout_20261029.py audit
python scripts/mixing_dial_closeout_20261029.py report
python scripts/mixing_dial_closeout_20261029.py manifests
python scripts/build_research_map.py
node tests/test_research_map.cjs
python scripts/check_artifact_budget.py
```

The report command prepends the ledger exactly once. Do not rerun it on the same
checkout without restoring only its own generated documentation edits first.
Saved generated packets permit audit without reopening original Eye files.
Stage4 intentionally exits nonzero at the frozen source failure; preserve that
failure and continue only the audit/report/housekeeping commands. Do not rerun it.
The exact step74 reference scalar rows are optional: if missing, the sweep marks
reference comparison unavailable rather than regenerating the retired analysis.
Clock files use max(UTC, monotonic+initial charge), on the owner-declared never-sleep
Mac. Generated logs, packet/count rows, native binary, I/O receipts and jobs are
covered by GENERATED_MANIFEST.json; historical pins are verified at every stage.
'''
    (OUT/'REPRODUCE.md').write_text(text)
if __name__=='__main__':
    if sys.argv[1]=='audit':stopped_receipt();audit();profile()
    elif sys.argv[1]=='report':report()
    elif sys.argv[1]=='manifests':manifests()
    else:raise ValueError(sys.argv[1])
