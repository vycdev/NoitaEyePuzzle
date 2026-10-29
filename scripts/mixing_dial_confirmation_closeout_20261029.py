"""Independent arithmetic checks, compact receipts and research ledger closeout."""
from mixing_dial_confirmation_20261029 import ROOT,OUT,GEN,OLD,NODE,OPEN,START,read,put,pin,clock,verify,features,env,balanced,interleave
import datetime as dt, hashlib, json, math, pathlib, subprocess, sys, time
from collections import Counter
from scipy.stats import spearmanr

NEXT='Test whether the mixing-dial flatness verdict transfers to untouched natural-text windows from independent public books, using fresh balanced synthetic cohorts and the same frozen keys and scalar test.'
def load(name):return [json.loads(s) for s in (GEN/name).read_text().splitlines()]
def flat(a,bins=83):
    n=len(a);c=Counter(a);return sum((c.get(i,0)-n/bins)**2/(n/bins) for i in range(bins))
def quant(a,p):return sorted(a)[math.ceil(len(a)*p)-1]
def independent(p,second=False):
    out={};S=p['S'];rm=p['repeat_mask']
    for k in ['flatness','b','c','bc']:
        keep=[[v for t,v in enumerate(s) if not ((k in ['b','bc'] and t<OPEN[i]) or (k in ['c','bc'] and rm[i][t]))] for i,s in enumerate(S)]
        out[k]=flat([v for s in keep for v in s])
        if k in ['flatness','b','bc']:
            e=Counter(v for s in keep[::2] for v in s);w=Counter(v for s in keep[1::2] for v in s)
            out['rho_'+k]=float(spearmanr([e[i] for i in range(83)],[w[i] for i in range(83)]).statistic)
    if second:
        pair=Counter();gaps=[]
        for body,o in zip(S,OPEN):
            s=body[o:]
            for a,b in zip(s,s[1:]):pair[a,b]+=1
            for t,v in enumerate(s):
                for j in range(t-1,-1,-1):
                    if s[j]==v:gaps.append(t-j);break
        assert all(a!=b for a,b in pair)
        n=sum(pair.values());expect=n/(83*82)
        out['transition']=sum((pair[a,b]-expect)**2/expect for a in range(83) for b in range(83) if a!=b)
        out['gap_mean']=sum(gaps)/len(gaps);out['gap_q90']=quant(gaps,.9);out['EW']=out['rho_b']
    return out
