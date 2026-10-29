"""Reporting only: reads sealed receipts, never generates or selects packets."""
from common import *
from run import verify,SIMPLE_EYE
import shape
clock('Closeout before runtime IO audit and report')
p=verify();v=read('VALIDATION.json');assert v['status']=='PASS'
pinned={x['path'] for x in p['pins']};audits=[]
for f in sorted(GEN.glob('*.IO.json')):
 paths=json.loads(f.read_text());paths=paths.get('files',[]) if isinstance(paths,dict) else paths
 runtime=[s for s in paths if '/generated/' not in s or s.endswith('.txt')]
 missing=sorted(set(runtime)-pinned);assert not missing,(f.name,missing)
 audits.append(dict(file=f.name,runtime_reads=len(runtime),all_prefreeze_pinned=True))
save('PROVENANCE.json',dict(status='PASS',all_runtime_and_source_reads_prefreeze_pinned=True,audits=audits,python_runtime=sys.version,node_version=subprocess.check_output(['node','--version'],text=True).strip(),priority='nice+10 attempted for each worker; sandbox EPERM, inherited priority unverified; no escalation',read_scope='Exact pinned historical implementation, saved synthetic packets, published card constants and nine public books; no Eye arrays/hash, private fixture, step155, scratch traversal, game data or external sources',precheck_adapter=p['precheck_adapter_correction']))
stages={s:read(s.upper()+'.json') for s in ['pilot','screen','confirm']};pilot=stages['pilot'];conf=stages['confirm'];z=conf['cells']['QM8'];ctrl=conf['key_shuffled_controls']['QM8']
def n(x):return 'undefined' if x is None else str(x) if isinstance(x,int) else f'{x:.6g}'
def interval(d):return f"{n(d['median'])} [{n(d['central95'][0])}, {n(d['central95'][1])}]"
def counts(z):return '/'.join(str(z[k]) for k in ['corner','triple','onset_corner','onset_shape'])
def rates(z):return ' / '.join(f'{x:.6f}' for x in z['bin_rates'])
def yes(b):return 'PASS' if b else 'FAIL'
allcells=[(s,a,c) for s,d in stages.items() for a,c in d['cells'].items()]
allcontrols=[(s,a,c) for s,d in stages.items() for a,c in d.get('key_shuffled_controls',{}).items()]
main=['| Stage / arm | n | Corner/triple/onset/onset+shape | Shape hits | S2 median [central95] | E8 median [central95] | D66 median | Structure / JOINT |','| --- | ---: | --- | ---: | --- | --- | ---: | --- |']
for s,a,c in allcells:main.append(f"| {s}/{a} | {c['n']} | {counts(c)} | {c['shape_hits']} | {interval(c['S2'])} | {interval(c['E8'])} | {n(c['shape']['median'])} | {yes(c['structure_pass'])} / {yes(c['JOINT'])} |")
lag=['| Stage / arm | R1–4 / R5–8 / R9–16 / R17–32 / R33–64 |','| --- | --- |','| Eye, quoted | .027778 / .076389 / .059028 / .059028 / .014757 |']
for s,a,c in allcells:lag.append(f'| {s}/{a} | {rates(c)} |')
lag.append(f"| pilot/paired TB3 | {rates(pilot['TB3_paired_reference'])} |")
structures=['| Stage / arm | Six structure hit counts | All-six same-packet hits | Required per item |','| --- | --- | ---: | ---: |']
for s,a,c in allcells:
 h='/'.join(str(x['hits'][0]) for x in c['card']['structure'].values());structures.append(f"| {s}/{a} | {h} | {c['card']['joint'][0]} | {math.ceil(.1*c['n'])} |")
simple=['| Stage / arm | Statistic | Median [central95] | Eye | Inclusive lower add-one rank | Missing |','| --- | --- | --- | ---: | --- | ---: |']
for s,a,c in allcells:
 for k,d in c['simple'].items():simple.append(f"| {s}/{a} | {k} | {interval(d)} | {n(d['eye'])} | {1+d['le']}/{d['n']+1} = {n(d['lower_add_one_rank'])} | {d['missing']} |")
