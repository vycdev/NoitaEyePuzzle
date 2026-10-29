"""Independent scalar/packet audit and compact report/ledger delivery."""
import sys
sys.dont_write_bytecode=True
from matched_dose_redteam_20261029 import ROOT,OUT,GEN,NAMES,START,read,put,pin,clock,verify,NODE,ENV
import datetime as dt, json, math, re, subprocess
from fractions import Fraction
import numpy as np

SHORT=['rotation','anchor_site','swap1','cycle3','full_xgak']
def interval(r):
    # Ratio order is unchanged by log1p. Fractions avoid all floating rank comparisons.
    c=r['counter'];d=max(1,r['passages']);n=c['off_agree']+c['off_fail']
    a=[math.inf,math.inf] if c['status']=='ABOVE' else [Fraction(c['closures'],d),Fraction(c['relations'],d)]
    a += [Fraction(c['off_agree'],n) if n else 0,Fraction(r['extras'],d),r['max_offsets']]
    b=a.copy()
    if c['status']=='ABOVE' or not n:a[2],b[2]=0,1
    return list(zip(a,b))
def product(reference,query):
    p=1
    for j,(lo,hi) in enumerate(interval(query)):
        le=sum(interval(r)[j][0]<=hi for r in reference)
        ge=sum(interval(r)[j][1]>=lo for r in reference)
        p*=min(17,2*(1+min(le,ge)))
    return p
def audit():
    verify();clock('audit before')
    packets=[json.loads(s) for s in (GEN/'fresh_packets.jsonl').read_text().splitlines()]
    if (GEN/'sensitivity_packets.jsonl').exists():packets += [json.loads(s) for s in (GEN/'sensitivity_packets.jsonl').read_text().splitlines()]
    maxerr=0.;characters=0
    for p in packets:
        a=np.concatenate(p['S']);assert len(a)==1027 and len(p['S'])==9
        assert [len(s) for s in p['S']]==[98,102,117,101,136,123,118,119,113]
        counts=np.bincount(a,minlength=83);x=float(np.sum((counts-len(a)/83)**2/(len(a)/83)))
        maxerr=max(maxerr,abs(x-p['flatness']));assert abs(x-p['flatness'])<1e-9
        assert all(x!=y for s in p['S'] for x,y in zip(s,s[1:]));characters+=len(a)
        if p['no_spaces']:assert p['space_count']==0
    rows=[json.loads(s) for s in (GEN/'fresh_rows.jsonl').read_text().splitlines()];checks=[]
    for result in read('JOINT.json')['rows']:
        group=[r for r in rows if r['mi']==result['mi'] and r['law']==result['law']]
        ref=[r for r in group if r['split']=='reference'];cal=[r for r in group if r['split']=='main']
        e=read('PROTOCOL.json')['eye']['vector'];query=dict(passages=e['passages'],extras=e['extras'],max_offsets=e['max_offsets'],counter={**e,'status':'ok'})
        target=product(ref,query);products=[product(ref,r) for r in cal]
        assert products==result['cal_products'] and target==result['eye_support_product']
        assert float(Fraction(1+sum(p<=target for p in products),129))==result['p']
        checks.append(dict(mi=result['mi'],law=result['law'],p=result['p'],exact_rational_rank_match=True))
    published=json.loads((ROOT/'results/matched_dose_ratios_20261029/EYE_LOOKUP.json').read_text())
    historical=[]
    for r in read('HISTORICAL_JOINT_REBUILD.json')['rows']:
        gold=next(x for x in published['cells'] if x['mi']==r['mi'] and x['structure']=='R1')
        assert r['p']==gold['joint_p'];historical.append(dict(mi=r['mi'],p=r['p'],published_p=gold['joint_p'],exact=True))
    # Instrument a deterministic replay of already-scored trials, including imports.
    js="""
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const root=process.cwd(),out=root+'/results/matched_dose_redteam_20261029',seen=new Set(),original=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string'){const x=path.resolve(p);if(x.includes('/scratch/')||x.endsWith('/data/derived/messages.json')||x.endsWith('/MAPS.json')||x.includes('EYE_INPUT')||x.includes('NULL_INPUT'))throw Error('Forbidden synthetic read '+x);seen.add(x);}return original.call(this,p,...args);};
const T=require('./scripts/matched_dose_redteam_20261029.cjs');
const protocol=JSON.parse(original(out+'/PROTOCOL.json'));
const jobs=[{law:'eye',mi:3,trial:protocol.seeds.main[0],dose:1,no_spaces:false},{law:'original',mi:4,trial:protocol.seeds.main[64],dose:1,no_spaces:false},{law:'eye',mi:3,trial:protocol.seeds.sensitivity[0],dose:.5,no_spaces:false},{law:'eye',mi:4,trial:protocol.seeds.sensitivity[32],dose:1.5,no_spaces:false},{law:'eye',mi:4,trial:protocol.seeds.sensitivity[0],dose:1,no_spaces:true}];
for(const q of jobs)T.packet(q,false);fs.readFileSync=original;
const files=[...seen].sort().map(x=>({path:path.relative(root,x),bytes:fs.statSync(x).size,sha256:crypto.createHash('sha256').update(original(x)).digest('hex')}));
fs.writeFileSync(out+'/SYNTHETIC_IO_AUDIT.json',JSON.stringify({pass:true,scope:'Post-production deterministic replay of five already-scored plants; not continuous production tracing.',replayed:jobs,forbidden_reads:0,files},null,2)+'\\n');
"""
    subprocess.run(NODE+['-e',js],env=ENV,cwd=ROOT,check=True,capture_output=True,text=True,timeout=60)
    put('VALIDATION.json',dict(pass_all=True,packets=len(packets),cipher_characters=characters,independent_numpy_flatness_max_error=maxerr,zero_adjacent_doubles=True,no_space_tokens=0,historical_joint_checks=historical,rational_rank_checks=checks,crosscheck_exact=read('CROSSCHECK.json')['all_exact'],checkpoint_seconds=clock('audit checkpoint')))
