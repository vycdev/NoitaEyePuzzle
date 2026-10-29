"""Verification, compact reporting and preservation for step77. No original Eye reads."""
import os
os.environ['OMP_NUM_THREADS']=os.environ['OPENBLAS_NUM_THREADS']=os.environ['VECLIB_MAXIMUM_THREADS']='1'
import sys
sys.dont_write_bytecode=True
import hashlib,json,math,pathlib
from collections import Counter
import transition_flatness_eye_rank_20261029 as T
ROOT,DATA,OUT,GEN=T.ROOT,T.DATA,T.OUT,T.GEN
NEXT='Test transition collision counts on untouched natural-text windows from the same nine pinned books, without the manufactured common continuation, using frozen m=8/full priors and a fresh power pilot.'

def validate():
    T.verify();deadline=T.begin('Independent validation',1200);p=T.read('PROTOCOL.json');rr=T.read('RANKS.json');eye=T.read('EYE_SCALARS.json')['values'];maxerr=0.;checks=0
    stored=T.packets(DATA/p['stored_packets']['confirm']);stats=json.loads((GEN/'stored_statistics.json').read_text());bytrial={r['trial']:r for r in stats}
    for q in stored:
        assert abs(T.transition_only(q)-bytrial[q['trial']]['T_b'])<=1e-9
        # Independent direct-count, tied-rank and scalar mask checks across every stored plant.
        a=bytrial[q['trial']];b=T.independent(q)
        for k in ['T_b','T_bc','EW_b','flatness','b','bc']:
            e=abs(a[k]-b[k]);maxerr=max(maxerr,e);assert e<=1e-9,(q['trial'],k,e);checks+=1
    for r in rr['rows']:
        a=[z[r['feature']] for z in stats if z['m']==r['m']];le=sum(v<=eye[r['feature']] for v in a);ge=sum(v>=eye[r['feature']] for v in a);raw=min(1,2*(min(le,ge)+1)/401)
        assert r['le']==le and r['ge']==ge and r['raw_p']==raw and r['corrected_p']==min(1,4*raw)
    fresh=[];summary=T.read('SOURCE_ARMS.json')
    for arm in summary['arms']:
        name=arm['arm'];pilot=T.packets(GEN/(name+'_pilot_packets.jsonl'));full=T.packets(GEN/(name+'_full_packets.jsonl'));rows=pilot+full;fresh+=rows
        assert len(pilot)==64 and len(full)==400
        if name=='no_copies':assert all(x['copies']==0 for x in rows)
        else:assert all(x['copies']>=4 for x in rows)
        if name=='second_half':assert all(x['half_offset']>0 and x['book']['absolute_start']>=x['half_offset'] for x in rows)
        else:assert all(x['half_offset']==0 for x in rows)
        for m in [8,'full']:
            group=[x for x in full if x['m']==m];assert len(group)==200
            lang=Counter(x['book']['language'] for x in group)
            assert dict(lang)==({'en':200} if name=='en_only' else {'fi':200} if name=='fi_only' else {'en':100,'fi':100})
            assert len({x['book']['id'] for x in group})==(3 if name=='en_only' else 6 if name=='fi_only' else 9)
            r=next(x for x in arm['rows'] if x['m']==m);a=[T.transition_only(x) for x in group];z=T.old.rank(a,eye['T_b'])
            assert all(r[k]==z[k] for k in ['le','ge','raw_p','median','central90'])
            assert r['rejected_at_0125']==(z['raw_p']<.0125)
        # Independent original frozen path vs scalar counter on every fresh packet.
        for q in rows:
            a=T.feature(q)['T_b'];b=T.transition_only(q);e=abs(a-b);maxerr=max(maxerr,e);checks+=1;assert e<=1e-9
    assert len(fresh)==1856 and len({x['trial'] for x in fresh})==1856 and len({x['key_hash'] for x in fresh})==1856
    oldtrial={x['trial'] for x in stored+T.packets(DATA/p['stored_packets']['pilot'])}
    assert not oldtrial.intersection(x['trial'] for x in fresh) and min(x['trial'] for x in fresh)>29000000
    assert all(all(a!=b for a,b in zip(s,s[1:])) for x in fresh for s in x['S'])
    assert all(list(map(len,x['S']))==[98,102,117,101,136,123,118,119,113] for x in fresh)
    # Normalize a generic rank-helper's raw-.05 fields to prevent confusing them
    # with the frozen source-arm .0125 reading. Preserve the original verbatim.
    raw=OUT/'SOURCE_ARMS.json';(GEN/'SOURCE_ARMS_RAW.json').write_bytes(raw.read_bytes())
    for arm in summary['arms']:
        for r in arm.get('rows',[]):
            r['generic_raw_05_compatible']=r.pop('compatible')
            r['compatible_at_0125']=not r['rejected_at_0125']
            r['bonferroni4_p']=min(1.,4*r.pop('corrected_p'))
    summary['schema_note']='Stage2 decision fields:rejected_at_0125,compatible_at_0125,same_verdict,status. Generic raw-.05 helper flag retained only as generic_raw_05_compatible;bonferroni4_p is4*raw capped1. Raw values/counts/decisions unchanged;original receipt in generated/SOURCE_ARMS_RAW.json.'
    T.put('SOURCE_ARMS.json',summary)
    T.verify();T.put('VALIDATION.json',dict(status='PASS',independent_statistic_checks=checks,maximum_error=maxerr,stored_plants=1600,fresh_plants=1856,fresh_unique_keys=1856,fresh_roundtrip_and_physical_replay_characters=1856*1027,source_adapter_equivalence_checks=256,source_adapter_distinct_trials=32,trial_sets_disjoint=True,all_lengths_languages_books_masks_and_ranks_pass=True,fresh_adjacent_doubles=0,historical_and_protocol_pins_unchanged=True,Eye_original_reads='Stage1 only;independent feature check9.1e-13max;no original Eye read in closeout',workers='one single-thread child plus controller;all compute children exited'))
    T.check(deadline);T.clock('Independent validation checkpoint PASS')

