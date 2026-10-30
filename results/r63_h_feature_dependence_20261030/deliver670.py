from base670 import *
import numpy as np,platform,sys

def fmt(v):return 'undefined' if v is None else str(v) if isinstance(v,(int,str)) else f'{v:.6g}'
def band(v):return '['+fmt(v['q025'])+', '+fmt(v['q975'])+']'

def run():
 clock('delivery_before');assert load(D/'VALIDATION.json')['status']=='PASS'
 z={s:load(D/('MATRICES_'+s.upper()+'.json'))['arms'] for s in SCOPES};b={s:load(D/('BOOTSTRAP_'+s.upper()+'.json'))['arms'] for s in SCOPES}
 lines=['|Scope|Arm|Overall / corner N|Complete corner N|Active / rank|Corner PR|Conditional PR95 for point active set|Undefined PR draws|','|---|---|---:|---:|---|---:|---|---:|'];strong=[];mass=[]
 pairs=['# Overall and own-corner dependence beside each other','','All rows are descriptive, and maxima are selected summaries. No independent-test or multiplicity interpretation. Pair denominators use only that pair; complete-case spectra use the common cohort.','']
 for s in SCOPES:
  for a in ARMS:
   q=z[s][a];c=q['corner'];sp=c['spectrum'];bs=b[s][a]['corner'];same=[v for v in bs['spectra_by_active_set'] if v['active']==sp['active'] and v['status']==sp['status']];ci=band(same[0]['participation_ratio']) if same else 'no matching active set';lines.append('|'+ '|'.join(map(fmt,[s,a,str(q['overall']['n'])+' / '+str(c['n']),sp['n'],str(sp['available_features'])+' / '+str(sp['rank']),sp['participation_ratio'],ci,bs['undefined_PR']]))+'|')
   candidates=[]
   for i in range(16):
    for j in range(i+1,16):
     r=c['pairwise_rho'][i][j]
     if r is not None:candidates.append((abs(r),i,j,r))
   candidates.sort(key=lambda x:(-x[0],x[1],x[2]));top=[]
   for _,i,j,r in candidates[:5]:top.append(dict(features=[H[i],H[j]],rho=r,N=c['pairwise_N'][i][j],overall_rho=q['overall']['pairwise_rho'][i][j],overall_N=q['overall']['pairwise_N'][i][j],conditional95=bs['pairwise95'][i][j]))
   strong.append(dict(scope=s,arm=a,corner_N=c['n'],strongest=top))
   for subset in SUBSETS:
    u=q[subset];mass.append(dict(scope=s,arm=a,subset=subset,n=u['n'],complete_N=u['spectrum']['n'],null={f:v['null'] for f,v in u['features'].items() if v['null']},infinite={f:v['infinite'] for f,v in u['features'].items() if v['infinite']},constant=[f for f,v in u['features'].items() if v['status']=='CONSTANT'],absent=[f for f,v in u['features'].items() if v['status']=='ABSENT'],too_small=[f for f,v in u['features'].items() if v['status']=='TOO_SMALL_N']))
   pairs.extend([f'## {s} {a}','','|Pair|Overall rho / N|Own-corner rho / N|Corner rho95|Corner minus overall rho /95|Undefined corner draws|','|---|---|---|---|---|---:|'])
   for i in range(16):
    for j in range(i+1,16):
     ov=q['overall']['pairwise_rho'][i][j];cr=c['pairwise_rho'][i][j];delta=q['corner_minus_overall_rho'][i][j];cc=b[s][a]['corner'];pairs.append('|'+ '|'.join([H[i]+' × '+H[j],fmt(ov)+' / '+str(q['overall']['pairwise_N'][i][j]),fmt(cr)+' / '+str(c['pairwise_N'][i][j]),band(cc['pairwise95'][i][j]),fmt(delta)+' / '+band(cc['corner_minus_overall95'][i][j]),str(cc['pairwise95'][i][j]['undefined'])])+'|')
   pairs.append('')
 (D/'PAIRS.md').write_text('\n'.join(pairs).rstrip()+'\n');(D/'SPECTRA.md').write_text('\n'.join(lines)+'\n');save('STRONGEST.json',strong);save('MASSES.json',mass)
 # Full feature masses and tie summaries are in the matrix JSON; put a readable list beside them.
 mm=['|Scope|Arm|Subset|N / common N|Null counts|Infinity counts|Constants / absent / too small|','|---|---|---|---|---|---|---|']
 for u in mass:mm.append('|'+ '|'.join([u['scope'],u['arm'],u['subset'],str(u['n'])+' / '+str(u['complete_N']),canonical(u['null']),canonical(u['infinite']),canonical([u['constant'],u['absent'],u['too_small']])])+'|')
 (D/'MASSES.md').write_text('\n'.join(mm)+'\n')
 first=strong[0]['strongest'][0];undefined=sum(x['null'].get('first_event_H',0) for x in mass if x['scope']=='all' and x['subset']=='overall');corner_inf={a:z['all'][a]['corner']['features']['first_event_H']['infinite'] for a in ARMS};allcommon=sum(z['all'][a]['overall']['spectrum']['n'] for a in ARMS);book_ids=sorted(load(D/'CENSUS_RECOUNT.json')['book_counts']['R_6_3'])
 rep=f'''# R_6_3 H feature dependence — step670, lane5

**Descriptive dependence census complete. No readable unknown text appeared or was sought.** Synthetic data only: no Eye arrays, unknown-key fit, depth recomputation, family test, weights, card revision or recovery-gate credit.

Start **{P['start_utc']}**; three-hour cap with20minutes reserved for delivery; UTC elapsed is charged as awake on the owner-described never-sleeping Mac. One numerical worker/thread, absolute `/Users/vycdev/eyeloop/venv/bin/python`, owned Node workers run serially. All generated data, factory mirrors, caches and temporary files stay under this task's ignored `generated/`.

## Authenticated scope and exposure

The completed step644 manifest/checkpoint authenticates **16,384 carriers**, **12,288 jobs**, **4,096 source blocks**: R_6_3, its protected-block null and K0 each4096; LF4_TC6, QT_TC6_3, R_4_3 and R_8_0 each1024. Every arm is half English/half Finnish, with original source pairings and unequal selected-arm allocations preserved. All available arms in a trial share source text; they are never pooled as independent samples. [Authentication](../results/r63_h_feature_dependence_20261030/AUTHENTICATION.json), [protocol](../results/r63_h_feature_dependence_20261030/protocol670.json), [selection](../results/r63_h_feature_dependence_20261030/SELECTION.json).

An initial overly broad read of the completed644 report exposed its published placement section. That exposure is recorded; placements supply no analysis input or decision here. No Eye arrays or subsequent/running-step outputs were read. This is an exposed descriptive census, with no retroactive freshness claim.

Exact H order: `flatness,b,bc,T_b,T_bc,EW_raw,EW_b,EW_bc,C6,F_early,F_late,slope,E8,P8,first_event_H,rise`. Own direct-count and dense-array implementations reconstruct every H value and raw lag/first/risk/opportunity array. Own J5/C5 are recomputed from maps, structural floors and raw returns: five floors, S2 in45..95, occupancy1..4≤6/144 and5..8≥8/144. Each arm keeps its own corners, rather than a paired intersection.

## Dependence and common-cohort spectra

Pairwise-complete Spearman uses tied midranks, with positive infinity retained as one highest tied category. JSON null is missing, never zero. Every coefficient has its pair N, status, excluded-null count and ordered left/right/both infinity masses. Feature status distinguishes no defined observations (ABSENT), one defined observation (TOO_SMALL_N), and multiple defined observations all equal (CONSTANT). Pairwise-complete matrices can be non-PSD; they are never projected or given a spectral dimension. [Full matrices](../results/r63_h_feature_dependence_20261030/MATRICES.md), [overall/corner comparisons and conditional intervals](../results/r63_h_feature_dependence_20261030/PAIRS.md), and three `MATRICES_*.json` files contain every coordinate and denominator.

Common-defined cohorts require all sixteen H values to be defined, retaining infinity. Only explicitly named constant columns are removed for the active PSD rank Gram matrix. Full eigenvalues, active labels, common N, tolerance `max(N,d) × eps × largest_eigenvalue`, numerical rank and participation ratio `(trace C)^2 / trace(C^2)` are saved. Small roundoff eigenvalues remain visible. This participation ratio is a **descriptive spectral dimension**; it is not a count of independent tests, an entropy estimate, multiplicity correction, or key bits. No small correlation is interpreted as independence.

{chr(10).join(lines)}

The strongest R_6_3 corner pair is **{first['features'][0]} / {first['features'][1]}**, rho={first['rho']:.9g}, N={first['N']}, versus overall rho={first['overall_rho']:.9g}, N={first['overall_N']}; its conditional95% bootstrap interval is {band(first['conditional95'])}. [Five strongest pairs in every arm/language](../results/r63_h_feature_dependence_20261030/STRONGEST.json) are selected descriptive summaries, not tests. Complete/undefined and infinity masses, constants and ties remain visible in [masses](../results/r63_h_feature_dependence_20261030/MASSES.md) and the JSON. First-event-H corner infinities by arm are `{canonical(corner_inf)}`. Overall common-defined rows sum to{allcommon} across arm cohorts; this sum is not an independent sample size.

## Why dependence is expected

F_early=c1/S2, F_late=c4/S2 and E8=(c1+c2)/S2 share a denominator. With the frozen equal first-two-bin opportunities, finite rise=c2/c1, hence E8=F_early×(1+rise) whenever c1>0. The c1=0 cases produce ordered infinities or undefined ratios under the frozen rules, not zeros. First-event-H shares events with these counts but uses at-risk pair denominators. Flatness and its opening/block-cut versions reuse overlapping histograms; EW variants rank those same histograms. C6 is the cross-message part of pooled body concentration, and T_b/T_bc reuse overlapping adjacent-pair counts. These relationships do not imply sixteen independent checks.

Corner selection bounds c1 and c2, restricts S2, and already partly constrains E8 and rise. It truncates their joint distribution and creates ties, so conditioning may raise, lower or reverse correlations. Overall matrices and paired corner-minus-overall bootstrap differences expose that effect without modifying the card or constructing a replacement composite score.

## Conditional uncertainty

**2,000 whole-source-block bootstrap draws**, seed67020261030, resample within fixed language/book/available-arm-pattern strata. Every available arm travels together; the additional availability conditioning preserves each arm's true unequal allocation and book/language N. Own corners, multiplicities, tied ranks, pair denominators, common-case cohorts, constants and spectra are recomputed in every draw. All undefined draws are kept. PR/eigenvalue intervals are partitioned by exact active-column label set and status, so changing dimensions are never averaged together. The three compact `BOOTSTRAP_*.json` files retain all pair intervals, undefined masses, common-N distributions, dimension/rank frequencies and null/infinity distributions. Tiny corner strata, especially language-specific null corners, yield limited conditional uncertainty statements.

Books (IDs `{','.join(book_ids)}`), English/Finnish source law, selected arms and corner rule are fixed. These intervals describe resampling under that conditional design; they do not generalize to arbitrary books, all cipher families or new independent source laws. No bootstrap matrix is reused to place the Eye.

## Controls and validation

Hand/exact controls cover monotone/reverse ranks±1, duplicate rank-one and orthogonal tied columns, constants, infinities, nulls, a genuinely non-PSD pairwise-complete example, rank-deficient common matrices and all empty/no-corner/undefined/FAIL/runtime branches. Actual production rank/matrix/spectrum/bootstrap and serialized JSON/Markdown consumers reject tie-as-unique, null-as-zero, row misalignment and feature/arm swaps. Planned-size duplicate-versus-orthogonal instruments include all16,384 rows, unequal arm allocation, own corners, full2,000-draw bootstrap and independent reconstruction. An additional cohort-shaped instrument changes an overall rho0 to corner rho1. No failed harness expectation is hidden; any documented repair and the preliminary runtime optimization are in [preflight history](../results/r63_h_feature_dependence_20261030/PREFLIGHT_HISTORY.json). No unresolved failure is accepted.

The balanced pilot spans sixteen distinct source blocks, eight English/eight Finnish, all nine books and all seven arms. It remains in the census. Release follows sensitivity PASS and the measured doubled remaining-work forecast plus reserve fitting90minutes and the cap. [Release](../results/r63_h_feature_dependence_20261030/RELEASE.json).

Every carrier receives the second independent H/raw-array recount and archived-row comparison after own rows are saved. **Sixteen distinct balanced complete source blocks**,112carriers, receive shared canonical and independent literal rediscovery, iterative graph/floor/H recount, physical encode/decode on every original and constraints on every available null. These completed pilot audits serve the final census, with input pins and exact pilot-row equality checked. **Eight distinct complete blocks**,four English/four Finnish, truly regenerate56full packets from original seeds in initially empty owned storage; full packet objects and own rows agree. A separate expanded-observation/SciPy/SVD consumer checks all42primary matrices, pair Ns, spectra, statuses and serialized reports. It reconstructs all2,000bootstrap draws; all saved draws and regenerated seed weights then rebuild JSON/Markdown canonically. There is no third numerical rank run. Disagreement overrides completion. [Validation](../results/r63_h_feature_dependence_20261030/VALIDATION.json).

The source/key/null factory and canonical detector are shared; own H, missingness, ranks, correlations and spectral reducers are separate. Factory source generation suppresses an unused legacy measurement field; full packets still compare exactly. Nulls use2048feasibility-conditioned transpositions plus histogram-conditioned residual shuffle: mixing is not certified, and they are not claimed legal encryptions under parent keys. Step644's original slow audit covered the first16**carrier objects**, spanning three source trials, not sixteen distinct source blocks; its broader physical check covered all758 R_6_3 corners plus a few other originals and all4096null constraints. This task's sixteen-source-block audit is separately identified.

[Reproduction commands](../results/r63_h_feature_dependence_20261030/REPRODUCE.md), [generated sizes/hashes](../results/r63_h_feature_dependence_20261030/GENERATED_MANIFEST.json) and [UTC checkpoints](../results/r63_h_feature_dependence_20261030/CLOCK.jsonl). No private fixture, game/save/login, external post/contact, installation, unrelated-process intervention or system/power/event-log access occurred. Historical receipts and the98%-plus-proven-equivalence gate are preserved. Shared IDEAS/README/AGENTS/map files are untouched; lane1 receives only this task's pending rows.

NEXT: Audit joint tail co-occurrence of the frozen H coordinates within the same synthetic corners, using source-block conditional summaries without revising the card or placing the Eye.
'''
 (ROOT/'notes/R63_H_FEATURE_DEPENDENCE_20261030.md').write_text(rep)
 pending=f'''# Step670 Tier1 handoff

The sixteen frozen card features show substantial dependence within the authenticated synthetic corners, including shared denominators and corner truncation. No readable unknown text appeared; complete-case spectral dimensions describe this fixed source design and do not count independent tests or change the card.

|Tier|Hypothesis|Expected observation|Test|Result|Numerical line|
|---|---|---|---|---|---|
|1|Frozen H coordinates share information within each arm's own corners.|Correlations and common-case rank spectra change under corner conditioning.|Authenticated16384-carrier census, exact H order,42cohorts,2000paired source-block bootstrap draws, own two-route H and independent rank/matrix consumers.|NOTHING for readable plaintext; descriptive dependence measured, no family test or gate credit.|R6 corner strongest {first['features'][0]}/{first['features'][1]} rho={first['rho']:.9g}, N={first['N']}; full sizes/PR/undefined masses in [report](../R63_H_FEATURE_DEPENDENCE_20261030.md).16384secondrecounts,112literalcarriers/16balancedblocks,56seedpackets/8blocks; no weights or card revision.|

NEXT: Audit joint tail co-occurrence of the frozen H coordinates within the same synthetic corners, using source-block conditional summaries without revising the card or placing the Eye.
'''
 (ROOT/'notes/pending/step670_IDEAS_ROWS.md').write_text(pending)
 save('ENVIRONMENT.json',dict(python=sys.version,numpy=np.__version__,platform=platform.platform(),nice=os.getpriority(os.PRIO_PROCESS,0),threads={k:os.environ[k] for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE')}))
 clock('delivery_report_checkpoint')
 # Manifest is written last after every generated log has been closed by the caller.
 files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()];save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(x['bytes'] for x in files),all_logs_closed=True))
if __name__=='__main__':run()