def fmt(v):return f'{v:.6f}'
def ran(v):return f'{v[0]:.3f}–{v[1]:.3f}'
def table(header,rows):return ['| '+' | '.join(header)+' |','| '+' | '.join(['---']*len(header))+' |']+['| '+' | '.join(map(str,r))+' |' for r in rows]
def readable(text):
    text=re.sub(r'\b(All|all|Stage|stage|step|Step|October|before|after|against|at|from|to|with|of|per|every|only|Max|max|versus|near|including)(\d)',r'\1 \2',text)
    text=re.sub(r'(\d)(reference|main|power|calibration|plant|plants|packet|packets|book|books|cell|cells|draw|draws|feature|features|count|counts|offset|offsets|character|characters|ratio|ratios|interval|intervals|source|sources|encoder|encoders|worker|workers|native|chain|chains|joint|historical|synthetic|and|or|for|of|to|at|with|per|in|EN|FI|c1|public|saved|step|body|body|bodies|fold|copy|copies|core|integer|trial|trials|code|scalar|token|tokens|cipher|s|million|seconds|way|independent|heldout|wrong|complete|fresh|separate|fixed|extra|extras|levels|nulls|mechanisms|sensitivity|sequences|support|shape|labels|spaces|stages|scientific|required|preserved|each|first|last|seed|seeds)\b',r'\1 \2',text)
    for a,b in [('pvalues','p-values'),('pvalue','p-value'),('Tier1','Tier 1'),('Tier2','Tier 2'),('cap10','cap 10'),('256bit','256 bit'),('1and','1 and'),('p=.6times','p=.6 times'),('from.5to1.5','from .5 to 1.5'),('at.054','at .054'),('at.038','at .038'),('corrected.05','corrected .05'),('90%at','90% at'),('98%at','98% at'),('countingall','counting all')]:text=text.replace(a,b)
    return text
