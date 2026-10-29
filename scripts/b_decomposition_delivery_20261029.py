"""Compact post-analysis receipts, report and lane1 shared-ledger integration."""
import sys
sys.dont_write_bytecode=True
import b_decomposition_20261029 as B
import json

NEXT='Test which fixed source-copy and opening-tree ablations change cross-message label covariance in fresh m8/full/S01 packets, using synthetic data only.'
def fmt(x):return f'{x:.9g}'
def interval(d):return '['+', '.join(fmt(x) for x in d['central95'])+']'
def deliver():
    B.verify();B.clock('Stage5 ledger and documentation before')
    p=B.read('PROTOCOL.json');pilot=B.read('PILOT.json');main=B.read('COHORTS.json');eye=B.read('EYE_COMPONENTS.json');val=B.read('VALIDATION.json');fix=B.read('ALLOCATION_CORRECTION.json')
    # Secondary summaries use synthetic packets only. No failed Eye component.
    rows=B.load(B.GEN/'pilot_packets.jsonl')
    gini={law:B.dist([r['values']['C2_gini'] for r in rows if r['id']==law]) for law in ['m8','full','S01']}
    B.save('SECONDARY.json',dict(C2_pilot_gini=gini,Eye_C2='NOT_COMPUTED: failed pilot gate',warning='C2 Gini is ancillary; no separate test or selection.'))
    # Authenticate exact transitive synthetic IO names; no broad result discovery.
    files=set()
    for name in ['pilot_packets.jsonl.IO.json','main_packets.jsonl.IO.json','allocation_completion_packets.jsonl.IO.json','replay_packets.jsonl.IO.json']:
        files.update(json.loads((B.GEN/name).read_text())['files'])
    owned=str(B.GEN.relative_to(B.ROOT))+'/'
    external=[B.pin(x) for x in sorted(files) if not x.startswith(owned)]
    B.save('PROVENANCE.json',dict(frozen_pins=len(p['pins']),actual_synthetic_read_pins=external,scope='Exact names from owned worker IO receipts only; no raw Eye file hash or second read. Imported historical modules may contain unused functions; no historical CLI/counter/detector called.',
      cross_clone_reads=[x for x in p['pins'] if x['path'].startswith(str(B.LANE2))],saved_step82_inputs=B.read('ORACLES.json')['authenticated_inputs'],sampler_diff_pin=next(x for x in p['pins'] if x['path'].endswith('SAMPLER.diff'))))
    pending=[];blocks=[]
    for f in sorted((B.ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        content=f.read_text();pending.append(dict(**B.pin(f),table_rows=sum(line.startswith('|') and not line.startswith('| ---') for line in content.splitlines())-1))
        content=content.replace('../../results/','../results/').replace('(../SPARSE_ACTION_SOLVER_20261029.md)','(SPARSE_ACTION_SOLVER_20261029.md)')
        blocks.append(content)
    B.save('HOUSEKEEPING.json',dict(folded=pending,folded_rows=sum(x['table_rows'] for x in pending),required_step84=any('step84_' in x['path'] for x in pending),required_step92=any('step92_' in x['path'] for x in pending),origin_base='4bd7bb93',owner='lane1',AGENTS_unchanged=True))
    report=f'''# Why b? Opening-removed unevenness — October 29, 2026

No readable Eye text appeared. The frozen reading is **SLOW-MIXING SIGNATURE**, through **C6, cross-message label-count covariance**. Eye C6 is {fmt(eye['components']['C6']['Eye'])}, inside m8 and above both full and S01 central 95% intervals. C5 (early minus late unevenness) is inside all three. This is a conditional descriptive signature, not cipher identification, a new independent structure discovery, SIGNAL, Tier 2 promotion or recovery-gate credit.

## Frozen scope and definitions

Owner/orchestrator step93, lane1. Start **{p['start_utc']}**; hard cap10,800 measured awake seconds including delivery. Charge the greater of elapsed UTC and monotonic time plus setup on the owner-declared never-sleep Mac. The [clock](../results/b_decomposition_20261029/CLOCK.jsonl) checks before and after each computational stage, including correction and closeout. No subagents were used; one numerical-thread Python controller plus one single-thread Node child at a time, all children awaited.

[PROTOCOL.json](../results/b_decomposition_20261029/PROTOCOL.json) sealed at **{p['frozen_utc']}**, SHA-256 **`{(B.OUT/'PROTOCOL.sha256').read_text().strip()}`**, before any new plant. All six component definitions, directions, namespaces, models, allocation, gate, ranks, regression and interpretation were frozen. No component was added after Eye access.

Bodies are zero-based c1, of lengths98,102,117,101,136,123,118,119,113. Remove positions t<24,24,24,5,9,5,20,20,20 respectively: **876 positions remain, including each first fork position**. This symmetric mask is not detector cuts. With counts c_a and N=876, b=(83∑c_a²−N²)/N, the unchanged card-v2 Pearson statistic.

| Component | Frozen primary scalar |
| --- | --- |
| C1 | ∑message uniform83 X² − pooled b; row expectations n_i/83. |
| C2 | Fraction of b carried by the eight largest per-label Pearson contributions; Gini of those83 contributions is ancillary within the same component. |
| C3 | Same-label pair counts at within-unprotected-body lags2..8 divided by counts at9..40; no lag1 and no smoothing. |
| C4 | X²(mask)/n_mask − X²(other)/n_other, with each subset compared to uniform83. |
| C5 | X²(early)/n_early − X²(late)/n_late; early is the first floor(n_i/2) of every retained body, late the remainder. |
| C6 | (83/N)2∑i<j,a(c_ia−n_i/83)(c_ja−n_j/83), the exact signed cross-message term in b. |

C4 always uses the fixed Eye passage-only position union from EYE_REPEAT_MAP, intersected with the876 retained positions, even on plants. The codecs expose source-copy events, not a ciphertext-repeat mask; source events were not substituted for that mask. This is a positional diagnostic and cannot identify the causal contribution of actual copied text. C6 was justified before planting by the exact identity b=(83/N)∑i,a(c_ia−n_i/83)²+C6; its relationship to b is mathematical and is not independent confirming evidence. C1 and C6 are related, and the six tests are not assumed independent.

Unchanged step76 totalEye(trial,.6), its SAMPLER.diff, nine books, step82 deckCodec/m8/full key factories and the exact step89 S01 codec are hash-pinned. The S01 module matches the lane2 copy byte-for-byte. Cross-clone reads were read-only; [provenance](../results/b_decomposition_20261029/PROVENANCE.json) lists exact paths, sizes and hashes. No missing ignored input needed regeneration, network download or installation. No m16/m24/m32 cohort, closure counting, or modification of another lane's owned results occurred.

## Stage1 oracles

**PASS8/8**, four saved step82 m8 and four full packets: every recomputed b equals its stored unrounded value exactly. Their whole packet and scalar files authenticate against the committed manifest (8,940,159 and270,607 bytes). The saved card-input Eye packet is ignored rather than committed, so its definition audit was explicitly deferred to the sole Stage4 computation. [Oracles](../results/b_decomposition_20261029/ORACLES.json).

## Stage2 binding pilot

64 per law,32EN/32FI, all9books, namespace93,000,000. No replacement, source conditioning or tuning. Two-sided asymptotic Mann–Whitney with continuity/tie correction, Holm across all6 primary scalars, adjusted p<.01. A component must also have the same nonzero raw median direction as b between m8 and full; no sign flipping using correlations. Pilot b medians: m8 {fmt(pilot['b']['m8']['median'])}, full {fmt(pilot['b']['full']['median'])}, S01 {fmt(pilot['b']['S01']['median'])}. Pearson r pools all192 pilot packets; the receipt also gives m8/full128 r.

| Component | m8 median | full median | S01 median | m8−full | raw p | Holm p | pooled r(b) | Proceeds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
'''
    for k,d in pilot['components'].items():
        report+='| '+' | '.join([k]+[fmt(d['cohorts'][law]['median']) for law in ['m8','full','S01']]+['up' if d['median_direction_m8_minus_full']>0 else 'down',fmt(d['p']),fmt(d['holm_p']),fmt(d['correlation_b_pooled192']),'YES' if d['proceeds'] else 'NO'])+' |\n'
    report+='\nOnly C5 and C6 proceed. C1/C2/C4 also fail direction; C3 has the helpful direction but lacks power. Failure to qualify supplies no Eye component verdict. S01 is descriptive for every row. Pilot C2 ancillary Gini medians (m8/full/S01) are '+', '.join(fmt(gini[law]['median']) for law in ['m8','full','S01'])+'; no Eye C2 or Gini was computed. [Pilot](../results/b_decomposition_20261029/PILOT.json), [ancillary](../results/b_decomposition_20261029/SECONDARY.json).\n'
    report+='''
## Stage3 fresh references and implementation correction

Final main allocation is256m8,256full and128S01, each halfEN/halfFI and all9books, namespace93,100,000, pilot-disjoint; distinct keys within each cohort. Sources are paired where trial IDs overlap. Every final S01 trial belongs to its independently balanced128-trial schedule.

The initial implementation used the first128 trials of balanced256 for S01, yielding42EN/86FI. This contradicted the frozen allocation. **Before any Eye access**, a separate correction driver preserved all original packets and the original computed summary, selected the frozen balanced(base,128) trial IDs, excluded22 surplus FI packets and generated22 missing EN packets. No outcome determined inclusion; m8/full packets and summaries are unchanged. The original frozen script remains byte-identical and the correction is explicit in reproduction. Thus854 distinct fresh packets were generated,832 analyzed, with22 surplus packets retained only for the allocation audit. This is an implementation correction, not a fresh independent replication or an invisible regrade. [Correction](../results/b_decomposition_20261029/ALLOCATION_CORRECTION.json).

Medians average the middle two observations. The central95% endpoints are inclusive ranks7/250 of256, and4/125 of128. Rank-biserial effect is2U/(256²)−1, positive for larger m8. Partial Pearson correlations residualize component and b on intercept, law and eight book indicators; book absorbs language. Gap accounting adds one component to b~law+book and measures reduction in the law coefficient; overlapping fractions must not be added or read causally.

| Component | m8 median [central95%] | full median [central95%] | S01 median [central95%] | rank-biserial | partial r(b) | accounted b gap |
| --- | --- | --- | --- | --- | --- | --- |
'''
    for k,d in main['components'].items():
        report+='| '+' | '.join([k]+[fmt(d['cohorts'][law]['median'])+' '+interval(d['cohorts'][law]) for law in ['m8','full','S01']]+[fmt(d['effect']['rank_biserial']),fmt(d['partial_correlation_with_b']),f"{100*d['gap_accounting']['accounted_fraction']:.4f}%"] )+' |\n'
    report+='\nBaseline book-adjusted m8−full b gap is13.3566281. C5 lowers it to10.9747547 (17.8329% accounted); C6 lowers it to0.198820822 (98.5114%). Their R² increments are0.01756955 and0.71186610. Main m8/full descriptive MW p values are4.24415210e−27 and2.08667046e−23 respectively. These fits describe the synthetic comparison; no Eye fitting is performed. [Cohorts](../results/b_decomposition_20261029/COHORTS.json).\n'
    report+='''
## Stage4 sole Eye computation

One raw read of data/derived/messages.json, c0 removed once. **b=110.9041095890411 exactly**, before any component calculation; the definition stop was not triggered. Only proceeding C5/C6 and the authorized descriptive per-label/per-message b contribution tables were computed. Failed C1–C4 scalars and ancillary Gini were not evaluated on the Eye. Independent NumPy validation used cached arrays within the same stage, without a second raw read.

| Component | Eye | m8 central95% / verdict / two-sided add-one rank | full central95% / verdict / rank | S01 central95% / verdict / rank |
| --- | --- | --- | --- | --- |
'''
    for k,d in eye['components'].items():
        cells=[k,fmt(d['Eye'])]
        for law in ['m8','full','S01']:
            q=d['cohorts'][law];cells.append(interval(q)+' / '+('INSIDE' if q['inside'] else 'OUTSIDE')+' / '+fmt(q['add_one_two_sided']))
        report+='| '+' | '.join(cells)+' |\n'
    report+='''
The inclusive add-one two-sided rank is min(1,2min((1+#≤Eye)/(n+1),(1+#≥Eye)/(n+1))); central95% containment is a separate descriptive rule. C6 has upper counts20/256 m8,3/256 full,2/128 S01; its ranks are42/257,8/257 and6/129. C5 has lower/upper counts46/210,125/131 and70/58. No across-feature significance or population tail guarantee is asserted.

**Pre-declared reading: SLOW-MIXING SIGNATURE**, through C6. No SOURCE/POSITION flag: the Eye lies inside m8 on both proceeding components. It is not NEUTRAL. The useful constraint for future b-passing designs is to allow different messages' label-frequency deviations to reinforce each other; m8's extra early-versus-late imbalance is not required by this Eye comparison. C6 contributes32.5091324 of b110.9041096, leaving78.3949772 in the exact within-message diagonal term. Shared text, opening-tree history and key reuse can all influence C6, so this experiment does not determine which causes the observed reinforcement.

All83 per-label counts/expected counts/Pearson contributions and all9 per-message n/row X²/signed pooled-b attributions are in [EYE_COMPONENTS.json](../results/b_decomposition_20261029/EYE_COMPONENTS.json); these tables are descriptive only, not additional selected components. They are not readable plaintext.

## Validation, preservation and delivery

**PASS**: all832 analyzed packets/854,464 characters supplied-key roundtrip, zero doubles, exact lengths/all36 opening-tree relations; all cohort language/book/key and source-pairing audits pass. The producer also checked the22 allocation-surplus packets, for854 distinct fresh packets/877,058 characters including surplus. Twenty seeded-random analyzed packets received independent short NumPy recomputation of b and all six components (plus ancillary Gini); maximum absolute difference2.77112e−13. A separate pre-Eye20-packet audit differed by at most3.30403e−13. On cached Eye arrays only b/C5/C6 were checked, max5.68434e−14. The16-packet seed replay is byte-identical,56,309 bytes. [Validation](../results/b_decomposition_20261029/VALIDATION.json).

No fitted unknown-key recovery campaign, Eye decryption, readable Eye text, private fixture/historical plaintext-answer access, game/saves/login, package installation, public-source fetch, contact, external research post, other-process intervention, settings/power changes or event-log access occurred. The owner's98%-plus-proven-equivalence recovery gate is preserved and earns zero credit. AGENTS.md and all frozen historical bytes stay unchanged. All task/temp/cache/bulk writes are local; another clone was read-only. Ignored bulk has a committed [size/SHA manifest](../results/b_decomposition_20261029/GENERATED_MANIFEST.json) and exact [reproduction instructions](../results/b_decomposition_20261029/REPRODUCE.md).

Lane1 fetched and fast-forwarded origin/main through4bd7bb93 before ledger integration. Both **step84_IDEAS_ROWS.md (7 rows)** and **step92_IDEAS_ROWS.md (10 rows)** were folded with corrected relative links, then deleted. The existing mixing-strength/action-recovery map node records those results and this decomposition; no new Tier2 node is created. Tests, staged artifact budget and Git delivery are recorded in CHECKS.json/DELIVERY.json and the clock.

## Next ideas

'''+NEXT+' No additional Eye component is proposed or computed here.\n'
    (B.ROOT/'notes/B_DECOMPOSITION_20261029.md').write_text(report)
    ledger='''## Opening-removed unevenness decomposition — October 29, 2026

Owner/orchestrator Tier1, step93/lane1. [Report](B_DECOMPOSITION_20261029.md); [protocol](../results/b_decomposition_20261029/PROTOCOL.json). Six frozen components; synthetic pilot selects C5/C6 before the single Eye computation. No fitted key, readable Eye text, cipher SIGNAL, Tier2 promotion or recovery-gate credit.

| Date / tier / ID | Hypothesis and expected observation | Test | Result and numerical receipt | Limits |
| --- | --- | --- | --- | --- |
| 2026-10-29 / Tier1 / BD-oracles | The b definition reproduces saved controls. | Four step82 m8/four full, full-file authenticated manifests; Eye audit deferred. | NOTHING / PASS8/8 exact unrounded b; Stage4 Eye110.9041095890411 exact. | Stored card input packet ignored, sole raw read only at Stage4. |
| 2026-10-29 / Tier1 / BD-pilot | A small component set can resolve m8/full. | 64 each m8/full/S01,32EN32FI, Holm6 two-sided MW and raw direction. | UNCLEAR / C5 up, raw5.36419e−9/Holm3.21851e−8; C6 up, raw4.39784e−6/Holm2.19892e−5. | C1/C2/C3/C4 fail; no corresponding Eye scalar. [Pilot](../results/b_decomposition_20261029/PILOT.json). |
| 2026-10-29 / Tier1 / BD-C5 | Extra early-minus-late imbalance accompanies m8 b. | Fresh256m8/256full/128S01; inclusive central95 ranks7/250,4/125. | UNCLEAR / medians .0535183/.00541090/−.000450911; effect .550705, partial r .145449,17.8329% regression gap accounted. | Eye .00369007 inside all3; not a required signature. |
| 2026-10-29 / Tier1 / BD-C6 | Cross-message label-count reinforcement explains the b difference. | Exact cross term, same fresh references; within-law/book partial r and OLS gap. | UNCLEAR / medians11.2854/−.937215/1.52626; effect .509232,partial r .925827,98.5114% gap accounted. | Algebraically coupled to b; fractions descriptive, not causal or additive. |
| 2026-10-29 / Tier1 / BD-Eye | A powered component contains Eye under m8 but not full. | Sole read; only b/C5/C6 and descriptive contribution tables; cached NumPy check. | UNCLEAR / SLOW-MIXING SIGNATURE: C6 Eye32.5091 inside m8[−13.9178,44.0685], outside full[−24.3402,22.4658]/S01[−16.1918,27.0137]. Ranks .163424/.0311284/.0465116. | No source/position flag, no cipher identification or new independent structure. [Eye](../results/b_decomposition_20261029/EYE_COMPONENTS.json). |
| 2026-10-29 / Tier1 / BD-allocation | The frozen S01 sample is half EN/half FI. | Audit before Eye; deterministic independently balanced128-trial membership. | NOTHING / corrected42EN86FI to64EN64FI,22 surplus FI preserved and22 missing EN generated; m8/full unchanged. | Original packets/summary/frozen script preserved; no score-based inclusion or hidden regrade. [Correction](../results/b_decomposition_20261029/ALLOCATION_CORRECTION.json). |
| 2026-10-29 / Tier1 / BD-validation | Components and encoders are reproducible. | All packet roundtrips/tree/doubles;20seeded NumPy packet checks plus cached Eye;16packet byte replay. | NOTHING / PASS832 analyzed/854464chars,0doubles; max2.78e−13; replay56309bytes exact. | 854 generated including22 allocation-surplus; only proceeding Eye components checked. [Validation](../results/b_decomposition_20261029/VALIDATION.json). |

NEXT: '''+NEXT+'\n'
    summary='''On October 29, 2026, we split the uneven symbol counts after the shared beginnings into six measures and tested them on artificial messages.
Two measures passed the pilot, but only the agreement of symbol imbalances across different messages distinguished the Eye from full scrambling in the final comparison.
The Eye fit the slowly scrambled examples on that measure, while the early-versus-late difference fit all three tested encoders.
Every analyzed artificial packet decoded correctly, the independent checks passed, and no readable Eye text appeared.
We incorporated the other lanes’ small-solver and joint-card results, and the next task is to test which source features cause the shared symbol imbalances.
'''
    path=B.ROOT/'notes/IDEAS.md';old=path.read_text();path.write_text(summary+'\n'+ledger+'\n## Integrated lane handoffs\n\n'+'\n\n'.join(blocks)+'\n\n## Previous daily summary and ledger\n\n'+old)
    for x in pending:(B.ROOT/x['path']).unlink()
    mp=B.ROOT/'data/research-map.json';data=json.loads(mp.read_text());node=next(n for n in data['nodes'] if n['id']=='fingerprint-catalogue')
    node['description']+=' Step84 tests sparse shared-cycle action recovery on tiny synthetic packets; step92 jointly cards finite swap controls and S2; step93 freezes six b components, gates them on synthetic m8/full separation, then computes only powered C5/C6 once on Eye.'
    node['observed']+=' Step84 sparse gate fails: N13 low dose7/8paired6/8fresh, N17zero; no83scale. Step92 frozen joint fitting set{m16} among m8/m16/m24/m32,256each; m8S2too high, m24/m32b,T_bfail. Step93 oracles8/8; pilot Holm C5=3.2185e-8/C6=2.1989e-5 up; fresh256m8/256full/128S01. Eye C6=32.5091 within m8[-13.9178,44.0685],above full[-24.3402,22.4658]/S01[-16.1918,27.0137]; C5insideall. Frozen slow-mixing signature; C6 regression accounts98.51%synthetic b gap.832analyzed roundtrips,zero doubles,20NumPychecks,16byte replay.'
    node['limits']+=' Step84 no tiny identifiability proof or full-size recovery feasibility. Step92 finite-law/source-conditional compatibility is not cipher identification. Step93 C6 shares the algebra of b; no independent discovery or causal mediation; C1-C4failed gate and were not computed on Eye. S01 allocation prefix bug corrected deterministically before Eye,original22surplus preserved. No readable Eye text,key fit,recovery credit,SIGNAL orTier2.'
    node['next']=NEXT
    for path,label in [('notes/SPARSE_ACTION_SOLVER_20261029.md','Step84 synthetic sparse-action solver, gate stop'),('notes/FINITE_M_CARD_S2_20261029.md','Step92 same-packet finite-swap card and S2'),('notes/B_DECOMPOSITION_20261029.md','Step93 frozen b decomposition and conditional covariance signature'),('results/b_decomposition_20261029/PROTOCOL.json','Step93 pre-plant definitions and decision rules'),('results/b_decomposition_20261029/EYE_COMPONENTS.json','Step93 sole permitted Eye components and descriptive tables')]:
        if not any(x['path']==path for x in node['evidence']):node['evidence'].append(dict(path=path,label=label))
    mp.write_text(json.dumps(data,indent=2,ensure_ascii=True)+'\n')
    B.clock('Stage5 ledger and documentation complete checkpoint')
if __name__=='__main__':deliver()
