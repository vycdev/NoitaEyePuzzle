"""Close the completed audit and fold lane handoffs; no experiment is started here."""
from rt1023_common import *
import collections,shutil

checkpoint('stage4_report_start')
ex=read(OUT/'EXPOSED1023.json');fresh=read(OUT/'FRESH1023.json');cm=read(OUT/'CONTRA_MAP1023.json');recount=read(OUT/'RECOUNT1023.json')
verdict='REPLICATES' if fresh['stage_verdict']=='AGREES' else fresh['stage_verdict']
if (OUT/'EYE_DISAGREES1023.json').exists():verdict='DISAGREES'
curve=cm['prefix_only']['Eye'];nul=cm['prefix_only']['null'];rootcurve=cm['forced_root_prefix']['Eye'];rootnull=cm['forced_root_prefix']['null']
k=rootcurve['largest_prefix_with_strict_majority'];prefix_k=curve['largest_prefix_with_strict_majority'];total_prefix=sum(min(n,k) for n in [24,24,24,5,9,5,20,20,20])
next_task='Build and power-test natural 151-letter opening menus filtered by full A4 propagation on fresh synthetic puzzles.'
if not cm['pilot_effect_separates']:next_task='Validate a body-aware contradiction diagnostic on fresh synthetic plants before interpreting Eye death depths.'
table=['|Alphabet / plant|1019 owner pass|Independent result|Correct / 1027|Same recovered key|Nodes|Seconds|','|---|---|---|---:|---|---:|---:|']
for r in ex['records']:
    table.append(f"|A{r['A']} / {r['plant']}|{r['original_pass']}|{r['call']['status']}|{r['grade']['correct']}|{r.get('same_key_as_planted','unresolved')}|{r['call']['nodes']}|{r['call']['seconds']:.3f}|")
ft=['|Plant|Alphabet|Owner pass|Correct / 1027|Positive status|Wrong / null status|','|---:|---|---|---:|---|---|']
for i in range(4):
    rows=[r for r in fresh['records'] if r['plant']==i];p=next(r for r in rows if r['kind']=='plant');w=next(r for r in rows if r['kind']=='wrong');n=next(r for r in rows if r['kind']=='null')
    ft.append(f"|{i}|A{p['A']}|{p['grade']['owner_pass']}|{p['grade']['correct']}|{p['call']['status']}|{w['call']['status']} / {n['call']['status']}|")
prefix_table=['|Uniform prefix cap per body|Eye surviving full propagation|Null surviving full propagation|Eye prefix-only partial naming|Null prefix-only partial naming|','|---:|---:|---:|---:|---:|']
for l in sorted(set([0,1,2,5,9,20,24,k,min(24,k+1),prefix_k])):
    prefix_table.append(f"|{l}|{rootcurve['root_surviving_entry_counts_by_uniform_prefix'][l]} / 220|{rootnull['root_surviving_entry_counts_by_uniform_prefix'][l]} / 120|{curve['legal_entry_counts_by_uniform_prefix'][l]} / 220|{nul['legal_entry_counts_by_uniform_prefix'][l]} / 120|")
kill_table=['|Input|Main entries|Most frequent position / keyword branches|Deepest first contradiction per entry: min / median / max|Keys / language evaluations|','|---|---:|---|---|---|']
for kind in ['Eye','null']:
    row=cm['main'][kind];d=row['deepest_death_per_entry'];mode=max(row['per_position_keyword_kills'],key=lambda p:row['per_position_keyword_kills'][p]);count=row['per_position_keyword_kills'][mode]
    kill_table.append(f"|{kind}|{row['entries']}|{mode} / {count}|{d['min']} / {d['median']} / {d['max']}|{row['keys']} / {row['language_evaluations']}|")