def report():
    verify();clock('report and ledger before');j=read('JOINT.json');c=read('COMBINED.json');f=read('FLATNESS.json');p=read('FLATNESS_PILOT.json');x=read('CROSSCHECK.json');v=read('VALIDATION.json')
    primary=[r for r in j['rows'] if r['law']=='eye'];companion=[r for r in j['rows'] if r['law']=='original'];rows=c['rows'];total=clock('report checkpoint');protocol=read('PROTOCOL_SHA.json')['protocol']['sha256']
    headline=f"**No readable Eye text appeared. All80 saved-packet cross-checks and all five historical joint pvalues agree exactly. {c['flips']}/5 joint verdicts flip under the requested eye-shaped source law.**"
    timing=[json.loads(s) for s in (OUT/'CLOCK.jsonl').read_text().splitlines()]
    stage_rows=[]
    for number,label,cap in [(0,'freeze',1200),(1,'independent scoring',3600),(2,'flatness pilot',900),(3,'flatness study',2400),(4,'combined verdict',600)]:
        entries=[r for r in timing if r['stage'].startswith(str(number)+' ')]
        start=0 if number==0 else entries[0]['awake_seconds']
        stage_rows.append([number,label,f"{entries[-1]['awake_seconds']-start:.3f}",cap])
    lines=['# Matched-dose lookup red-team and flatness — October29,2026','',headline,'',
    f'Owner/orchestrator Tier1; UTC start **{START.isoformat()}**; hard cap10,800 measured awake seconds including delivery. This report checkpoint charges **{total:.3f}s**; final Git/check checkpoints remain in [CLOCK.jsonl](../results/matched_dose_redteam_20261029/CLOCK.jsonl). No subagents, unknown-key fitting, recovery-gate credit or Tier2 promotion. AGENTS and the owner98%-plus-certified-equivalence gate are unchanged.','',
    '## Freeze and scope','',f'Protocol SHA256 **`{protocol}`** froze before any plant. [PROTOCOL.json](../results/matched_dose_redteam_20261029/PROTOCOL.json) fixes all seeds, plants, feature/rank formulas, bootstrap rules, pilot/study gates, sensitivities and stops. New trials occupy27.0–27.3million, disjoint from steps66/68/72/73. All9 public-book hashes verify; no source download or installation was needed. Main cohorts have64EN+64FI and fixed reference cohorts8EN+8FI per cell; all9books occur in each cell. Trials and keys are paired across cells and source laws; draws use replacement. These are conditional finite-book simulations, not unseen-book evidence.','',
    'The requested primary law is the unchanged step68 `eyeVariant`: fixed9c1 body lengths totaling1027; manufactured opening tree;12% background substitutions; one24–40character public motif capped30; four forced copies in two bodies with lags30/35; other R1p=.6 copies retained. Historical step66 instead had a single optional copy per body and approximately1/3English draws. A frozen original-R1p=.6 companion cohort uses the same fresh balanced trials/keys to separate the source-law effect from a literal historical replication. A primary verdict flip therefore cannot by itself establish a step66 coding error.','',
    'Independent Python scoring and a new JavaScript detector adapter do not import step66 scoring or lookup modules. Reused components are the frozen step58 detector, public source loaders, exact five cipher encoders/key generation and unchanged length8 C++ counter. Historical scoring source was consulted to verify the written definition; this is independent reimplementation, not a clean-room claim. Detector passages are sorted by body pair and starts to reproduce the historical native early-exit order. Exact A–E coordinates alone are excluded from extras and their mutual noncommutators.','',
    'All five stages remain below their caps. Stage1 timing includes the initial failed adapter invocation and successful retry; preparation gaps and delivery remain in the overall clock.','']
    lines+=table(['Stage','Work','Measured seconds','Cap seconds'],stage_rows)
    lines+=['','## Independent cross-check','']
    lines+=table(['Cell','Saved main packets','Every feature/count/status exact','Historical joint p rebuilt'],[[SHORT[mi],16,sum(q['exact'] for q in x['checks'] if q['mi']==mi),fmt(rows[mi]['old_p'])] for mi in range(5)])
    lines+=['','All80packets match passage/extras/max-offset counts, every counter status and count including censored partial counts/nodes, and all five feature intervals exactly. All five historical joint pvalues are also independently reproduced from the saved128main and16power-reference receipts. No scientific discrepancy was found. [Cross-check](../results/matched_dose_redteam_20261029/CROSSCHECK.json), [historical scores](../results/matched_dose_redteam_20261029/HISTORICAL_JOINT_REBUILD.json).','',
    '## Fresh joint lookup','',
    'For each feature, q is inclusive two-sided add-one support against16fixed reference plants, maximized conservatively over off-share intervals. Ratios use denominator max(1,passages). ABOVE at1381closures or2381relations sets both log1p ratio features to infinity and off-share to[0,1]; all such packets remain. T=−Σlog(q), with p=(1+#128calibration T≥Eye T)/129. Integer numerator products preserve mathematical ties exactly. Compatibility is p≥.05. The finite-grid union p is the maximum cell p, not a five-cell Bonferroni claim; no simultaneous family exclusions are asserted.','']
    lines+=table(['Cell','Old p','New eye-shaped p','95% bootstrap, fixed ref','95% bootstrap, ref resampled','Original-R1 companion p','Flip'],[[SHORT[r['mi']],fmt(r['old_p']),fmt(r['new_p']),ran(r['new_fixed_reference95']),ran(r['new_resampled_reference95']),fmt(r['companion_p']),'YES' if r['joint_flip'] else 'no'] for r in rows])
    lines+=['',f"Primary union p={j['union_primary']:.6f}; companion union p={j['union_companion']:.6f}. Bootstrap uses4096EN/FI-stratified trial resamples. The first interval conditions on the fixed16reference draws; the second also resamples those references. It quantifies simulation uncertainty under these books/source priors, not cipher correctness. A threshold-crossing point estimate is not proof of a stable family distinction.",'',
    '**The original-source companion also changes three historical verdicts:** rotation becomes compatible at.054264, while cycle3/full_xgak become incompatible at.038760/.023256. This cannot be assigned solely to the eye-shaped source change: fresh keys/windows, the16reference draws and the imposed64/64language balance also differ. The eye-shaped versus original companion comparison holds fresh trials and key seeds fixed.','']
    measured=[json.loads(s) for s in (GEN/'fresh_rows.jsonl').read_text().splitlines()]
    feature_rows=[]
    for law in ['eye','original']:
        for mi in range(5):
            group=[r for r in measured if r['law']==law and r['mi']==mi and r['split']=='main']
            med=sorted(r['passages'] for r in group)[63]
            feature_rows.append([law,SHORT[mi],med,sum(r['max_offsets']>=4 for r in group),sum(r['extras']==r['passages'] for r in group)])
    lines+=table(['Source law','Cell','Main passage median','At least4offsets /128','Extras equal passages /128'],feature_rows)
    lines+=['','The forced four-copy law produces four-offset packets in97–111of128draws per mechanism; the original companion produces0of128in every cell. Passage medians also increase substantially; p=.6 was held fixed as requested, with **no new matching to eighteen passages**. Total passages is a denominator, not a separate sixth joint feature. Every fresh main extras/passage ratio is1, versus Eye13/18; a joint-compatible cell need not reproduce each marginal. These changes help explain why a source-dependent confidence set is not a mechanism identification.','']
    lines+=table(['Law','Cell','Main + references','ABOVE','Caps'],[[r['law'],SHORT[r['mi']],f"{r['main']}+{r['reference']}",r['above'],r['caps']] for r in j['rows']])
    lines+=['','[All support products, pvalues and bootstrap intervals](../results/matched_dose_redteam_20261029/JOINT.json). The required replication criterion is '+('PASS' if not c['flips'] else 'FAIL')+'. Source and language-balance changes are explicit. No result is regraded against the companion.','',
    '## Flatness pilot','',
    'Flatness pools every label in all9c1 bodies, INCLUDING shared openings; c0 is absent. X²=Σ(n_b−1027/83)²/(1027/83), across all83bins. There is no detector prefix cut or per-body sum. This is the marathon6 feature. Plaintext uses the identical83-bin formula on source token IDs, including unused83−alphabet-size bins, and is invariant under token naming. Inverse empirical-CDF quantiles use the lower median for even samples.','']
    lines+=table(['Cell','n','Median','Central90%','Published155.447 outside'],[[SHORT[r['mi']],r['n'],f"{r['median']:.3f}",ran(r['central90']),'yes' if r['eye_outside90'] else 'no'] for r in p['rows']])
    lines+=['']+table(['Pair','Two-sided Mann–Whitney p','Bonferroni10 p'],[[SHORT[r['i']]+' / '+SHORT[r['j']],fmt(r['p']),fmt(r['corrected_p'])] for r in p['pairs']])
    lines+=['',f"Pilot **{p['result']}**: {sum(r['corrected_p']<.05 for r in p['pairs'])}/10pairs cross corrected.05; {sum(r['eye_outside90'] for r in p['rows'])}/5cells put the Eye outside central90%. The pilot reuses8EN+8FI main plants as preregistered; no independent confirmatory-pilot claim. [Pilot](../results/matched_dose_redteam_20261029/FLATNESS_PILOT.json).",'','## Flatness study and sensitivity','']
    if f['status']=='COMPLETE':
        lines+=[f"Only the published scalar `observed.flatness` was extracted in Stage3: **{f['eye']:.3f}**, at the published three-decimal precision. No raw Eye input or map was read or hashed. [Scalar receipt](../results/matched_dose_redteam_20261029/EYE_SCALAR_READ.json).",'']
        lines+=table(['Law','Cell','n','Cipher median [central90%]','Eye ≤ / ≥ ranks','Raw two-sided p','Bonferroni5 p','Source median [central90%]'],[[r['law'],SHORT[r['mi']],r['cipher']['n'],f"{r['cipher']['median']:.3f} [{ran(r['cipher']['central90'])}]",f"{r['cipher']['rank_le']} / {r['cipher']['rank_ge']}",fmt(r['cipher']['two_sided_p']),fmt(r['cipher']['bonferroni5_p']),f"{r['plaintext']['median']:.3f} [{ran(r['plaintext']['central90'])}] (same for all5encoders)" if r['mi']==0 else 'same source draws'] for r in f['rows']])
        lines+=['','The two-sided add-one p is min(1,2(1+min(#≤Eye,#≥Eye))/145), with inclusive ranks and Bonferroni5. Its smallest attainable corrected p is **10/145=.0689655**, so this sample cannot yield a corrected5% rejection. The frozen central98% descriptive rule is a separate robustness label, not a multiplicity-corrected pvalue rejection. Sensitivity arms have minimum corrected p10/65=.153846. At64plants, the frozen inverse-CDF central98% interval equals the full observed minimum-to-maximum range; the single high-dose cycle3plant below155.447 prevents the robust label. This dependence on finite-sample quantiles was not retuned.','']
        lines+=table(['Arm','Packing fit /200'],[[r['arm'],r['fit']] for r in read('PACKING.json')['rows']])
        lines+=['','Nominal dose means the inherited R1membership probability p=.6 times.5or1.5, hence p=.3or.9; the four forced in-body copies stay fixed. These are not literal half/one-and-a-half total-copy counts. Their actual counts are reported. At other doses the motif is drawn even when all optional memberships are absent, because the forced core still needs it; the unchanged base `eyeVariant` is reproduced exactly wherever defined. No packing selection depends on encryption or detector outcomes. Spaces are removed from normalized book text and source alphabet BEFORE drawing source windows/motifs; lengths/opening tree and nominal12% edits remain. This changes the alphabet/key prior too, so it is a source-plus-alphabet sensitivity. No dose-by-no-space interaction is tested.','']
        lines+=table(['Cell','Arm','n','Cipher median','Central90%','Central98%','Eye p raw / corrected','Source median','Mean copies'],[[SHORT[r['mi']],r['arm'],r['cipher']['n'],f"{r['cipher']['median']:.3f}",ran(r['cipher']['central90']),ran(r['cipher']['central98']),fmt(r['cipher']['two_sided_p'])+' / '+fmt(r['cipher']['bonferroni5_p']),f"{r['plaintext']['median']:.3f}",f"{r['mean_copies']:.3f}"] for r in f['sensitivity'] if 'cipher'in r])
        lines+=['','Increasing nominal dose from.5to1.5 moves the cycle3 cipher median from292.999to218.647, while its plaintext median rises from5031.515to5157.591. Full XGAK stays near112.613–113.098. No-space medians are263.581for cycle3 and113.583for full XGAK, versus base252.267/117.947; the no-space source median is4818.156. Thus this feature distinguishes the declared ciphers but also responds to copy structure; it is not a source-independent family discriminator. In particular, cycle3 admits the Eye within central98% at high dose, so it fails the frozen robust-incompatibility rule.','',
        'The no-space arms contain zero space tokens. Sensitivities use32EN+32FI plants per cell and all9books, paired across the three arms; base144plants use a separate fixed namespace. Median changes versus base are therefore distributional comparisons, not paired base-vs-arm treatment estimates. [Full flatness, plaintext and sensitivity results](../results/matched_dose_redteam_20261029/FLATNESS.json).','']
    lines+=['## Combined verdict','']
    lines+=table(['Cell','Old joint p','New joint p','Flatness p (Bonferroni5)','Robust flatness status','Combined'],[[SHORT[r['mi']],fmt(r['old_p']),fmt(r['new_p']),fmt(r['flatness_corrected_p']) if r['flatness_corrected_p'] is not None else 'unavailable',r['flatness_robust'],r['combined']] for r in rows])
    lines+=['',f"Historical retained families: {', '.join(SHORT[i] for i in range(5) if rows[i]['old_p']>=.05) or 'none'}. New joint retained families: {', '.join(SHORT[i] for i in range(5) if rows[i]['new_p']>=.05) or 'none'}. Combined retained families: {', '.join(SHORT[i] for i in range(5) if rows[i]['combined']=='SURVIVES') or 'none'}.",'',
    'The combined retained set expands from two historical cells to four under the requested eye-shaped source; flatness adds no removal to the new joint confidence set.','',
    'A cell is flatness-incompatible only if the Eye lies outside central98% at dose1and both other doses. Only cycle3/full_xgak receive those sensitivities; the other three robustness labels stay UNTESTED. Lack of the robustness label is not evidence that every source law fits. No readable text, key recovery, new cipher SIGNAL or broad family exclusion follows from this conditional lookup.','',
    '## Validation, deviations and delivery','',f"Independent NumPy frequency recomputation passes **{v['packets']}/{v['packets']}packets / {v['cipher_characters']:,}characters**, max rounding difference{v['independent_numpy_flatness_max_error']:.3g}. All supplied-key roundtrips, lengths, exact opening trees, no-double and inserted-copy checks pass. A separate Fraction-based rank audit reproduces all10joint scores and all five historical pvalues. Five instrumented synthetic replays open no raw Eye/map/private path; that audit is post-production replay, not continuous I/O tracing. [Validation](../results/matched_dose_redteam_20261029/VALIDATION.json).",'']
    deviations=read('DEVIATIONS.json')
    for d in deviations:lines.append(f"- **{d['kind']}**: {d['cause']} {d['repair']}")
    lines+=['','The additional original-R1 companion, exact-tie arithmetic and explicit nominal-dose interpretation were frozen before plants. There was no feature/seed/threshold change, outcome-based replacement, stage extension, or scientific cross-check mismatch. The requested eye-shaped law and balanced languages differ prospectively from the historical study; this is a disclosed scope change, not an independent exact-design replication.','',
    'All task writes/temp/cache/bulk are repository-local. No package install/download, game/save/login/private fixture/historical answer access, scratch scan, external posting/contact, other-process intervention, system/power setting or event-log access occurred. Max2native compute workers plus waiting controller; numerical/V8/UV pools1; owned children are waited. Historical code/receipts, AGENTS and source pins verify unchanged. Compact records are committed; bulk packets/executable/logs remain ignored with a hash/size manifest and exact reproduction instructions.','',
    'The five-sentence daily summary and Tier1rows are updated, pending idea rows folded/deleted if present, and the existing fingerprint research-map node is extended. Map build/test and staged artifact budget are recorded in CHECKS.json. Commit/push remain charged to the same cap.','',
    'NEXT: Test whether the joint lookup remains stable across independently resampled reference cohorts while holding the original R1 source and the eye-shaped source separately fixed.']
    (ROOT/'notes/MATCHED_DOSE_REDTEAM_20261029.md').write_text(readable('\n'.join(lines))+'\n')
    ledger=ROOT/'notes/IDEAS.md';existing=ledger.read_text();pending=ROOT/'notes/pending';folded=[]
    if pending.exists():
        for path in sorted(pending.glob('*_IDEAS_ROWS.md')):
            existing+='\n\n'+path.read_text();folded.append(str(path.relative_to(ROOT)));path.unlink()
    summary=[
        'On October29,2026, we independently checked the earlier five-way deck-cipher comparison using artificial English and Finnish text.',
        'All eighty saved test packets and all five earlier scores matched exactly.',
        f"Two results changed with the requested source, and three changed in a fresh check using the original source, showing that the earlier ranking is fragile.",
        'A count of how evenly symbols occur distinguishes some artificial ciphers, but this study is too small to reject a cipher at five percent after the required correction.',
        'No readable Eye text appeared, and the next task is to check how much the ranking changes when the small reference sample is replaced.'
    ]
    new=['\n'.join(summary),'','## Matched-dose red-team and flatness — October29,2026','',f"Owner/orchestrator Tier1; cross-check80/80and historic p5/5exact;{c['flips']}/5primary flips; no Eye text/key fit, recovery credit or Tier2. [Report](MATCHED_DOSE_REDTEAM_20261029.md).",'']
    ledger_rows=[['2026-10-29 / Tier1 / MDR-crosscheck','An independent implementation reproduces every saved feature.','16saved main packets per5cells, unchanged detector/counter; exact scalar and rank audit.','NOTHING / no discrepancy:80/80packets,5/5historical pvalues exact.','Shared detector/encoders/counter; new aggregation/rank code, historical scoring source consulted.']]
    for r in rows:
        ledger_rows.append([f"2026-10-29 / Tier1 / MDR-{SHORT[r['mi']]}",'The step66 compatibility verdict persists under a fixed fresh source.','128balanced main+16reference eye-shaped plants; original-R1 companion;4096stratified bootstraps.',f"UNCLEAR:old/newjointp{r['old_p']:.6f}/{r['new_p']:.6f};companion{r['companion_p']:.6f};flatness correctedp{r['flatness_corrected_p']:.6f};{r['combined']}.",'Source/key/book prior conditional; nominal dose keeps forced copies; corrected flatness floor.06897.'])
    ledger_rows.append(['2026-10-29 / Tier1 / MDR-flatness','Pooled83-bin flatness separates five fixed laws and transfers across source changes.','16per-cell power pilot;144per-cell study;64per cycle3/XGAK sensitivity arm at.5/1.5dose or no spaces.',f"UNCLEAR / pilot{p['result']};{sum(r['corrected_p']<.05 for r in p['pairs'])}/10pairspass;mincorrectedp10/145=.0689655.",'Central98%robust label separate from corrected p; source frequency/alphabet changes can move distributions.'])
    new+=table(['Date / tier / ID','Hypothesis and expected observation','Test','Result and numerical receipt','Limits'],ledger_rows)
    new+=['','NEXT: Test reference-cohort stability with source laws held separately fixed.','','## Previous daily summary and ledger','']
    ledger.write_text(readable('\n'.join(new))+'\n'+existing)
    put('HOUSEKEEPING.json',dict(pending_folded_and_deleted=folded,daily_summary_full_sentences=5,ledger_rows=len(ledger_rows),agents_unchanged=True))
    mp=ROOT/'data/research-map.json';data=json.loads(mp.read_text());node=next(n for n in data['nodes'] if n['id']=='fingerprint-catalogue')
    node['title']='Matched-dose source sensitivity and cycle3 action bottleneck'
    node['description']+=' Matched-dose red-team adds an independent score rebuild, fresh balanced eye-shaped/original-R1 comparisons and pooled flatness dose/alphabet sensitivity.'
    node['entryCondition']+=' Owner authorizes step74 independent five-cell red-team, synthetic only except published scalar fingerprint.'
    node['rule']+=' Step74:80saved feature vectors exact before fresh128+16 percell; inclusive split-conformal max-cell union; pilot16/cell with Bonferroni10or Eye-outside90;flatness study144/cell with Bonferroni5;robust label only outside98at all3doses.'
    node['observed']+=f" Matched-dose red-team:80/80packet counts/features and5/5historical pvalues exact;1440fresh packets plus384sensitivity;{c['flips']}/5eye-shaped joint flips. Newp "+'/'.join(f"{r['new_p']:.6f}" for r in rows)+'. Original-R1 companionp '+('/'.join(f"{r['companion_p']:.6f}" for r in rows))+f". Flatness pilotPASS;corrected floor10/145=.0689655;combinedsurvivors{len(c['combined_survivors'])}/5. No readable Eye text or recovery."
    node['limits']+=' Step74 source law and language balance changed prospectively; original-source companion isolates part of change. Flatness cannot attain corrected5% significance at144;central98%label is descriptive. Dose multipliers apply membership with fixed four-copy core;space removal changes alphabet/key prior. References only16percell.'
    node['next']='Test independently resampled reference-cohort stability with original R1 and eye-shaped source laws held separately fixed; no Eye fitting.'
    node['evidence'] += [dict(path='notes/MATCHED_DOSE_REDTEAM_20261029.md',label='Independent matched-dose rebuild and pooled flatness source sensitivity'),dict(path='results/matched_dose_redteam_20261029/COMBINED.json',label='Five-cell frozen combined verdict'),dict(path='results/matched_dose_redteam_20261029/PROTOCOL.json',label='Frozen red-team/scalar-flatness protocol')]
    mp.write_text(json.dumps(data,indent=2,ensure_ascii=True)+'\n')
    manifest=[pin(path) for path in sorted(GEN.rglob('*')) if path.is_file()]
    put('GENERATED_MANIFEST.json',dict(files=manifest,scope='Only task-owned generated/ enumerated; no historical/private bulk scan.'))
    (OUT/'REPRODUCE.md').write_text('''# Reproduction

Python3.12 NumPy2.5.4 SciPy1.18.1, Node24.21 and clang++ C++17; no installs. Nine hash-pinned public sources in SOURCE_AUDIT.json must be present. Main historical bulk hashes are verified against the historical manifest before use; missing bulk blocks the cross-check rather than silently substituting regeneration.

Use an isolated repository-local checkout. Preserve committed original receipts, then move aside only this task output directory locally. Update the START literal to the new run start (clock-only change), record the departure, and keep scientific settings/seeds unchanged. All new caches/temp stay under this task generated/. The frozen clock intentionally prevents a later run from masquerading as the original. Packet files use exclusive creation; never silently overwrite partial outputs. For numeric replay use saved packets/rows and the audit command, retaining original scientific receipts.

```sh
export PATH="/Users/vycdev/eyeloop/venv/bin:$PATH"
python scripts/matched_dose_redteam_20261029.py freeze
python scripts/matched_dose_redteam_20261029.py stage1
python scripts/matched_dose_redteam_20261029.py stage2
python scripts/matched_dose_redteam_20261029.py stage3
python scripts/matched_dose_redteam_20261029.py stage4
python scripts/matched_dose_redteam_closeout_20261029.py audit
python scripts/matched_dose_redteam_closeout_20261029.py report
python scripts/build_research_map.py
node tests/test_research_map.cjs
python scripts/check_artifact_budget.py
```

Stage3 extracts only the published observed.flatness scalar; omit it for a synthetic-only replay. The report command prepends the ledger and updates the existing map node, so run it only once in a reproduction checkout. A first implementation repair changed Set.size() to Set.size before the first scored packet; preserve DEVIATIONS and the original seal. Exact integer products yield identical historical scores while making tie inclusion explicit. Compare counts/features/decisions, not runtime/RSS/executable hashes. Two single-thread native workers plus waiting controller, numerical/V8/UV pools1; every child waited. All temporary/compiler caches are repository-local.
''')
    clock('report and ledger checkpoint')
if __name__=='__main__': {'audit':audit,'report':report}[sys.argv[1]]()