def report():
    T.verify();T.clock('Report before');r=T.read('RANKS.json');e=T.read('EYE_SCALARS.json');s=T.read('SOURCE_ARMS.json');v=T.read('VALIDATION.json');h=(OUT/'PROTOCOL.sha256').read_text().strip()
    def fmt(x):return f'{x:.9f}'
    def table(rows):
        return '\n'.join('| '+ ' | '.join(map(str,row))+' |' for row in rows)+'\n'
    lines=['# Transition flatness Eye ranks — October 29, 2026','', '**No readable Eye text appeared. No primary cell is rejected; the source checks preserve that verdict.**','',f'Owner/orchestrator Tier 1. Start **{T.START.isoformat()}**; hard cap 10,800 measured awake seconds including setup and closeout. All stage boundaries are in [CLOCK.jsonl](../results/transition_flatness_eye_rank_20261029/CLOCK.jsonl). No unknown-key method, Eye key fit, decryption attempt, recovery-gate credit, cipher SIGNAL or Tier2 promotion. AGENTS.md remains unchanged.','', '## Freeze and stored-cohort verification','',f'[PROTOCOL.json](../results/transition_flatness_eye_rank_20261029/PROTOCOL.json) was written before original Eye data access; SHA256 `{h}`. The exact step76 total eyeVariant sampler and finite-m/full key priors are reused. All 1,600 stored confirmation plants and 128 pilot plants were available. Twelve transition/EW median-and-bound checks reproduce the published Stage3 summaries to zero error. T_bc was not previously stored and was regenerated from each saved plant’s own repeat mask. No packets were replaced or selected.','', 'Setup first encountered absent ignored corpora in the isolated checkout; an explicit read-only main-checkout data root fixed this before freeze. A local shell lacked the short `python` alias; all production commands use the venv interpreter. Pre-freeze setup failure receipts are preserved. No scientific-statistic mismatch occurred.','', 'The existing 155.447 overall Eye flatness and all-nine structural observations were already exposed. This authorization lifts the earlier scalar-only input restriction for exactly T_b,T_bc,EW_b and the three control scalars. There is no new held-out message.','', '## Fixed definitions and independent controls','', 'All values use the nine c1 bodies, excluding c0. T_b counts ordered adjacent label pairs in 83×82 off-diagonal bins after removing OPEN=[24,24,24,5,9,5,20,20,20] positions. Both endpoints must remain; pairs never bridge a removed position or body boundary. T_bc also excludes the frozen passage-detector repeat endpoints, using the same endpoint convention as step76. EW_b is tied-midrank Spearman across 83 pooled east/west label counts with openings removed.','', 'The Eye retains 876 opening-trimmed positions and 867 adjacent pairs. Removing the union mask leaves 513 positions and 494 adjacent pairs; the repeat mask marks 363 positions. The independent scalar-counter/direct-expectation implementation and scipy Spearman agree to 9.10e-13. Controls exactly reproduce 155.4469328140214,b=110.9041095890411,bc=92.26900584795321, which round to155.447/110.904/92.269. Any mismatch over 1e-9 would have stopped the task.','',table([['Feature','Eye'],['---','---']]+[[k,fmt(e['values'][k])] for k in ['T_b','T_bc','EW_b']]), '## Stage1: all stored-cell ranks','', 'Inclusive add-one raw p=min(1,2(1+min(number≤Eye,number≥Eye))/(n+1)); corrected p=min(1,4raw). Each feature has its own four-cell correction; comparisons across the three features remain descriptive. REJECTED means corrected p<.05. The attainable corrected floor is8/401=.019950125. Counts can sum above400 because ties enter both tails.','',table([['Feature','m','≤ / ≥','Raw p','Corrected p','Reading'],['---','---','---','---','---','---']]+[[x['feature'],x['m'],f"{x['le']} / {x['ge']}",fmt(x['raw_p']),fmt(x['corrected_p']),'compatible' if x['compatible'] else 'REJECTED'] for x in r['rows']]),f"Corrected-p compatible sets: T_b={r['compatible']['T_b']}; T_bc={r['compatible']['T_bc']}; EW_b={r['compatible']['EW_b']}. Their intersection is **{r['intersection']}**. The secondary T_bc rejection of m4 is descriptive across features and supplies no independent cipher SIGNAL.",'',f"For comparison only, central90 containing sets are T_b={r['central90_compatible']['T_b']}, T_bc={r['central90_compatible']['T_bc']}, EW_b={r['central90_compatible']['EW_b']}; intersection {r['central90_intersection']}. Central90 containment is a different descriptive rule from the primary corrected test. In particular, full mixing remains compatible by the frozen primary rule despite lying below Eye T_b at its 95th percentile.",'',table([['Pilot feature','m','≤ / ≥ of64','Median [central90]','Raw rank p'],['---','---','---','---','---']]+[[x['feature'],x['m'],f"{x['le']} / {x['ge']}",f"{x['median']:.6f} [{x['central90'][0]:.6f}, {x['central90'][1]:.6f}]",fmt(x['raw_p'])] for x in r['pilot_descriptive']]),'## Stage2: source sensitivity','', 'Every arm first passed an independent 32-plant-per-cell m8/full MW pilot at p<.01, then completed 200 fresh plants per cell. No-copy and second-half cohorts are 100 EN/100 FI per cell across all nine books; EN-only uses the three pinned English books and FI-only the six Finnish books. No-copy removes all inserted motifs while keeping the common opening tree and 12% substitution source; T_b still removes openings. The second-half arm samples background and motif windows entirely within the second half of each normalized pinned book. It does not introduce unseen books or remove the common manufactured continuation.','',table([['Arm','Pilot MW p','m8 ≤/≥; raw p','full ≤/≥; raw p','Verdict'],['---','---','---','---','---']]+[[a['arm'],f"{a['pilot_p']:.6g}",* [f"{x['le']}/{x['ge']}; {x['raw_p']:.9f}" for x in a['rows']],a['status']] for a in s['arms']]),'**SOURCE-ROBUST in all four completed arms under the frozen decision rule.** Both m8 and full remain compatible in every arm at raw two-sided cutoff .0125. Full has raw p=.019900498 in every arm; each has one inclusive upper-tail observation. At n=200, zero observations in a tail are required to attain p<.0125; this coarseness limits sensitivity. These checks show no source-arm flip on this finite menu, not a universal cipher property or proof that the source is irrelevant.','', 'The generic rank helper also reports a raw-.05 flag; that flag is not the Stage2 decision. The final source receipt labels it explicitly and exposes the correct.0125 decision and Bonferroni-four p separately. Exact raw counts,p-values and verdicts are unchanged; its original output is retained in ignored generated storage.','', '## Stage3 and interpretation','', '**NOT RUN: no primary cell was rejected.** The predeclared condition for m2/6/12/24 narrowing is false. No narrowed interval or deduced bits-per-letter range is justified, and the conditional anomaly check was not triggered. The descriptive central90 singleton8 above is not a recovered mixing parameter. Full XGAK is a separate historical prior, not a proved infinite-m limit of the finite dial.','', '## Validation, preservation and delivery','',f"[VALIDATION.json](../results/transition_flatness_eye_rank_20261029/VALIDATION.json): {v['independent_statistic_checks']:,} independent synthetic-statistic comparisons; maximum error{v['maximum_error']:.3g}. All 1,856 fresh synthetic packets have distinct keys, disjoint trial IDs above 29 million, correct book/language/length allocation, zero adjacent doubles and independent physical replay plus roundtrip over{v['fresh_roundtrip_and_physical_replay_characters']:,} characters. The half-source adapter passes 256 comparisons across 32 distinct source trials before truncation. All frozen historical/source/protocol/code pins remain unchanged.",'', 'Only Stage1 reads the two exact original Eye input paths. No plaintext letters were inferred or output. No private fixture, historical answer, broad scratch/results search, game/save data, login, download, installation, contact, external research post, unrelated process, system/power setting or event log was accessed. All writes,temporary files,caches and bulk artifacts remain in this repository; one single-thread child at a time plus its controller stayed below six workers and all children exited.','', 'Work used the isolated `codex/transition-flatness-eye-rank-20261029` checkout. Compact receipts and scripts are tracked; [GENERATED_MANIFEST.json](../results/transition_flatness_eye_rank_20261029/GENERATED_MANIFEST.json) hashes task-owned bulk files. Exact reproduction commands are in [REPRODUCE.md](../results/transition_flatness_eye_rank_20261029/REPRODUCE.md). Pending idea rows are folded and deleted if present; the daily summary has five full sentences. The existing research-map node is updated, with map tests and staged artifact-budget checks required before delivery.','', 'NEXT: '+NEXT,'']
    (ROOT/'notes/TRANSITION_FLATNESS_EYE_RANK_20261029.md').write_text('\n'.join(lines))
    pending=list((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'));ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text();fold=[]
    for path in pending:fold.append('\n## Folded pending rows: '+path.name+'\n\n'+path.read_text());path.unlink()
    daily='\n'.join(['On October 29, 2026, we measured three fixed Eye symbol-pattern statistics after freezing the rules and reproducing the earlier artificial-message results.','The main adjacent-pair statistic was 7116.508651, and none of the four tested shuffle settings was rejected after correction.','Removing repeated regions as well gave 6863.093117 and rejected only the four-swap setting in a secondary comparison.','All four source checks preserved the main verdict after 1,856 fresh artificial messages, including English-only, Finnish-only and later-book windows.','No readable Eye text appeared, and the next task is to test ordinary book passages without the manufactured common continuation.'])
    entries=[['2026-10-29 / Tier1 / TFE-freeze','Stored second-order results reproduce before authorized new Eye scalars.','Frozen protocol;1600confirmation+128pilot packets;12published summaries.','NOTHING / PASS:all12exact;no packet replacement.','No new heldoutmessage;no fit.'],['2026-10-29 / Tier1 / TFE-primary','Transition flatness rejects weak/strong dial cells.','T_b;400percell;inclusiveaddoneBonferroni4.','UNCLEAR:Eye7116.508650519;p4=.658354115,p8=1,p16=.239401496,pfull=.059850374;allcompatible.','Conditional nine-book/source/key priors.'],['2026-10-29 / Tier1 / TFE-secondary','Repeat removal or E/W correlation narrows the grid.','T_bc/EW_b;samewithinfeatureBonferroni4;acrossfeaturesdescriptive.','UNCLEAR:T_bc6863.093117409;reject4p=.039900249;EW_b.087825570;allcompatible;intersection8/16/full.','Central90intersection8 is descriptive,not recovery.'],['2026-10-29 / Tier1 / TFE-source','Primary verdict changes with source structure.','4arms;32pilot+200mainpercellat8/full;MWp<.01;rawrankcut.0125.','NOTHING / SOURCE-ROBUST:4/4pilots+arms;1856plants;fullrawp=.019900498everyarm.','Same9books/manufacturedcontinuation;oneuppertailhitperfullcell.'],['2026-10-29 / Tier1 / TFE-narrow','Rejected primary cells justify extra strengths and bit range.','Predeclaredcondition:anyprimaryrejection.','UNCLEAR / NOT_RUN:no primaryrejection;nointerval/bits/anomalycheck.','No untriggeredfollowup.']]
    block='## Transition flatness Eye ranks — October29,2026\n\nOwner/orchestrator Tier1. [Report](TRANSITION_FLATNESS_EYE_RANK_20261029.md). No readable Eye text,fit,SIGNAL or recovery-gate credit.\n\n'+table([['Date / tier / ID','Hypothesis and expected observation','Test','Result and numerical receipt','Limits'],['---','---','---','---','---']]+entries)+'\nNEXT: '+NEXT+'\n\n'
    ledger.write_text(daily+'\n\n'+block+'## Previous daily summary and ledger\n\n'+text+''.join(fold))
    T.put('HOUSEKEEPING.json',dict(pending_files_folded=[p.name for p in pending],pending_files_deleted=len(pending),daily_summary_sentences=5))
    mp=ROOT/'data/research-map.json';data=json.loads(mp.read_text());node=next(n for n in data['nodes'] if n['id']=='fingerprint-catalogue')
    node['description']+=' Step77 computes authorized fixed Eye transition/EW statistics with frozen masks after reproducing all stored summaries, then checks four source arms.'
    node['observed']+=' Step77:T_b7116.508651,T_bc6863.093117,EW_b.087826;primary correctedp4=.658354,8=1,16=.239401,full=.059850;allprimarycompatible. SecondaryT_bc rejects4p=.039900;correctedintersection8/16/full. Four source arms pass pilot+200/cellmain:allSOURCE-ROBUST,1856freshplants. No conditionalnarrowing.'
    node['limits']+=' Step77:fixedstatistics,nokeyfit;across-featuredescriptive;sourcechecksretainmanufacturedcontinuationandsame9books;fullhasoneinclusiveupperhitper200inallarms;noinferredbits. Prior step76Eye-scalar restriction is lifted only for three named statistics in step77.'
    node['next']=NEXT
    node['evidence'] += [dict(path='notes/TRANSITION_FLATNESS_EYE_RANK_20261029.md',label='Authorized fixed transition/EW ranks and four source-arm checks'),dict(path='results/transition_flatness_eye_rank_20261029/PROTOCOL.json',label='Pre-Eye masks,rank rules,source arms and conditional narrowing'),dict(path='results/transition_flatness_eye_rank_20261029/RANKS.json',label='All12corrected ranks and feature compatibility sets'),dict(path='results/transition_flatness_eye_rank_20261029/SOURCE_ARMS.json',label='Fresh power pilots and source robustness per arm')]
    mp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n');T.clock('Report and ledger checkpoint')

def manifests():
    T.verify();files=[p for p in GEN.iterdir() if p.is_file()];T.put('GENERATED_MANIFEST.json',dict(files=[T.pin(p) for p in sorted(files)],scope='Task-owned generated files only;originalEye packet excluded from reproduction commands but preserved locally,not plaintext. No external or historical artifact moved.'))
    T.put('CODE_MANIFEST.json',dict(files=[T.pin(ROOT/p) for p in ['scripts/transition_flatness_eye_rank_20261029.py','scripts/transition_flatness_eye_rank_20261029.cjs','scripts/transition_flatness_eye_rank_closeout_20261029.py']]))
    T.clock('Manifest checkpoint')

def replay():
    # A fresh bounded synthetic replay never opens original or cached Eye arrays.
    import time
    T.verify();canonical=GEN;target=canonical/('replay_'+T.now().strftime('%Y%m%dT%H%M%S%fZ'));target.mkdir();(target/'tmp').mkdir();(target/'cache').mkdir();T.GEN=target
    deadline=time.monotonic()+1800;p=T.read('PROTOCOL.json');prev=json.loads((T.PREV/'PROTOCOL.json').read_text());eye=T.read('EYE_SCALARS.json')['values'];comparisons=[]
    groups={}
    for name,arms in [('confirm',[dict(cell=i,m=m,trials=t) for i,(m,t) in enumerate(zip(prev['cells'],prev['confirm_trials']))]),('pilot',prev['pilot_trials'])]:
        groups[name]=T.generate(name,T.old.interleave(arms),deadline,True)
    for m in T.CELLS:
        z=[T.feature(x) for x in groups['confirm'] if x['m']==m]
        for feature in ['T_b','T_bc','EW_b']:
            r=T.rank([x[feature] for x in z],eye[feature]);old=next(x for x in T.read('RANKS.json')['rows'] if x['m']==m and x['feature']==feature)
            assert all(r[k]==old[k] for k in ['le','ge','raw_p','corrected_p','median','central90']);comparisons.append(dict(m=m,feature=feature,exact=True))
    source=[]
    for arm in p['source_arms']:
        for label in ['pilot','full']:
            q=T.generate(arm['arm']+'_'+label,T.old.interleave([dict(arm=arm['arm'],**a) for a in arm[label]]),deadline)
            if label=='full':
                canonical_arm=next(x for x in T.read('SOURCE_ARMS.json')['arms'] if x['arm']==arm['arm'])
                for m in [8,'full']:
                    r=T.old.rank([T.transition_only(x) for x in q if x['m']==m],eye['T_b']);old=next(x for x in canonical_arm['rows'] if x['m']==m)
                    assert all(r[k]==old[k] for k in ['le','ge','raw_p','median','central90']);source.append(dict(arm=arm['arm'],m=m,exact=True))
    result=dict(status='PASS',new_deadline_seconds=1800,seconds=1800-(deadline-time.monotonic()),original_or_cached_Eye_arrays_opened=False,stored_rank_comparisons=comparisons,source_rank_comparisons=source)
    (target/'REPLAY.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(status='PASS',output=str(target),seconds=result['seconds'])))

if __name__=='__main__':globals()[sys.argv[1]]()