components=['| Stage / arm | R_early median [95%] / Eye lower rank | R_flat median [95%] / Eye lower rank | D66 Eye lower rank |','| --- | --- | --- | --- |']
for s,a,c in allcells:components.append(f"| {s}/{a} | {interval(c['R_early'])} / {n(c['R_early']['lower_add_one_rank'])} | {interval(c['R_flat'])} / {n(c['R_flat']['lower_add_one_rank'])} | {1+c['shape']['le']}/{c['n']+1} |")
controls=['| Stage / key shuffle | n | Corner/triple/onset/onset+shape | Shape hits | S2 [central95] | E8 [central95] | D66 median | Structure / JOINT | Five lag rates |','| --- | ---: | --- | ---: | --- | --- | ---: | --- | --- |']
for s,a,c in allcontrols:controls.append(f"| {s}/{a} | {c['n']} | {counts(c)} | {c['shape_hits']} | {interval(c['S2'])} | {interval(c['E8'])} | {n(c['shape']['median'])} | {yes(c['structure_pass'])} / {yes(c['JOINT'])} | {rates(c)} |")
scalar=['| Confirm QM8 card scalar | Median | Central95 | Eye |','| --- | ---: | --- | ---: |']
for k,d in z['card']['scalars'].items():scalar.append(f"| {k} | {n(d['median'])} | [{n(d['central95'][0])}, {n(d['central95'][1])}] | {n(d['eye'])} |")
language=['| Stage / arm / language | n | Counts corner/triple/onset/onset+shape | S2 [central95] | JOINT |','| --- | ---: | --- | --- | --- |']
for s,a,c in allcells:
 for l,d in c['per_language'].items():language.append(f"| {s}/{a}/{l} | {d['n']} | {counts(d)} | {interval(d['S2'])} | {yes(d['JOINT'])} |")