report=f'''# Independent red-team of hybrid naming — step 1023

Readable text appeared only in synthetic plants and historical synthetic witnesses. **No readable Eye text appeared. Verdict: {verdict}.** The saved 1019 witnesses and the sampled Eye verdict independently check out; the separately rebuilt LDS search recovers {ex['recoveries']}/8 exposed and {fresh['passes']}/4 fresh plants, so its recovery-power result is {fresh['stage_verdict']}. The planted death-depth pilot also fails its separation gate; **only the forced-rejection confirmation is credited**, with raw map counts retained descriptively.

Start: **2026-11-04 18:27:37 UTC**, lane 1. Every elapsed UTC second is conservatively charged as awake and single-worker machine time. The Mac no-sleep contract is used without power or event logs. CLOCK1023 records each stage; ACCOUNTING1023 records closeout. Research is limited to 180 minutes, leaving 20 of the 200 machine minutes for closeout, inside the four-hour awake limit. One serial numerical worker is used.

## Pins, sources and independent controls

The final 1019 and 1013 note commits are **522222ed64c9c930b331564bc5b739a31bde6bd0** and **e2e5894f620adb00263285fba29deb896e3fc786**. All required generated artifacts are available read-only in lane 3; no affected stage was skipped or reconstructed. PINS1023 and WITNESS_REPLAY1023 authenticate every consumed historical packet/output and model/table asset. The initial source audit covered 5,850 committed metadata files. Before any new plant, the expanded audit covered **5,874 files and 582 explicit ID-list fields**, including used_ids and reserved_or_used_book_ids; no selected ID or raw/normalized/collapsed hash collision was found. RESERVATIONS1023 reserves English PG56310/56311 and Finnish PG77934/78759, disjoint from model training and prior reservations.

The new Python encrypter moves labelled cards through inverse-pull destinations. The independent C++ consumer stores site-to-origin decks, propagates all reset bodies, then orders every possible naming branch by the frozen order-five data. Exact increasing discrepancy bands retain completeness; no score threshold removes a legal branch. Neither hy1019, lg1013, fs1020 nor tt1015 source was read, copied or imported. ENGINE_SPEC1023 states the exact chart, reset, c0-omission and read-before-update conventions.

Controls pass **12/12 complete reduced sets containing 21 nominal keys**, all **3/3 injected faults**, and physical re-encryption of **all 35 saved 1019 witnesses / 21,791 characters**. All **3,874,745 action bytes** match, including the reduced table. The owner grader checks both complete legal keys, nine-body re-encryption, character agreement and an explicit ciphertext-equivalence witness. Its constructive leading-symbol controls pass exact and 1,018/1,027-character cases in both alphabets.

One equivalent-key control initially selected a Finnish key whose leading class was unique; its precondition was corrected without another scientific search. The unused rolling-history cells in the new consumer were subsequently initialized to zero. All 12 complete sets and three exposed keys **and their node counts** agree exactly before/after that change. The original exposed run stays on its original binary; the initialization-hardened build was committed and pushed as **0e18d3b15** before fresh generation. FRESH_BUILD_SUPPLEMENT1023 preserves both builds. Initial task Python caches were moved into owned generated storage; subsequent processes use a generated cache prefix. These corrections change no sealed search output.

The first Eye lookup omitted the native arm suffix and stopped before opening a scientific entry. The lookup was corrected against the saved EYE_CALLS metadata, with unchanged sampled ranks. The unsuccessful path inventory and log are retained; no historical packet was missing or reconstructed.

## Exposed agreement and fresh replication

The independent search is **LDS only for 300 seconds**, while frozen 1019 P1 uses 60 seconds of annealing then 240 seconds of LDS. This tests the requested independently rebuilt naming search and does not reproduce P1's annealing stream. All selected complete keys physically verify. Capped calls are UNRESOLVED, never rejections or evidence against the puzzle family.

{chr(10).join(table)}

The independent result is **{ex['recoveries']}/8 exact recoveries, {ex['grade_agreements']}/8 matching owner grades, {ex['caps']} caps**. Every recovered key matches the planted and saved 1019 key. There is no exhaustive false refutation of a known plant. A cap on a known-positive case cannot contradict its saved legal witness. A serialized-input audit confirms all eight historical positives have fully free naming, all keyword pairs and exactly 151 supplied letters; their ten native stage inputs contain no extra seed-naming trailer.

The two additional misses versus 1019 P1 are English plant 3 and Finnish plant 3, both originally recovered by its annealing arm. This is consistent with portfolio complementarity. It does not independently validate the missing annealing arm, and no post-answer retry or search tuning is used here.

Four fresh books supply two English and two Finnish plants. The independent source construction uses verbatim book windows, all 36 opening forks and 18 copied 34-character passages; joins between windows are explicit. Each call has the same 151-letter shape and 300-second cap, all 729/900 keywords and free naming. Wrong cribs use separate source streams. The unchanged public 947/759 structural-null kernel is deliberately shared, with separate histogram, opening, block and no-double certificates. All twelve outputs are sealed before answer comparison; procedural separation in one executor is claimed, not OS or independent-human blinding.

{chr(10).join(ft)}

Fresh score: **{fresh['passes']}/4 owner passes**, **{fresh['negative_keys']} negative keys**, **{fresh['negative_empty']} exhausted negatives / {fresh['negative_unresolved']} unresolved negatives**. Fresh passing outputs are exact unless their individual grade explicitly records a certified residual. The frozen agreement rule requires at least seven exposed and three fresh recoveries with no negative key; a complete false refutation would be DISAGREES. This run's result is **{fresh['stage_verdict']}**. It neither invalidates the original portfolio's physically verified successes nor supplies a new gate for another framing, shorter crib or crib-free arm. The original Finnish gate's capped negative remains unresolved, never relabelled empty.

## Frozen Eye replay and contradiction map

The SHA-ordered pilot uses **20 Eye + 20 null entries**; the disjoint main replay uses **200 Eye + 100 null entries**. Main Eye entries are stratified equally across A27/A30 and real/D1. Null inputs use the existing 1019 seeds and serialized packets, with no redraw. Every one of the **220 Eye + 120 null entries** rejects every keyword in forced propagation: **zero naming nodes, zero language evaluations, zero keys and zero caps**. Root tracing precedes the consumer replay so an unexpected surviving root would be reported without starting a naming fit. This is a finite replay of already-frozen entries, not a new Eye recovery run.

The synthetic pilot compares four structural nulls with their correct frozen opening against the same nulls with independently wrong openings. Its prespecified separation test is **{cm['pilot_effect_separates']}**; EFFECT_PILOT1023 contains each pair. There is no fitted death-depth threshold or Eye significance claim.

The correct/wrong pairs have identical maximal recorded contradiction positions in all four cases. Three correct-crib nulls retain an undecided root, which makes the frozen survival/depth surrogate separate three pairs; the fourth pair does not separate. Under the task's pilot rule the interpretive branch is therefore **not admitted**. The following tables are raw execution receipts, not a validated map of wrong plaintext positions or an accepted crib length. No alternative statistic is tuned or substituted after this failure.

{chr(10).join(kill_table)}

Positions and bodies above are **zero-based** in the omitted-c0 1019 frame. A different forced contradiction occurs for each keyword. The ignored full traces record its body, position, reason and conservative action/binding dependency support; compact per-entry records include the first numeric keyword and deepest first contradiction. Supports are sound supersets, not minimal conflict cores. Pooled keyword counts are dependent diagnostics, not independent samples.

At cap L, each body's frozen crib is truncated to min(L, original length); the full keyword domain remains. The full-ciphertext curve asks whether any keyword survives forced propagation and would reach a naming branch. The separate prefix-only calculation asks exactly whether a partial bijective naming exists for just the supplied prefix equations. Both are report-only relaxations, with no branching, language scoring or new plaintext search. The full-ciphertext curve helper passes 12 synthetic cases at 25 caps each against an independent physical-position propagator and is frozen before Eye access.

{chr(10).join(prefix_table)}

The raw largest cap at which a strict majority of sampled Eye entries **survive full-ciphertext forced propagation** is **{k} letters per body**, corresponding to **{total_prefix} supplied positions** after truncation. The first cap at which a majority is rejected is **{rootcurve['first_prefix_majority_rejected']}**. Root survival would reach a naming branch, but proves neither a complete legal key nor any correct opening letters. The weaker prefix-equation test has majority cap **{prefix_k}**; at the full 151 positions it permits **{curve['all151_crib_positions_legal']}/220 Eye** partial namings. Full-ciphertext propagation rejects all original entries. These are balanced-stratum sample counts, not menu-wide prevalence estimates. CONTRA_MAP1023 includes separate alphabet/real/D1 strata, per-position kill counts, Eye/null distributions and crib supports. Because the pilot failed, **no validated acceptance-length conclusion is made**.

In the sampled real-entry subset, the raw full-propagation counts are84/110 surviving at cap 7 and0/110at cap 8. The D1 subset has73/110at cap 7 and5/110at cap 8. These are reported only as deterministic consumer counters; the failed pilot prevents treating them as evidence that any seven plaintext letters are correct.

## Recount and preservation

The separate recount verifies **{recount['calls']} native calls**, **{recount['witnesses']} emitted witnesses / {recount['reencrypted_characters']} re-encrypted characters**, and **{recount['root_keyword_traces']} root traces**. These counts include reduced-set completions and repeated controls, not that many distinct recoveries. The original 35 historical physical checks are separately counted. Every input/output seal and historical scientific pin passes. Generated sources, packets, traces, binaries and caches remain ignored, authenticated by GENERATED_MANIFEST1023 and its full file inventory. REPRODUCE records commands, dependencies, source URLs and seed streams.

Lane 1 folds every pending handoff present at close into IDEAS and updates README plus the existing research-map node; other lanes' result files remain untouched. No AGENTS Completed section is added. Historical sources, verdicts and owner rules remain unchanged. No private fixture, broad scratch search, historical Eye answer, game/save/login, global install, external contact/research post, unrelated-process intervention, settings or power/event-log access occurs. No cipher SIGNAL, Tier 2 promotion or family exclusion is claimed.

NEXT: {next_task}
'''
(ROOT/'notes/REDTEAM_HYBRID_NAMING_20261104.md').write_text(report)
write(OUT/'VERDICT1023.json',{'verdict':verdict,'stage2':fresh['stage_verdict'],'exposed_exact':ex['recoveries'],'exposed_grade_agreements':ex['grade_agreements'],'fresh_passes':fresh['passes'],'negative_keys':fresh['negative_keys'],'Eye_entries':220,'null_entries':120,'language_evaluations':0,'full_ciphertext_majority_prefix_cap':k,'majority_prefix_supplied_positions':total_prefix,'prefix_only_majority_cap':prefix_k,'next':next_task})

