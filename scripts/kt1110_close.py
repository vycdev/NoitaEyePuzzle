"""Render the final report and lane1ledger/map from sealed receipts."""
from kt1110_common import *
def main():
    s=read(R/'SWEEP1110.json');p=read(R/'PRICE_FINAL1110.json');fr=read(R/'FREEZE1110.json');mini=read(R/'MINCORE_ATLAS1110.json');rep=read(R/'SEED_REPLAY1110.json');manifest=read(R/'GENERATED_MANIFEST1110.json');folds=read(R/'LEDGER_FOLD1110.json');gate=read(R/'GATE1110.json')
    note=ROOT/'notes/KTIER_20261106.md';base=note.read_text().split('<!-- BEGIN_CLOSEOUT1110 -->')[0]
    paras=base.split('\n');paras[2]='**Control verdict: PASS. No readable Eye text appeared.** The frozen subset gives 953 DEAD, 40 OPEN and zero UNKNOWN member/arm calls. None of the 40 OPEN members passes the parent-null requirement, so no recovery gate or Eye decode sweep is authorized. The higher-order atlas adds 13 certified physical minimal-core types. Full unswept families remain open.';base='\n'.join(paras)
    base=re.sub(r'^The inherited-core supplement.*$', 'The original Stage 1 loop replayed all 30 inherited 1104 records: six Eye and 24 null cores. The later supplement independently replayed all 43 distinct 1107 pair-core types. CORE_REPLAY1110 labels its inherited counter as six Eye records; INHERITED30_CONTROLS1110 clarifies the 30-record total and matches every literal origin set to the committed 1107 table. All original receipts remain preserved. No raw packet was read for these core checks.',base,flags=re.M)
    base=base.replace('Final prices, selected subset, Eye access, audit, gate disposition, replay and delivery are appended below after completion.','The completed prices, frozen subset, Eye verdicts, independent audit, gate disposition and delivery follow below.')
    price_rows='\n'.join(f"|{r['name']}|{r['completed_to']:,}/{r['S']:,}|{r['seconds']:.3f}|{r['forecast_all_arms_and_four_nulls_seconds']/3600:.3f}|" for r in p['rows'])
    sweep_rows='\n'.join(f"|{name}|{q.get('1',0)+q.get('2',0)}|{q.get('3',0)+q.get('4',0)}|{q.get('0',0)}|0|" for name,q in s['by_subfamily'].items())
    null_rows='\n'.join(f"|{i}|{993-q['0']}|{q['0']}|{s['null_agreement'][i]['same_legality_status']}/993|{s['null_agreement'][i]['Eye_OPEN_null_DEAD']}|" for i,q in s['null_tier_counts'].items())
    profiles=[v for v in rep['saturation'] if v['subfamily']=='TOPDECK implementation control']
    profile_rows='\n'.join(f"|{v['K']}|{v['at24']}|{v['at49']}|{v['at82']}|{v['at135']}|{v['first_full']}|" for v in profiles)
    certcounts=collections.Counter(v['packet'] for v in read(G/'sweep/certificate_checks.json'))
    tail=f'''<!-- BEGIN_CLOSEOUT1110 -->

## Completed price and frozen subset

[PRICE_FINAL1110](../results/ktier_1110_20261106/PRICE_FINAL1110.json) is **COMPLETE**. Both broad 1% samples finish, totaling **4,746,574 sampled calls**, plus five named-recipe calls. The disjoint sample takes **4,547.500 seconds**, including its original 1,800.110-second prefix and the exact cached continuation. The first 1,000 continuation calls agree with the frozen baseline in every certificate field. Original prefix bytes, continuation bytes, and combined results are separately preserved. Conservative forecasts retain the slower baseline rate.

|Subfamily|Sample completed / required|Measured seconds|Full forecast hours, both arms and four nulls, with 50% allowance|
|---|---:|---:|---:|
{price_rows}

[PRE_EYE1110](../results/ktier_1110_20261106/PRE_EYE1110.json) checks every stored sample rank and tier total, every baseline pin, the common synthetic price parent, the inherited lane 2 certificate hash, and preservation of the original capped output. It passes before raw access. The continuation ends within the original Stage 2 deadline; the initial price-wall receipt is retained as history rather than silently replaced.

The full k=3 family does not fit 60 minutes. [FREEZE1110](../results/ktier_1110_20261106/FREEZE1110.json), committed and pushed before raw access, selects **993 member/arm calls** with a conservative **2,422.569-second** forecast. The rule uses timing only and systematically spreads catalogue ranks; it includes every selected member of its powered arms and reserves independent-check costs. It selects five named recipes in both arms, 246 shared-endpoint geometries in both arms, and 491 disjoint geometries in the public parity arm. The disjoint U arm remains unpowered and excluded. P is inherited two-action coverage and earns no new k=3 exclusion credit.

[REQUEST_DRAFT_1110_LEGALITY](../results/ktier_1110_20261106/REQUEST_DRAFT_1110_LEGALITY.json) describes unswept remainders. No request is submitted. The optional k=4 activation condition is false, so k=4 has implementation controls only, with zero power, Eye or gate calls.

The synthetic origin-set diagnostic shows how quickly the necessary sets become uninformative. These are model-only TOPDECK control profiles, not new power tests:

|K|Width at clock24|Clock49|Clock82|Clock135|First full83-site set|
|---|---:|---:|---:|---:|---:|
{profile_rows}

Profiles for all power-control geometries are retained in SEED_REPLAY1110. P profiles deliberately use the common unrestricted-action upper bound; they do not claim parity-specific reachability. Saturation explains loss of unary restriction, not physical legality or readability.

## One frozen Eye legality sweep

The adapter performs **one raw legality read** after FREEZE1110 is on origin/main. It authenticates raw and framed hashes, removes the conventional marker exactly as 933/959, and retains the original body clocks. Prior all-nine knowledge, opening geometry, mask, and inherited cores are declared; there is no held-out ninth-message claim. Four strict parent nulls, seeds **1110300000–1110300003**, are generated and sealed before member calls. All four run over the entire selected subset.

|Subfamily / arm|DEAD tierA|DEAD tierB|OPEN|UNKNOWN|
|---|---:|---:|---:|---:|
{sweep_rows}

Totals are **953 DEAD, 40 OPEN, zero UNKNOWN**. Tier A contributes **74 disjoint-pair** and **254 intersection** deaths; tier B contributes **86 propagation** and **539 matching** deaths. All 40 OPEN calls belong to the shared-endpoint U arm. The native Eye pass takes **1.118 seconds**; the independent audits are separate.

The eyes behave broadly like the strict nulls. No Eye-OPEN member rejects at least three of its four matched nulls:

|Parent null|DEAD|OPEN|Same legality status as Eye|Eye-OPEN members killed|
|---|---:|---:|---:|---:|
{null_rows}

There are **3,972 null calls**. Equal survivor counts do not imply identical survivor sets; the member-wise agreement is shown explicitly. The synthetic pilot's family-level power therefore does not supply recovery eligibility for any actual Eye survivor. These comparisons are not significance tests or plaintext evidence.

[SWEEP1110](../results/ktier_1110_20261106/SWEEP1110.json) records the full counts. The separate literal-coordinate checker verifies **1,000 certificates: {certcounts['Eye']} Eye and {sum(v for k,v in certcounts.items() if k!='Eye')} null certificates**. Every OPEN result on every packet is independently checked. All **625 tier-B Eye deaths** also receive explicit independent certificates, including unary Hall subsets and the exact two-action specialization for public parity where applicable. A surviving relaxation is never presented as a physical key.

## Deletion-minimal core atlas

The first-killing pair atlas adds **zero new pair types** beyond the explicit 1104/1107 atlases. Higher-order proof analysis supplies **19 physically deletion-minimal member cores covering 13 distinct observation sets**. Its scope and fixed 32-map witness menu are committed before the witness attempts, after the frozen sweep; it makes no new member selections or Eye legality sweep.

For each single-glyph intersection core, the full intersection of necessary initial-origin sets is empty. For every single deletion in each certified core, an exact single-card dynamic program constructs a legal common letter map, common initial naming, and complete physical source strings. Independent full-deck reencryption verifies the retained facts and violates the omitted fact. The underlying model supplies the background; other Eye observations and source priors are absent from this minimality check. These partial-core witnesses **do not decode the Eye Messages** and receive no recovery credit.

The dynamic program agrees with complete physical naming/source enumeration on 12 reduced controls. All **71 deletion witnesses** replay independently. Three other candidate cores have unproved physical minimality under the bounded witness menu and are excluded from credited counts; their original DEAD certificates remain valid. Higher-order Hall cores are not claimed exhaustively minimized. The 13 types are newly recorded compared with the explicit older pair atlases, not independent new ciphertext features or a Tier 2 signal.

Receipts: [MINCORE_FREEZE1110](../results/ktier_1110_20261106/MINCORE_FREEZE1110.json), [MINCORE_ATLAS1110](../results/ktier_1110_20261106/MINCORE_ATLAS1110.json), and the pinned ignored complete atlas. The supplemental proof analysis changes no frozen Eye or null verdict.

## Gate and decode disposition

[GATE1110](../results/ktier_1110_20261106/GATE1110.json) is **{gate['status']}**. There are **zero eligible members**, so no census price call, fresh four-case recovery gate, SELECTOR1076 invocation, or Eye decode sweep runs. This is a completed conditional branch, not a missing implementation or a failed recovery gate. No readable Eye text appears.

The owner rule remains at least 98% correct characters plus certified residual ciphertext equivalence in at least three of four fresh frozen cases, exact reencryption of every message, and readable-free matched nulls; unique plaintext requires exact recovery. Nothing here earns that gate credit. The legality remainder draft is retained, and no long-job queue or external request is submitted.

## Replay, engineering and delivery

[SEED_REPLAY1110](../results/ktier_1110_20261106/SEED_REPLAY1110.json) reproduces **40 full-size plants / 41,080 characters**, 36 reduced packets, **60 strict-null packets and complete rejection histories**, every price-sample position, and all 71 physical deletion witnesses. [RECOUNT1110](../results/ktier_1110_20261106/RECOUNT1110.json) verifies the 993 unique member/arm identifiers and totals. [GENERATED_MANIFEST1110](../results/ktier_1110_20261106/GENERATED_MANIFEST1110.json) binds all {manifest['file_count']} owned ignored files and exact historical commands, dependencies, seeds, replay cautions, and a timestamp-independent verification command:

`/Users/vycdev/eyeloop/venv/bin/python -B scripts/kt1110_verify.py`

The first closeout assertion compared JSON-decoded lists with in-memory tuples in the null certificate's interval list. Ciphertexts and serialized certificate bytes were identical, including SHA256. The repaired harness compares exact serialized bytes for all 60 nulls. The original helper snapshot and failure explanation are preserved in [ENGINEERING1110](../results/ktier_1110_20261106/ENGINEERING1110.json). No case was redrawn, regraded, or retuned. The Stage 0 hash transcription and six-versus-30 record-label clarification are separately documented above. Initial discovery used filename-only step/name globs; protected content was not opened, and all freshness content reads passed the asserted structural allowlist.

[LEDGER_FOLD1110](../results/ktier_1110_20261106/LEDGER_FOLD1110.json) folds {len(folds['rows'])} terminal pending payloads, including 1105 and 1109 only after their final close commits. A stage-5 report followed by terminal final validation also qualifies; running payloads remain deferred. The shared ledger and its five-sentence daily summary are updated, and the existing deck-shuffle map node is updated. Map build, map tests, standalone archive verification, staged whitespace, and artifact-budget results are recorded in FINAL_VALIDATION1110 before commit and push.

Only one worker is used. Own helpers finish before delivery. All task/temp/cache writes stay in this repository; there is no install, private-fixture or scratch access, game/Steam/save/login access, contact/external post, unrelated-process intervention, system/power setting change or power/event-log access. Historical/frozen sources and receipts are preserved, and other-clone use is read-only. AGENTS.md is unchanged.

These exact negatives apply to the selected geometries and framing. Unswept members, unpowered disjoint U models, k=4, non-arithmetic banks, other base permutations and other framings remain open. No full physical-key witness is claimed for the 40 OPEN relaxations.

NEXT: Qualify an exact single-card legality solver with one shared letter-to-action map across resets, using fresh three-action plants and strict nulls.
'''
    note.write_text(base.rstrip()+'\n\n'+tail)
    summary='''<!-- BEGIN_DAILY_STEP1110 -->
## Daily summary — November 6, 2026, step 1110

We built and checked a way to test decks with three or four possible moves without guessing the secret letter map.
All 36 small exhaustive tests and 12 full-size planted messages passed, and 12 deliberately damaged messages were rejected.
Five named three-move designs and the shared-endpoint family passed the synthetic power test, while the disjoint hidden-map family rejected only two of four scrambled controls.
The frozen Eye test ruled out 953 of 993 settings and left 40 unresolved survivors, but none rejected enough scrambled controls to permit a recovery attempt.
We certified 13 new types of minimal contradiction, found no readable Eye text, and will next test whether one shared letter map can improve the checker.
<!-- END_DAILY_STEP1110 -->

<!-- BEGIN_STEP1110 -->
## Step 1110 — Sparse public actions and hidden letter maps

|Date / Tier 1 / ID|Hypothesis, expected observation and test|Result and numerical scope|
|---|---|---|
|2026-11-06 / Tier 1 / 1110-CONTROL|Generalize exact necessary origin/action/naming constraints to K=3/4; no physical witness may be deleted.|PASS: 36 exhaustive reduced packets, 12 full plants, 12 proved one-cell faults; 1,000 k2 geometries / 4,000 reference calls; all 30 inherited 1104 cores and 43 distinct 1107 pair types replay. Relaxation slack 1/12 per K. [Report](KTIER_20261106.md).|
|2026-11-06 / Tier 1 / 1110-CLASS|Enumerate every pair of sparse transpositions with arithmetic27 banks, reducing only proved symmetries.|69,741 translation orbits / 474,657,246 nominal geometries. Reflection reverses C and is retained. KCLASS1106 named extensions agree exactly. K4 controls pass but optional activation prices out.|
|2026-11-06 / Tier 1 / 1110-POWER|Two fresh member plants and four strict1084 nulls per arm must retain plants and kill at least three nulls.|28/28 plants survive; 54/56 nulls die. U named five and shared-endpoint each 4/4 null DEAD; disjoint U 2/4 NO_POWER. All seven P arms 4/4, each an inherited two-action specialization.|
|2026-11-06 / Tier 1 / 1110-PRICE|Frozen 1% sample, one worker, with a certificate-equivalent cache and preserved baseline prices.|COMPLETE: 226,028 shared + 4,520,546 disjoint calls, plus five singleton calls. 1,000 cache comparisons exact. Timing-only freeze selects 993 arm calls; forecast 2,422.569 s. Remainder draft only, not submitted.|
|2026-11-06 / Tier 1 / 1110-EYE|Commit and push FREEZE1110 before one raw legality read; test every selected member and all four parent nulls.|953 DEAD: tier A 328 / tier B 625; 40 OPEN, 0 UNKNOWN. Null OPEN 65/63/52/40; powered Eye OPEN 0. 1,000 certificates and all 625 tier-B deaths independently checked; every OPEN checked. No readable text or independent SIGNAL.|
|2026-11-06 / Tier 1 / 1110-CORE|A minimal single-glyph contradiction must have a full legal physical witness after every single deletion.|19 member cores / 13 distinct higher-order types certified with 71 independently replayed deletion witnesses; 12 reduced DP oracles pass. Three candidate minimalities unproved and excluded. Zero new pair types; no recovery credit.|
|2026-11-06 / Tier 1 / 1110-GATE|Only an Eye OPEN member killing at least 3/4 parent nulls may reach census pricing, a fresh owner gate and one decode sweep.|Conditional branch closed: zero eligible members, census calls, recovery gates, selector calls or Eye decode sweeps. Owner 98% plus equivalence gate unchanged.|
|2026-11-06 / Tier 1 / 1110-REPLAY|Verify sealed seeds, observed verdicts, original prefixes and physical proof witnesses before delivery.|PASS: 40 full plants / 41,080 characters, 36 reduced packets, 60 exact null packets/history, all price ranks, 71 proof witnesses. JSON tuple/list harness comparison repaired with byte-identical evidence; frozen data and verdicts unchanged.|

NEXT: Qualify an exact single-card legality solver with one shared letter-to-action map across resets on fresh three-action plants and strict nulls.
<!-- END_STEP1110 -->

'''
    ledger=ROOT/'notes/IDEAS.md';raw=ledger.read_bytes();assert b'<!-- BEGIN_STEP1110 -->' not in raw;ledger.write_bytes(summary.encode()+raw)
    data=ROOT/'data/research-map.json';doc=json.loads(data.read_text());node=next(v for v in doc['nodes'] if v['id']=='deck-shuffles');assert 'Step1110 sparse' not in node['observed']
    node['observed']+=' Step1110 sparse actions: 36 exhaustive reduced controls, 12 full plants, 12 faults and 1,000 k2 geometries pass. Frozen k3 subset: 953 DEAD (A328/B625), 40 OPEN, zero UNKNOWN; null OPEN 65/63/52/40, zero null-powered Eye survivors. Nineteen physical minimal cores cover 13 new recorded observation types, with 71 deletion witnesses. No readable text or recovery gate; disjoint U is unpowered and k4 inactive.'
    node['limits']+=' Step1110 OPEN is a necessary relaxation, not a physical key. Most of 474,657,246 geometries remain unswept; P is inherited two-action coverage. Reflection cannot be quotiented while fixing the forward cycle. No new recovery-gate credit.'
    node.setdefault('evidence',[]).append(dict(label='Step1110 sparse-action legality, null comparison and physical minimal cores',path='notes/KTIER_20261106.md'))
    data.write_text(json.dumps(doc,indent=2,ensure_ascii=False)+'\n')
    print('Report, five-sentence ledger summary, Tier1rows and existing map node updated.',flush=True)
if __name__=='__main__':main()