curve='; '.join(f"k={a[2:]}: {interval(c['S2'])}" for a,c in pilot['cells'].items() if a.startswith('QM'))
text=f'''# Quarantine amplitude dial — October 29, 2026

**Frozen reading: SHAPE LEAD for QM8; no readable Eye plaintext appeared.** The selected k=8 law yields **{z['onset_shape']}/256 onset+shape**, JOINT and all six structure floors. S2 is **{interval(z['S2'])}**. This is a finite synthetic source/key-prior reachability result: its pooled lag curve still has an early excess and a declining tail, its median D66 is {n(z['shape']['median'])}, and none of256 is at or below the Eye D66. QTC does not advance. There is no cipher identification, family exclusion, new cipher SIGNAL, Tier2 promotion or recovery-gate credit.

Owner/orchestrator step156, lane2, Tier1. Conservative UTC start **{START.isoformat()}**, measured-awake cap **12,600s** (3.5h). The owner-described never-sleep Mac is charged UTC elapsed conservatively. Frozen before all fresh draws at **{p['frozen_utc']}**, protocol SHA256 **`{(OUT/'protocol.sha256').read_text().strip()}`**. Research and independent validation checkpoint at **{read('VALIDATION.json')['packets']} packets**, {(dt.datetime.fromisoformat(rows(OUT/'CLOCK.jsonl')[-2]['utc'])-START).total_seconds():.3f} charged seconds or less before closeout; CLOCK.jsonl is authoritative for all before-stage and after-stage checks. One executor, no subagents.

## Stage0 replay gate and pins

**PASS:8Q4+8TS4+8TB3=24/24 saved packets.** Each reproduces exact ciphertext, full source/key/packet, supplied-key physical decoding, S2, all64 lag/opportunity counts, D66 and every card-v2 scalar/structure/status/hit field. Maximum card field error is **0**. The D66 hand fixture is unchanged. Full historical packet/score files authenticate against their committed manifests. PRECHECK.json retains the per-packet checks and hashes.

The first saved-only harness omitted TB3's `stage` metadata in its input job. Its common fields, including all ciphertext/source/key fields, were identical; the full-packet assertion caught only that omitted field. The adapter was corrected and all24 replayed before freeze or fresh draws. Both saved-only attempts remain in generated storage. There was no mismatch in a required scientific gate quantity and no historical implementation edit.

MODULE_PINS.json and protocol.json pin **every custom runtime module and public source read**, including both previously omitted lazy imports, before the pilot. PROVENANCE.json checks the actual IO manifests after every cohort and replay: no unpinned module/source read. The local legacy encoder and D66 are byte copies of148; the saved replays call unchanged148/121 code. All other reused modules are unchanged and SHA256-pinned rather than edited.

## Frozen laws and decisions

The source is the exact nine-book armA plus BE(3) recipe: one uniformly selected opening-tree child receives a same-book three-letter replacement immediately after each increasing fork; later descendant edits overwrite ancestors. Whole plans are conditioned only on the exact36 opening relations. Same source realization across all laws, controls and the fresh paired TB3 reference. Same83 labels, nine shared-reset bodies and1,027characters. No source/rate mixture, extra encoder menu or Eye fit. Namespace156000000; pilot156020000, screen156100000, confirmation156200000; all cohorts half English/half Finnish.

**QM:** retain Q4's common sparse-cross shuffle on37 active F/42N and four nonreader F FIFO slots. After common shuffle, apply k keyed letter-dependent transpositions in each active class, then unchanged Q4 emitted-card FIFO insertion. Distinct uniformly selected endpoints; FIFO never mixed. Eight pairs per class/letter are drawn once and prefixes couple k=1,2,4,8. The historical148 Q4 key law is unchanged; mixing and BE(3) use new156 streams. k=0 is the historical reference, not a fresh selectable arm.

**QTC:** retain the exact121 TC-m16-L3,c=.015673386 base key/transcript and BE(3) source. Four uniformly selected nonreader F coordinates are reserved for FIFO. The precise83-site implementation deletes those four coordinates from each original TC action cycle, yielding its induced permutation on79 active sites, then inserts the emitted card using exactly Q4's FIFO cycle. The original full TC actions are retained in every packet and independently checked by a different cycle-list algorithm. Reserving FIFO slots necessarily changes the final augmented action: this tests this canonical FIFO addition, not unchanged final TC table bytes or every possible quarantine extension. No new TC proposals, rejection, crossing-rate change, source change or online guard.

Each fixed per-letter action is invertible. Output enters q3, then moves q2,q1,q0 and returns to the active deck. FIFO coordinates never enter the read bank. Guard firings are **0** throughout. The queue direction matches Q4's gather convention.

Matched controls jointly permute the alphabet assignment of readers/actions/pairs/mixing/TC tables under one shared permutation for all9bodies, keeping deck, shuffle, FIFO and the exact source blocks/tree. These are same-key-marginal diagnostic controls; they are not controls expected to lack synthetic structure or readable known plaintext. No unknown-key/null readability campaign is attempted.

QM eligibility: each structure item at least4/32 and S2 central95 contains66; select most onset+shape, then lower D66 median, then smaller k. QTC eligibility: paired one-sided mean-D66 sign-flip p<.01 versus32 fresh same-source/same-base-key plain TB3, with structure floors kept. The sign-flip test uses131,071 fixed-seed Monte Carlo permutations, seed156900001, inclusive ties/add-one p; this is individual pilot selection evidence. Screen128 per advancing law, then select most onset+shape (ties lower D66 then fixed arm order) for a sole fresh256 confirmation. No screen JOINT requirement was specified or added: screen QM8 S2 [16,65] fails containment but it still advances by the frozen rule.

## Amplitude curve, selection and QTC pilot

Fresh32-packet S2 medians and inverse empirical central95: **{curve}**. The historical Q4 k=0 screen reference is393 [277,574], n128; it is not paired with these new32-packet cohorts. There is a median crossing of66 between k=2 and4. Both k=4 and8 have66 within their pilot intervals and pass structure. Their onset+shape counts are0 and1; **k=8 is selected**. No unregistered intermediate k is tried.

QTC: D66 median **{n(pilot['cells']['QTC']['shape']['median'])}**, paired mean difference **+{n(pilot['QTC_paired_test']['mean_difference'])}**, improvement p **{n(pilot['QTC_paired_test']['p'])}**. Its corner/triple/onset/onset+shape counts are **{counts(pilot['cells']['QTC'])}/32** and structure passes. It fails the p<.01 rule and stops after pilot; its screen/confirmation are **NOT RUN**, not zero. The result concerns the declared canonical lift only.

{chr(10).join(main)}

Corner is b>=110.904 and S2<=66; triple adds C6>=32.5091324; onset adds defined E8<=.227; onset+shape adds nonempty D66<=7.814727903251179. JOINT is cohort containment of all six published card scalars and S2, all six structure frequencies and zero doubles. It is not a claim that all scalar equalities occur in one packet. Central95 uses ranks1/32,4/125,7/250 atn32/128/256. SHAPE LEAD requires>=5/256 onset+shape AND JOINT AND structure; WEAK requires shape and S2 separately reachable without that conjunction; NONE otherwise.

Structure order: passages>=18, extras>=13, max offsets>=4, closures>=69, noncommuting>=119, triangle agreements>=25 with zero failures. UNKNOWN closures do not earn hits.

{chr(10).join(structures)}

## Lag shape, including simple diagnostics

D66 is unchanged: a66-return-normalized profile deviance against opportunity×(14/31,1,1,1), first four bins; fixed region7.814727903251179. Its geometric cutoff is not a calibrated chi-square95% confidence claim for dependent pairs. Eye D66={shape.EYE['shape']:.12g}. Only quoted Eye counts4/11/17/34/17, opportunities144/144/288/576/1152 and published card constants are used; no Eye arrays/file/hash. No concurrent155 output was read.

{chr(10).join(lag)}

F_early=R1–4/R1–32 and F_late=R17–32/R1–32. The opportunity-weighted log-rate slope is OLS log((count+.5)/opportunity) against bin index0,1,2,3, with weights equal to opportunities; the half-count is frozen for every bin, including nonzero bins, to keep zero bins finite. R_early=R1–4/R5–32, R_flat=R17–32/R5–16; the fourth simple diagnostic is their quotient. Undefined ratios are missing, not zero. Ranks are inclusive lower add-one `(1+#finite values<=Eye)/(nfinite+1)`, descriptive only. Pooled values and component ratios are in each arm's JSON table.

{chr(10).join(simple)}

{chr(10).join(components)}

**The dial lowers amplitude but does not preserve the typical refractory shape.** The confirmation pooled first-bin rate is .069797, versus Eye .027778; its17–32 rate is .021016, versus Eye .059028. Its median F_early={n(z['simple']['F_early']['median'])} versus Eye {n(SIMPLE_EYE['F_early'])}; median F_late={n(z['simple']['F_late']['median'])} versus Eye {n(SIMPLE_EYE['F_late'])}; slope={n(z['simple']['log_rate_slope']['median'])} versus Eye +{n(SIMPLE_EYE['log_rate_slope'])}. The Eye lower ranks are respectively17/257,233/257,246/257 and16/257 for the four simple statistics. All four are inside broad per-packet central95, while Eye D66 is below every confirmed packet. The frozen8/256 qualifying tail and the unfavorable pooled/median shape are both retained; the reading is not changed after seeing either.

## Full card, controls and language strata

{chr(10).join(scalar)}

The Eye is often in a low tail of broad scalar distributions: b median935.598 and flatness median1116.53 far exceed their Eye constants. JOINT means the predeclared containment/frequency criterion, not a typical full-card match or an estimated probability of the Eye. Sparse-cross key/source priors and manufactured opening/copied-block structure constrain every conclusion.

{chr(10).join(controls)}

QM8's key-shuffled confirmation also yields **{ctrl['onset_shape']}/256 onset+shape**, JOINT and structure pass. This is consistent with its intended same key marginal and supplies no evidence that the original key assignment is exceptional. Controls' full simple-statistic intervals/ranks and per-language/scalar fields are retained in the JSON receipts.

{chr(10).join(language)}

## Independent verification and operational scope

**PASS:{v['packets']:,} fresh packets /{v['roundtrip_characters']:,} characters**, including32 paired plain-TB3 references; all supplied-key forward/decode, ranges, lengths,36opening relations and zero doubles. All1,088 QM/QTC packets satisfy the every-position four-tick return gap. Every key's mixing/FIFO construction is checked independently. **16 independent physical-location decodes, scalar/C6/S2/E8 recounts, all64lag/opportunity recounts and D66 calculations pass**; maximum numeric discrepancy **{v['maximum_error']:.12g}**. Those16 full source/key/ciphertext packets also replay exactly. All{v['source_pair_checks']} trial groups preserve the same source across laws/controls/reference. VALIDATION.json identifies all16 packets.

One waiting controller invokes one single-thread Node worker; numerical pools are limited to1. nice+10 was attempted for every worker and denied with EPERM by the sandbox; inherited priority is unverified, with no escalation/settings change. Every worker has completed; no persistent helper is started. No downloads/installs, game/save/login, private fixture, historical Eye answer, scratch traversal, external research post/contact, unrelated-process intervention or power/event-log access. The only cross-clone reads are exact pinned public corpora and the historical C6 module. New writes/temp/cache/bulk remain in this clone's task-owned paths. Owner98%-plus-proven-equivalence recovery gate is unchanged and unattempted; natural synthetic known-key sources are not recovered Eye text.

The only ledger handoff is notes/pending/step156_IDEAS_ROWS.md. Lane1-owned IDEAS/README/AGENTS/map files and other pending files are untouched; no research-map build. Protocol, module pins, CLOCK.jsonl, per-arm tables, precheck/provenance/validation receipts and reproduction commands are under results/quarantine_amplitude_dial_20261029/. Generated bulk is ignored with SHA256/size manifest. CHECKS.json records staged artifact-budget validation.

NEXT: On fresh synthetic QM8 packets, test whether low D66 and S2 near66 co-occur with all six scalar values near their Eye constants, using a frozen same-packet full-card criterion and the same key-shuffled controls. Requires new direction; not started here.
'''
# Keep the measured research completion number exact rather than inferred from
# a later reporting checkpoint.
research=next(r['charged_seconds'] for r in rows(OUT/'CLOCK.jsonl') if r['stage']=='Validation independent16 PASS checkpoint')
start=text.index('Research and independent validation checkpoint at **');end=text.index(' One executor, no subagents.',start)
text=text[:start]+f"Research and independent validation finish at **{research:.3f} charged seconds**. CLOCK.jsonl is authoritative for before-stage and after-stage checks; closeout stays within the same cap."+text[end:]
for before,after in {
 'none of256':'none of 256','step156, lane2, Tier1':'step 156, lane 2, Tier 1',
 'PASS:8Q4+8TS4+8TB3':'PASS: 8 Q4 + 8 TS4 + 8 TB3','all64':'all 64',
 'all24':'all 24','copies of148':'copies of 148','unchanged148/121':'unchanged 148/121',
 'exact36':'exact 36','Same83':'Same 83','and1,027characters':'and 1,027 characters',
 'Namespace156000000':'Namespace 156000000','pilot156020000':'pilot 156020000',
 'screen156100000':'screen 156100000','confirmation156200000':'confirmation 156200000',
 'on37 active F/42N':'on 37 active F / 42 N','historical148':'historical 148',
 'new156':'new 156','exact121':'exact 121','precise83-site':'precise 83-site',
 'on79 active':'on 79 active','all9bodies':'all 9 bodies','at least4/32':'at least 4/32',
 'contains66':'contains 66','versus32 fresh':'versus 32 fresh','uses131,071':'uses 131,071',
 'Screen128':'Screen 128','fresh256':'fresh 256','Fresh32-packet':'Fresh 32-packet',
 'is393':'is 393','n128':'n=128','new32-packet':'new 32-packet','of66':'of 66',
 'and4.':'and 4.','and8 have66':'and 8 have 66','are0 and1':'are 0 and 1',
 '**16/14/3/1/32**':'**16/14/3/1**, each out of 32',
 'ranks1/32':'ranks 1/32','atn32/128/256':'at n=32/128/256',
 'requires>=5/256':'requires >=5/256','a66-return':'a 66-return',
 'region7.814727903251179':'region 7.814727903251179',
 'chi-square95%':'chi-square 95%','counts4/11/17/34/17':'counts 4/11/17/34/17',
 'opportunities144/144/288/576/1152':'opportunities 144/144/288/576/1152',
 'concurrent155':'concurrent step 155','index0,1,2,3':'index 0,1,2,3',
 'frozen8/256':'frozen 8/256','median935.598':'median 935.598','median1116.53':'median 1116.53',
 'All1,088':'All 1,088','**16 independent':'**16 independent',
 'Those16':'Those 16','all16':'all 16','limited to1':'limited to 1',
 'Owner98%':'Owner 98%','Lane1-owned':'Lane 1-owned',
}.items():text=text.replace(before,after)
(ROOT/'notes/QUARANTINE_AMPLITUDE_DIAL_20261029.md').write_text(text)
summary=f'''# Step156 lane2 handoff — quarantine amplitude dial

Q4's within-class mixing dial lowers S2 medians213.5/119.5/61/32.5 at k1/2/4/8, and selectedQM8 confirms8/256 onset+shape with JOINT and structure, meeting the frozen SHAPE LEAD rule while retaining an unfavorable pooled early spike. The canonical TC+FIFO lift fails its paired D66 pilot (p=.97226); no readable Eye plaintext, cipher SIGNAL or recovery-gate credit appeared.

| ID | Tier | Hypothesis / expected observation | Test | Result | Numerical line | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| STEP156-QM | 1 | Letter-dependent within-class swaps reduce Q4 return amplitude while retaining its refractory shape. | Frozenk1/2/4/8,32pilot+matched controls each; selectk8,128screen and256freshconfirmation with matchedcontrols;24savedgate+16independentchecks. | UNCLEAR — frozen SHAPE LEAD; typical shape not retained, no cipher SIGNAL. | k1/2/4/8 S2med213.5/119.5/61/32.5; confirm194/151/20/8corner/triple/onset/onset+shape,16shapehits;S2=35[15,73],D66med43.4086;rates.069797/.044651/.029582/.021016/.019121;JOINT+structurePASS;controls8/256. | [Report](../QUARANTINE_AMPLITUDE_DIAL_20261029.md), results/quarantine_amplitude_dial_20261029/ |
| STEP156-QTC | 1 | Add Q4 FIFO to the exact TC-m16-L3 base key via canonical induced-action restriction; expect improved refractory D66 with structure kept. | 32pilot+32matchedcontrols,32fresh pairedTB3 on samesource/basekey;131071signflips. | NOTHING in declared pilot; noadvance; this lift only, not family exclusion. | S2med34.5[15,77],D66med47.5758,pairedmeanD66delta+9.90657,p=.9722595;16/14/3/1counts;structurePASS;rates.068576/.055990/.039062/.017578/.013482. | [Report](../QUARANTINE_AMPLITUDE_DIAL_20261029.md), PILOT.json |

NEXT: Test same-packet full-card typicality among fresh QM8 low-D66, near66-return packets under a frozen criterion and matched key-shuffle controls. Requires new direction; not started.
'''
(ROOT/'notes/pending/step156_IDEAS_ROWS.md').write_text(summary)
save('GENERATED_MANIFEST.json',dict(files=[pin(f) for f in sorted(GEN.iterdir()) if f.is_file()],scope='Task-owned ignored bulk; no source files duplicated; two saved-only metadata-adapter attempts retained'))
clock('Closeout report provenance manifest and sole pending handoff complete checkpoint')