ideas=ROOT/'notes/IDEAS.md';previous=ideas.read_text();folded=[];foldtext=[]
for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
    body=p.read_text();folded.append(pin(p));foldtext.append(f'## Folded completion handoff — {p.stem}\n\n'+body.strip()+'\n');p.unlink()
summary=f'''## Daily summary — November 4, 2026 (UTC), step 1023

We independently rebuilt a language guided card solver and checked its recovered puzzle texts.
Every small exhaustive check and every saved example passed the physical card checks.
The independent search recovered {ex['recoveries']} of eight old examples and {fresh['passes']} of four new examples, with no key from the wrong guesses or shuffled controls.
All sampled Eye guesses failed before language scoring, and the planned failure-depth test did not distinguish all correct starts from wrong ones.
No readable Eye text appeared, and the next task is to improve that diagnostic on fresh made-up puzzles before interpreting Eye failure positions.

## Step 1023 — Independent hybrid naming audit

|Date/tier/ID|Hypothesis and expected observation|Test|Result and scope|
|---|---|---|---|
|2026-11-04/Tier1/1023-controls|An independent A4 consumer preserves every legal reduced answer and saved witness.|12 complete sets, repeated after initialization hardening; three injected faults; 35 saved witnesses.|UNCLEAR / controls PASS: 24/24 set comparisons, 3/3 faults, 35/35 physical witnesses / 21,791 characters; three exact key/node-count replays.|
|2026-11-04/Tier1/1023-recovery|Language ordered naming independently recovers the 1019 plants and a fresh source cohort.|Eight exposed and four fresh positives, four wrong cribs, four structural nulls; 300 seconds each.|UNCLEAR / {fresh['stage_verdict']}: {ex['recoveries']}/8 exposed exact; {ex['grade_agreements']}/8 owner-grade agreement; {fresh['passes']}/4 fresh passes; {fresh['negative_keys']} negative keys; {fresh['negative_unresolved']} unresolved negatives. LDS-only differs from P1's annealing/LDS scheduler.|
|2026-11-04/Tier1/1023-Eye-replay|Frozen 151-letter entries reject before any language search.|20 Eye + 20 null pilot, then 200 Eye + 100 null main, disjoint SHA-selected samples.|NOTHING / REPLAY_AGREES: 220/120 entries; zero keys, caps, naming nodes and language evaluations. Finite existing-menu scope only.|
|2026-11-04/Tier1/1023-contradictions|First-contradiction dependencies identify where supplied openings cease to be legal.|Every keyword root traced; full-ciphertext root and exact prefix-only curves;300synthetic curve controls.|UNCLEAR / CONFIRMATION_ONLY: planted separation3/4fails4/4rule. Raw full-propagation majority cap{k}letters/body and weaker prefix-only cap{prefix_k} are descriptive; no accepted crib length is established.|

[Report](REDTEAM_HYBRID_NAMING_20261104.md); [contradiction map](../results/redteam_hybrid_1023_20261104/CONTRA_MAP1023.json); [recount](../results/redteam_hybrid_1023_20261104/RECOUNT1023.json). The shared owner recovery rule and historical capped results remain unchanged.

NEXT: {next_task}

'''
ideas.write_text(summary+'\n\n'.join(foldtext)+'\n\n'+previous)
write(OUT/'FOLDED_HANDOFFS1023.json',{'files':folded,'other_result_files_edited':False})
whole_folded=any('1021' in p['path'] for p in folded)
whole_link=' Folded [whole-message designs](notes/WHOLE_MESSAGE_DESIGNS_20261104.md) retain their reported gate and run limits.' if whole_folded else ''
readme=f'''# Noita Eye Messages

**Step 1023: independent hybrid naming audit — {verdict}; no readable Eye text.**

The rebuilt card consumer passes all small exhaustive checks and re-encrypts all 35 saved witnesses. Independent language ordered naming recovers {ex['recoveries']}/8 exposed and {fresh['passes']}/4 fresh texts; all negative calls emit no key, with capped calls retained as unresolved. All 220 frozen Eye and 120 null replays reject before naming or language scoring. The planted death-depth pilot fails its separation rule, so raw prefix counts remain diagnostic and no accepted crib length is established.

Details: [report](notes/REDTEAM_HYBRID_NAMING_20261104.md), [contradiction map](results/redteam_hybrid_1023_20261104/CONTRA_MAP1023.json), [recount](results/redteam_hybrid_1023_20261104/RECOUNT1023.json), [ledger](notes/IDEAS.md), [research map](research-map.html). Historical [first-symbol work](notes/FIRST_SYMBOL_FRAMING_20261104.md), [hybrid portfolio](notes/HYBRID_NAMING_20261104.md), and folded [Finnish relation pruning](notes/FINNISH_RELATION_PRUNING_20261104.md) retain their own scopes and rules.{whole_link}

NEXT: {next_task}
'''
(ROOT/'README.md').write_text(readme)
mp=ROOT/'data/research-map.json';m=read(mp);node=next(n for n in m['nodes'] if n['id']=='short-rule-free-naming-crib')
node['observed']+=f" Step1023 independent audit:12complete sets repeated after initialization hardening,3faults,35historical witnesses/21791characters pass; LDS-only{ex['recoveries']}/8exposed exact,{ex['grade_agreements']}/8grade agreements,{fresh['passes']}/4fresh passes,{fresh['negative_keys']}negativekeys. Frozen220Eye+120nullreplays all reject in forced propagation,0naming/language evaluations/keys/caps. Majority full-propagation prefix cap{k}letters/body; weaker prefix-only cap{prefix_k};full151prefixlegal{curve['all151_crib_positions_legal']}/220. Verdict{verdict}; no readable Eye text."
if any('1022' in p['path'] for p in folded):node['observed']+=' Folded1022: R/J/RJ controls pass, but the fresh Finnish gate stops at first-plant pricing with0recoveries,19emptynegatives and1positivecap;0Eye/nullcalls.'
if whole_folded:
    body=next(s for s in foldtext if 'step1021_' in s)
    overview=next((line.strip() for line in body.splitlines() if line.strip() and not line.startswith(('#','|','NEXT:'))),'See folded whole-message handoff for exact scope.')
    node['observed']+=' Folded1021: '+overview