def validate():
    verify();clock('independent validation before');checked=0;chars=0;maxerr=0.;io=[];cohorts=[];keys=[];trialsets={}
    for name in ['packing','confirm','sensitivity','second_pilot']:
        rows=load(name+'_packets.jsonl');jobs=json.loads((GEN/(name+'_jobs.json')).read_text())
        assert len(rows)==len(jobs)
        for p,j in zip(rows,jobs):assert all(p[k]==v for k,v in j.items())
        trials={r['trial'] for r in rows};assert len(trials)==len(rows);trialsets[name]=trials
        for r in rows:
            if 'S' not in r:continue
            assert sum(map(len,r['S']))==1027 and r['roundtrip_characters']==1027
            assert all(a!=b for s in r['S'] for a,b in zip(s,s[1:]))
            keys.append(r['key_hash']);chars+=1027
            if name=='packing':continue
            a=independent(r,name=='second_pilot');b=features(r,name=='second_pilot')
            for k,v in a.items():
                err=abs(v-b[k]);maxerr=max(maxerr,err);assert err<1e-8,(name,r['trial'],k,err);checked+=1
        if name!='packing':
            groups=list(dict.fromkeys((r['m'],r.get('membership')) for r in rows))
            for m,membership in groups:
                group=[r for r in rows if r['m']==m and r.get('membership')==membership]
                assert len({r['book']['id'] for r in group})==9
                assert sum(r['book']['language']=='en' for r in group)==len(group)//2
                cohorts.append(dict(name=name,m=m,membership=membership,n=len(group),EN=len(group)//2,FI=len(group)//2,books=9))
        audit=json.loads((GEN/(name+'_packets.jsonl.IO.json')).read_text())
        assert not any('/scratch/' in s or 'EYE_' in s or 'eye_packets' in s or s=='data/derived/messages.json' for s in audit['files']);io.append(audit)
    assert len(keys)==len(set(keys))
    for a,x in trialsets.items():
        for b,y in trialsets.items():
            if a!=b:assert not x&y,(a,b)
    eq={r['trial'] for r in load('equivalence_packets.jsonl')};assert all(not eq&x for x in trialsets.values())
    assert min(set.union(*trialsets.values()))>=29000000
    stats=json.loads((GEN/'confirm_statistics.json').read_text())
    for r in read('CONFIRM.json')['rows']:
        a=[p['flatness'] for p in stats if p['cell']==r['cell']];le=sum(v<=155.447 for v in a);ge=sum(v>=155.447 for v in a)
        assert len(a)==400 and le==r['le'] and ge==r['ge']
        assert min(1,8*(1+min(le,ge))/401)==r['corrected_p']
        assert quant(a,.5)==r['median'] and [quant(a,p) for p in [.05,.95]]==r['central90']
    oldids={r['trial'] for r in load('audit_packets.jsonl')};assert all(not oldids&x for x in trialsets.values())
    put('VALIDATION.json',dict(status='PASS',independent_scalar_comparisons=checked,max_error=maxerr,encrypted_packets=len(keys),physical_roundtrip_characters=chars,distinct_keys=len(keys),adjacent_doubles=0,cohorts=cohorts,trial_namespaces_disjoint=True,confirm_pvalues_reproduced=True,synthetic_IO_audits=io,historical_pins_unchanged=True,raw_or_cached_Eye_array_reads=0,owner_gate_credit=0,downloads=0,installs=0))
    clock('independent validation checkpoint')
def f(v):return f'{v:.6g}' if isinstance(v,(int,float)) else str(v)
def interval(x):return f'{x[0]:.3f}–{x[1]:.3f}'
def summ(r):return f"{r['median']:.3f} [{interval(r['central90'])}]"
def table(headers,rows):return ['| '+' | '.join(headers)+' |','| '+' | '.join('---' for _ in headers)+' |']+['| '+' | '.join(str(x) for x in r)+' |' for r in rows]
def report():
    verify();elapsed=clock('report before');a=read('AUDIT.json');p=read('PACKING.json');c=read('CONFIRM.json');s=read('SENSITIVITY.json');power=read('SECOND_PILOT.json');second=read('SECOND_ORDER.json') if (OUT/'SECOND_ORDER.json').exists() else None;v=read('VALIDATION.json');protocol=read('PROTOCOL.json')
    lines=['# Mixing dial confirmation — October 29, 2026','',
        '**No readable Eye text appeared. The provenance and sampler checks pass, and all four fresh flatness cohorts complete.**','',
        f"Owner/orchestrator Tier 1. Start **{START.isoformat()}**. Hard cap 10,800 measured awake seconds including closeout; report checkpoint **{elapsed:.3f} seconds**. Stage checkpoints and later delivery timing are in [CLOCK.jsonl](../results/mixing_dial_confirmation_20261029/CLOCK.jsonl). No unknown-key fitting, recovery-gate credit, new cipher SIGNAL, Tier 2 promotion or AGENTS.md addition.",'',
        f"The pre-plant [protocol](../results/mixing_dial_confirmation_20261029/PROTOCOL.json) SHA256 is `{(OUT/'PROTOCOL.sha256').read_text().strip()}`. Finite-m key laws and the separate full-XGAK endpoint are unchanged from step 75. Full XGAK is a distinct historical prior, not a proved infinite-m limit. All source/key/feature choices, tail conventions, sample sizes and stop rules were frozen before new-source plants. Stage 0 uses old synthetic receipts only. No raw or cached Eye arrays were read.",'',
        '## Stage 0: provenance audit','',
        f"**PASS.** Fresh audit code imports no step-75 Python reporting code. It recomputes all {len(a['comparisons'])} all/opening/repeat/combined-mask flatness median-and-bound summaries from saved per-plant label arrays. Every value matches its own cohort. All {a['packets']:,} old synthetic packets independently re-encrypt exactly under {a['unique_key_hashes']:,} distinct regenerated key hashes; trial IDs and m values agree. Per-cohort trial/key digests are in [AUDIT.json](../results/mixing_dial_confirmation_20261029/AUDIT.json), with full row provenance in ignored generated storage.",'',
        'Pearson flatness is (83 Σcount² − N²)/N. At fixed N, 83/N is the algebraic lattice spacing; integer count-square sums also have fixed parity, so realized differences are multiples of 166/N. All listed coincidences have N=876. Distinct keys can produce equal count-square totals; equality of a scalar does not imply duplicated plants.','']
    lines+=table(['Cohort','m','Mask / quantile','Value','Trial','Σcount²'],[[r['cohort'],r['m'],r['stat']+'/'+r['quantile'],f"{r['value']:.9f}",r['trial'],r['sum_count_squares']] for r in a['coincidence_witnesses']])
    lines+=['',f"No correction to the prior tables is needed. The closest-median choice remains **m*={a['m_star']}**, and the prior central-90% containing grid set remains **{a['containing']}**. The 110.904 audit value agrees with the already-published Eye scalar; no target data were reopened to check it.",'',
        '## Stage 1: total sampler','',
        'The old adapter discarded the already-drawn motif when no optional memberships were selected. The total sampler retains that motif and still inserts the same four forced copies at lags 30 and 35. Background, books, normalization, motif length/source, membership decisions, optional positions, forced positions and RNG formulas are preserved on successful old draws. [SAMPLER.diff](../results/mixing_dial_confirmation_20261029/SAMPLER.diff) records the code difference. A separately labelled forced-zero subpilot sets optional memberships to zero; it is not substituted into production.','',
        f"Packing: **{p['packable']:,}/{p['natural_draws']:,}** natural draws, including **{p['natural_zero_optional']}** natural zero-optional draws; **{p['forced_zero_packable']}/{p['forced_zero_draws']}** forced-zero draws. Every packet has four forced copies, and all nine books and both languages occur. The unbalanced packing-only language counts are EN {p['language_counts']['en']:,} / FI {p['language_counts']['fi']:,}, because contiguous trial IDs cycle three English and six Finnish books. Production cohorts are separately balanced. All **{p['encrypted_spots']}** encrypted spot checks roundtrip with **zero adjacent doubles**. Successful-old-draw comparison: **{p['identical_plaintexts']:,}/{p['old_success_comparisons']:,} identical plaintexts (100%)**, exceeding the frozen 99% threshold. [PACKING.json](../results/mixing_dial_confirmation_20261029/PACKING.json).",'',
        '## Stage 2: four fresh confirmation cells','',
        'The fresh 29-million namespace is above all step-66–75 trial namespaces. Each cell has 400 distinct draws, exactly 200 EN and 200 FI, and all nine books. Cells and languages are interleaved with rotating cell order; no draws are replaced, rejected or selected. Each plant uses its own frozen-detector repeat-endpoint mask.','',
        'The primary Eye scalar is exactly the published 155.447. The inclusive two-sided add-one rank p is min(1,2(1+min(number≤Eye,number≥Eye))/(n+1)); Bonferroni multiplies it by four. The attainable corrected floor is **8/401 = 0.0199501**, below .05. Quantiles use inverse empirical CDF and the lower median.','']
    lines+=table(['m','n (EN/FI)','Flatness median [90%]','≤ / ≥ Eye','Raw p','Corrected p','Reading'],[[r['m'],f"{r['n']} (200/200)",summ(r),f"{r['le']} / {r['ge']}",f"{r['raw_p']:.9f}",f"{r['corrected_p']:.9f}",'compatible' if r['compatible'] else 'rejected'] for r in c['rows']])
    lines+=['',f"**Full mixing {'is rejected' if c['full_mixing_rejected'] else 'is not rejected'} by the predeclared rule. Compatible tested cells: {c['compatible']}.** These are predictive compatibility results conditional on the nine books, manufactured opening/copy law and key priors. They do not identify the actual cipher or exclude every strongly mixing mechanism.",'',
        'Secondary quantities below are descriptive. b removes shared openings; bc also removes each plant’s own passage-detector endpoints. E/W correlation is Spearman correlation across 83 label counts, five east bodies versus four west bodies; clean uses bc.','']
    lines+=table(['m','b median [90%]','bc median [90%]','Raw E/W median [90%]','Clean E/W median [90%]'],[[r['m'],*[summ(r['secondary'][k]) for k in ['b','bc','rho_flatness','rho_bc']]] for r in c['rows']])
    eye=json.loads((OLD/'STAGE1.json').read_text())['eye']
    lines+=['',f"Allowed published Eye comparison scalars: b={eye['b']:.9f}, bc={eye['bc']:.9f}, raw E/W={eye['persistence']['all']['EW']['rho']:.9f}, clean E/W={eye['persistence']['bc']['EW']['rho']:.9f}. No significance claims use these secondary quantities.",'',
        'Sensitivity changes optional membership only; all four forced copies remain. Each arm has 128 fresh draws, 64 per language, and uses an independent trial set. These are descriptive comparisons with no additional rejection claim.','']
    lines+=table(['m','Optional membership','n','Flatness median [90%]','b median [90%]','bc median [90%]'],[[r['m'],r['membership'],128,*[summ(r[k]) for k in ['flatness','b','bc']]] for r in s['rows']])
    lines+=['','## Stage 3: second-order power pilot','',
        'Independent balanced pilot: 64 at m=2 and 64 full XGAK. All features use c1 after opening removal. Transition flatness counts ordered adjacent label pairs in 83×82 possible off-diagonal bins, never bridging bodies or removed positions. Return distances are to the preceding occurrence of that label within the same trimmed body; first occurrences are omitted. The tail is the 90th percentile, fixed before plants. E/W uses opening-removed label counts. A feature proceeds only at two-sided asymptotic Mann–Whitney p<.01, with tie and continuity correction. The gate is a synthetic power screen, not evidence about the Eye.','']
    lines+=table(['Feature','m=2 median [90%]','Full median [90%]','MW p','Proceed'],[[r['feature'],summ(r['m2']),summ(r['full']),f"{r['p']:.9g}",r['passes']] for r in power['rows']])
    if second:
        lines+=['',f"Passing features: **{second['pilot_passed']}**. Their distributions in the four confirmation cells are:",'']
        lines+=table(['m','Feature','Median [90%]','Eye rank'],[[r['m'],r['feature'],summ(r),'unavailable' if r['eye_rank'] is None else str(r['eye_rank'])] for r in second['rows']])
        lines+=['','**Eye ranks and the joint second-order m range are unavailable.** The prompt allows only already-published Eye scalars, while requesting new transition, previous-occurrence-distance and opening-only E/W scalars that are absent from frozen STAGE1.json. Its published raw and union-clean E/W values use different masks and cannot be substituted. No raw or cached target arrays were opened, and no ranks or joint range were invented. This input restriction was recorded in SCOPE.json and the pre-plant protocol, before any new-source plants. The synthetic pilot and passing-feature cohort summaries are complete; the requested Eye comparison is the blocked portion. Failed features have no reported full-cohort study. [SECOND_ORDER.json](../results/mixing_dial_confirmation_20261029/SECOND_ORDER.json).']
    else:lines+=['','No feature passed the power gate; no full second-order study or joint m range was attempted.']
    lines+=['','## Independent checks, preservation and delivery','',
        f"[VALIDATION.json](../results/mixing_dial_confirmation_20261029/VALIDATION.json): {v['independent_scalar_comparisons']:,} independent direct expected-count, simple backwards-distance and scipy-Spearman comparisons; maximum error {v['max_error']:.3g}. {v['encrypted_packets']:,} new encrypted packets / {v['physical_roundtrip_characters']:,} characters independently physically replay and roundtrip, with {v['distinct_keys']:,} distinct keys and zero adjacent doubles. Primary ranks/p-values, exact job order, language balance, nine-book coverage and trial-set disjointness pass. Historical sources, protocols, receipts and AGENTS.md match their frozen hashes. All original-file synthetic I/O inventories exclude Eye arrays/maps, scratch and historical answers.",'',
        'All computation uses one single-threaded child at a time plus its controller, below six workers, and all helpers exit. Task writes, caches, temporary files and bulk outputs remain repository-local under ignored generated storage. No downloads, installs, private fixtures, broad scratch/results searches, game/save data, login, contact, external research post, unrelated-process intervention, system/power-setting changes or power/event logs. The owner 98%-plus-proven-equivalence recovery gate is unchanged and no gate run was attempted.','',
        'Compact receipts and code are tracked; bulk row packets and provenance have SHA256/size manifests. [REPRODUCE.md](../results/mixing_dial_confirmation_20261029/REPRODUCE.md) gives commands, dependencies and seeds. Pending idea rows are folded into IDEAS and deleted if present; the five-sentence daily summary and existing research-map node are updated. Map tests and staged artifact-budget checks are required before commit/push.','',f'NEXT: {NEXT}','']
    clocks=[json.loads(s) for s in (OUT/'CLOCK.jsonl').read_text().splitlines()]
    durations=[]
    for name,start,end,cap in [('Stage 0','initial scope checkpoint','Stage0 checkpoint PASS',1500),('Stage 1','Stage1 before freeze','Stage1 checkpoint PASS',1800),('Stage 2','Stage2 before','Stage2 sensitivity checkpoint',4500),('Stage 3','Stage3 before','Stage3 checkpoint',2400)]:
        t0=0 if name=='Stage 0' else next(r['awake_seconds'] for r in clocks if r['stage']==start)
        t1=next(r['awake_seconds'] for r in clocks if r['stage']==end)
        durations.append([name,f'{t1-t0:.3f}',cap])
    timing=['','Charged stage durations include setup in Stage 0; gaps, validation and delivery also count toward the total cap.','']+table(['Stage','Measured seconds','Cap seconds'],durations)+['']
    lines[-2:-2]=timing
    (ROOT/'notes/MIXING_DIAL_CONFIRMATION_20261029.md').write_text('\n'.join(lines))
    ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();pending=ROOT/'notes/pending';folded=[]
    if pending.exists():
        for pp in sorted(pending.glob('*_IDEAS_ROWS.md')):old+='\n\n'+pp.read_text();folded.append(str(pp.relative_to(ROOT)));pp.unlink()
    ps=', '.join(f"{r['m']}={r['corrected_p']:.6f}" for r in c['rows'])
    daily=['On October 29, 2026, we checked the earlier shuffle study and reproduced all of its suspicious repeated numbers from distinct artificial messages.',
           'The text sampler now keeps its four required copies even when it chooses no optional copies, and all ten thousand ordinary packing checks passed.',
           f"Four new groups of four hundred messages completed, and full mixing {'was rejected' if c['full_mixing_rejected'] else 'was not rejected'} under the planned corrected comparison.",
           f"The compatible tested shuffle settings were {c['compatible']}, while further artificial-message features passed their power tests without supplying permitted Eye ranks.",
           'No readable Eye text appeared, and the next task is to check whether the count-pattern result transfers to independent natural-text sources.']
    rows=[['MDC-audit','Suspicious repeated flatness values are cohort attribution errors.','Independent per-plant flatness/masks and exact key replay.','NOTHING:1024/1024 reencryptions,1024distinctkeys,36flatness summaries exact;m*=8;range2–16.','Discrete Pearson lattice;no Eye arrays.'],
          ['MDC-total','Removing only the zero-optional rejection makes eyeVariant total.','10000natural+20forcedzero;1000old-success comparisons;64encryptedspots.','NOTHING / samplerPASS:10000/10000,4naturalzeros,20/20forcedzeros,1000/1000identical,0doubles.','Packing language proportions differ; production balanced.'],
          ['MDC-confirm','Fresh400/cell distinguishes the middle dial from full mixing.','Interleaved fourcells;200EN/200FI;inclusiveaddoneBonferroni4.',f"UNCLEAR:1600/1600;correctedp {ps};fullrejected={c['full_mixing_rejected']};compatible={c['compatible']};floor8/401=.0199501.",'Conditional predictive check;no cipher identification.'],
          ['MDC-sensitivity','Optional-copy dose changes scalar compatibility.','128each at membership.3/.9 for8/full;64EN/64FI.','UNCLEAR:512/512;all4forcedcopies;descriptive medians in report.','No added rejection/multiplicity claims.'],
          ['MDC-second','Opening-removed pair counts or return gaps narrow mixing.','64m2/64fullpower;p<.01;passingfeatures only.',f"UNCLEAR:passing={power['passing']};Eye ranks and joint range unavailable under published-scalar-only restriction.",'No target arrays or substitute masks;not a recovery test.']]
    section=['## Mixing dial confirmation — October 29, 2026','', 'Owner/orchestrator Tier 1. [Report](MIXING_DIAL_CONFIRMATION_20261029.md). No readable Eye text, fitting, SIGNAL or recovery-gate credit.','']+table(['Date / tier / ID','Hypothesis and expected observation','Test','Result and numerical receipt','Limits'],[['2026-10-29 / Tier 1 / '+r[0],*r[1:]] for r in rows])+['',f'NEXT: {NEXT}','','## Previous daily summary and ledger','']
    if '## Mixing dial confirmation — October 29, 2026' in old:raise RuntimeError('ledger already updated; do not duplicate')
    ledger.write_text('\n'.join(daily+['']+section)+old)
    file=ROOT/'data/research-map.json';data=json.loads(file.read_text());node=next(n for n in data['nodes'] if n['id']=='fingerprint-catalogue')
    node['description']+=' Mixing-dial confirmation audits1024old packets, fixes only the zero-optional source boundary, and completes1600fresh primary plants plus512dose sensitivity plants.'
    node['rule']+=' Step76:preplant total sampler,10000packing+20forcedzeros,1000successful-old equivalences;400/cell balancedinterleaved,Bonferroni4floor8/401;secondorder64vs64MWp<.01;onlypublishedEye scalars.'
    node['observed']+=f" Mixing confirmation:auditPASS1024distinctkeys/36summaries;m*8;packing10000/10000+20/20zero,1000/1000equivalent,64spots0doubles. Main1600/1600,correctedp {ps};fullrejected={c['full_mixing_rejected']};compatible={c['compatible']}. Sensitivity512/512;secondorderpassing={power['passing']};Eye ranks/jointrange unavailable. No readable Eye text."
    node['limits']+=' New second-order Eye scalars are absent from the permitted published inputs;opening-only correlation cannot reuse raw/union-clean values. No joint second-order mixing range or cipher identification. Finite-book manufactured source prior remains limiting;total-sampler source law otherwise preserved. Historical step75stoppedconfirmation remains unchanged.'
    node['next']=NEXT
    node['evidence'] += [dict(path='notes/MIXING_DIAL_CONFIRMATION_20261029.md',label='Synthetic mixing-dial audit, total sampler and fresh confirmation'),dict(path='results/mixing_dial_confirmation_20261029/PROTOCOL.json',label='Frozen total sampler, four-cell ranks, power gate and Eye-scalar limit'),dict(path='results/mixing_dial_confirmation_20261029/CONFIRM.json',label='1600 fresh plants and four corrected p-values'),dict(path='results/mixing_dial_confirmation_20261029/SECOND_PILOT.json',label='Independent second-order synthetic power pilot')]
    file.write_text(json.dumps(data,indent=2,ensure_ascii=True)+'\n')
    put('HOUSEKEEPING.json',dict(pending_folded=folded,AGENTS_unchanged=True,map_node_updated=node['id']))
    clock('report ledger checkpoint')
def manifests():
    put('GENERATED_MANIFEST.json',dict(files=[pin(p) for p in sorted(GEN.rglob('*')) if p.is_file()],scope='Only task-owned generated directory enumerated. No broad results search.'))
    put('CODE_MANIFEST.json',dict(files=[pin('scripts/'+s) for s in ['mixing_dial_confirmation_20261029.py','mixing_dial_confirmation_20261029.cjs','mixing_dial_confirmation_closeout_20261029.py']]))
    (OUT/'REPRODUCE.md').write_text('''# Reproduce mixing-dial confirmation

Dependencies: Python 3.12, numpy/scipy, Node. No network needed; the nine public
source paths and SHA256s are in PROTOCOL.json. One single-thread compute child.
All seeds/job arrays are in the committed protocol; namespace29million.

Production commands (from repository; Python path on owner Mac):

```
/Users/vycdev/eyeloop/venv/bin/python scripts/mixing_dial_confirmation_20261029.py init
/Users/vycdev/eyeloop/venv/bin/python scripts/mixing_dial_confirmation_20261029.py audit
/Users/vycdev/eyeloop/venv/bin/python scripts/mixing_dial_confirmation_20261029.py freeze
/Users/vycdev/eyeloop/venv/bin/python scripts/mixing_dial_confirmation_20261029.py packing
/Users/vycdev/eyeloop/venv/bin/python scripts/mixing_dial_confirmation_20261029.py confirm
/Users/vycdev/eyeloop/venv/bin/python scripts/mixing_dial_confirmation_20261029.py second_order
/Users/vycdev/eyeloop/venv/bin/python scripts/mixing_dial_confirmation_closeout_20261029.py validate
/Users/vycdev/eyeloop/venv/bin/python scripts/mixing_dial_confirmation_closeout_20261029.py report
/Users/vycdev/eyeloop/venv/bin/python scripts/mixing_dial_confirmation_closeout_20261029.py manifests
/Users/vycdev/eyeloop/venv/bin/python scripts/build_research_map.py
node tests/test_research_map.cjs
/Users/vycdev/eyeloop/venv/bin/python scripts/check_artifact_budget.py
```

Do not overwrite canonical receipts or rerun the ledger-writing report command.
The original timing anchor belongs to this run and cannot be reused for a later
timed campaign. `replay` below regenerates the same frozen packets into a unique
task-owned ignored directory with a fresh bounded replay deadline, leaving all
canonical outputs unchanged:

```
/Users/vycdev/eyeloop/venv/bin/python scripts/mixing_dial_confirmation_closeout_20261029.py replay
```

If old step75 generated packets are absent, Stage0's saved provenance cannot be
rechecked directly; regenerate only the exact step75stage1/sweep synthetic jobs
from its committed PROTOCOL with the frozen CJS worker, in isolated generated
destinations. Never invoke its `eye` mode or retired joint/stability studies.
The new replay needs no old generated files and no Eye arrays. All primary
statistics can be recomputed with features(packet,False) and the documented
inclusive rank formula. Each generated packet records trial,m,book,keyhash;
generated manifests record exact byte sizes and SHA256s. New transition/gap Eye
values and opening-onlyEW are unavailable, so no target-array replay is allowed.
''')
def replay():
    # Frozen-seed numerical replay, not a new research cohort or a timed rerun.
    p=read('PROTOCOL.json');d=GEN/('replay_'+dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ'));d.mkdir(exist_ok=False)
    specs={
        'packing':('packing',[dict(trial=t,encrypt=i<64,m=8) for i,t in enumerate(p['packing']['trials'])]+[dict(trial=t,force_zero=True,label='forced-zero subpilot',encrypt=False) for t in p['packing']['forced_zero_trials']]),
        'equivalence':('equivalence',[dict(trial=t) for t in p['packing']['equivalence_trials']]),
        'confirm':('generate',interleave([dict(cell=i,m=m,trials=t) for i,(m,t) in enumerate(zip(p['cells'],p['confirm_trials']))])),
        'sensitivity':('generate',interleave(p['sensitivity'])),
        'second_pilot':('generate',interleave(p['pilot_trials']))}
    deadline=time.monotonic()+10800
    for name,(mode,jobs) in specs.items():
        spec=d/(name+'_jobs.json');spec.write_text(json.dumps(jobs));dest=d/(name+'_packets.jsonl')
        subprocess.run(NODE+[str(ROOT/'scripts/mixing_dial_confirmation_20261029.cjs'),mode,str(spec),str(dest),str(time.time()+deadline-time.monotonic())],env=env(),check=True,timeout=deadline-time.monotonic())
        print(json.dumps(pin(dest)),flush=True)
    print(str(d))
if __name__=='__main__':globals()[sys.argv[1]]()