node['limits']+=' Step1023 uses independent LDS throughout rather than P1 annealing/LDS. Caps are unresolved; relaxed prefix consistency is not a complete key. Root dependency supports are conservative, and keyword frequencies are dependent diagnostics.'
if not cm['pilot_effect_separates']:node['limits']+=' The death-depth pilot separates3/4pairs but requires4/4; only replay confirmation is admitted. Raw curves do not establish accepted opening length.'
node['next']=next_task
node['evidence'] += [{'label':'Independent hybrid audit1023','path':'notes/REDTEAM_HYBRID_NAMING_20261104.md'},{'label':'Frozen contradiction map1023','path':'results/redteam_hybrid_1023_20261104/CONTRA_MAP1023.json'},{'label':'Independent recount1023','path':'results/redteam_hybrid_1023_20261104/RECOUNT1023.json'}]
if any('1022' in p['path'] for p in folded):node['evidence'].append({'label':'Folded Finnish pruning1022','path':'notes/FINNISH_RELATION_PRUNING_20261104.md'})
if whole_folded:node['evidence'].append({'label':'Folded whole-message designs1021','path':'notes/WHOLE_MESSAGE_DESIGNS_20261104.md'})
mp.write_text(json.dumps(m,indent=2)+'\n')

# Only task-owned caches are moved; other Python caches are never inspected or changed.
old_caches=list((ROOT/'scripts/__pycache__').glob('rt1023_*.pyc'))
if old_caches:
    (GEN/'initial_python_cache').mkdir(exist_ok=True)
    for p in old_caches:shutil.move(str(p),str(GEN/'initial_python_cache'/p.name))
write(OUT/'CACHE_CORRECTION1023.json',{'own_initial_cache_files_moved':len(old_caches),'destination':str(GEN/'initial_python_cache'),'other_cache_files_untouched':True})
files=[]
for p in sorted(GEN.rglob('*')):
    if not p.is_file() or p==GEN/'GENERATED_FILES1023.json' or any(part in ['cache','tmp'] for part in p.relative_to(GEN).parts):continue
    files.append(pin(p))
write(GEN/'GENERATED_FILES1023.json',{'files':files})
write(OUT/'GENERATED_MANIFEST1023.json',{'files':len(files),'bytes':sum(p['bytes'] for p in files),'full_inventory':pin(GEN/'GENERATED_FILES1023.json'),'regeneration':'REPRODUCE.md; scripts/rt1023_stage0.py, reserve.py, run.py, controls.py, exposed.py, zero_init.py, fresh.py, eye.py, recount.py; exact seeds in frozen protocols','excluded':'derivable caches and temporary compiler files'})
assert sha(ROOT/'AGENTS.md')==next(r['sha256'] for r in read(OUT/'PUBLICATION1023.json')['provenance_notes'] if r['path'].endswith('/AGENTS.md'))
checkpoint('stage4_report_and_ledger_complete',verdict=verdict,folded=len(folded))
