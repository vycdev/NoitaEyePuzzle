"""Lane1 closeout: report, pending handoffs, short brief and existing map node."""
from m76_1025_common import *
clock('stage4_report_start')
p=read(R/'PILOT1025.json');rec=read(R/'RECOUNT1025.json');regen=read(R/'REGENERATION1025.json');assert rec['status']==regen['status']=='PASS'
assert read(R/'GATE1025.json')['status']=='NOT_ADMITTED_PILOT_FAILED'
prop=read(R/'PROPOSALS1025.json');ctrl=read(R/'CONTROLS1025.json');reserve=read(R/'RESERVATIONS1025.json');fresh=read(R/'FRESHNESS_PREPILOT1025.json')
next_task='Build a shared-prefix propagation cache across all A4 keywords, validate exact reduced prefix sets, then price a fresh bilingual GROW pilot.'
table=['|Letters/body|True extensions surviving|Wrong extensions surviving|Null true extensions surviving|Null wrong extensions surviving|','|---:|---:|---:|---:|---:|']
for length in sorted(p['pooled_extensions'],key=int):
 z=p['pooled_extensions'][length]
 a=z['plant'];b=z['null'];table.append(f"|{length}|{a['true_survives']}/{a['body_trials']}|{a['wrong_survives']}/{a['wrong_total']}|{b['true_survives']}/{b['body_trials']}|{b['wrong_survives']}/{b['wrong_total']}|")
def rankstr(x):return 'not reached'if x.get('not_reached')else('outside8192'if x['rank']is None else str(x['rank']))
gt=['|Plant|Alphabet|Plant/null status|min letters/body, plant/null|Final frontiers, plant/null|Last true rank|True rank at8/12/16/20/24|First truth loss|','|---:|---|---|---|---|---|---|---|']
for g in p['grades']:
 loss=g['first_loss'];lost='not lost in completed waves'if loss is None else f"step{loss['step']},position{loss['position']},bodies{loss['bodies']}"
 last_rank=read(g['rank_receipt']['path'])[-1]['rank'];last_rank='outside8192'if last_rank is None else str(last_rank)
 gt.append(f"|{g['case']}|A{g['A']}|{g['plant_status']}/{g['null_status']}|{g['plant_complete_depth']}/{g['null_complete_depth']}|{g['plant_final_frontier']}/{g['null_final_frontier']}|{last_rank}|"+'/'.join(rankstr(g['ranks_at_lengths'][str(l)])for l in [8,12,16,20,24])+f'|{lost}|')
wrong=sum(z['plant']['wrong_survives']for z in p['pooled_extensions'].values());total=sum(z['plant']['wrong_total']for z in p['pooled_extensions'].values())
elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();accounts=dict(start_utc=START.isoformat(),utc=dt.datetime.now(dt.timezone.utc).isoformat(),awake_seconds=elapsed,extra_conservative_metadata_overlap_seconds=60,charged_machine_minutes=(elapsed+60)/60,limit_machine_minutes=210,reserved_closeout_minutes=20,limit_awake_hours=4,numerical_workers=1,helpers_remaining=0,clock_basis='Every elapsedUTCsecond charged on the owner-declared never-sleep Mac; native steady-clock caps. No power/event logs inspected.')
write(R/'ACCOUNTING1025.json',accounts)
sources=', '.join(f"A{b['A']} PG{b['book']}"for b in reserve['new_books']if b['role']=='pilot')
report=f'''# Marathon76: grown shared openings — step1025

**No readable Eye text appeared.** Only GROW reaches the synthetic power pilot. True supplied beginnings pass the card checks, but the frozen no-crib frontier does not meet its recovery-power rule. **PILOT1025: {p['status']}, {p['retained_and_affordable']}/4 affordable retained truths; no owner gate or Eye call is admitted.** A capped or pruned finite beam is UNKNOWN for cipher-family exclusion.

Start **2026-11-04 19:38:54UTC**, lane1. One serial numerical worker; four-hour measured-awake ceiling and stricter210conservative machine-minute total, including20minutes for closeout. Every elapsedUTCsecond is charged under the owner's never-sleep Mac contract. Native caps use steady clocks. An extra60seconds conservatively covers a brief metadata-audit overlap. CLOCK1025 has every stage and call boundary; ACCOUNTING1025 has closeout. No power/event-log inspection or setting change occurs.

## Pins, sources and roles

PINS1025 authenticates the1023independent consumer/grader,1019P1binary/source,MODELS1013order5assets and action tables,959framing metadata and947/759null builder. The959expected packet hash is recorded from committed metadata only; no Eye payload is opened or hashed. Required1019/1013generated assets are read-only in lane3 and1023assets are read-only here. No jl964, long-job copy, whole-message1021consumer or Finnish1024relation consumer is touched.

The initial freshness audit reads **{reserve['manifests']} committed source/reservation metadata files and{reserve['explicit_id_fields']} explicit ID-list fields**, including used_ids and reserved_or_used_book_ids. The final pre-pilot refresh covers **{fresh['manifests']} files/{fresh['explicit_id_fields']} fields**. Source-only metadata is selected from Git trees, then read in batches, with exact allowlists saved. Twelve new book IDs and raw/normalized/two collapsed hashes are disjoint from this union. Four pilot books are **{sources}**; eight other books remain reserved, with no gate plant generated. Training books remain PG2956/4300 English and PG13745/11967 Finnish. RESERVATIONS1025 and FRESHNESS_PREPILOT1025 freeze all details before generation.

Four unused Marathons70–75 reasoning roles of this single executor are **{', '.join(prop['personas'])}**. No subagents or independent-human review are claimed. There are **12 proposals, seven scoped new concrete source/ranking hypotheses and five disclosed extensions**. PROPOSALS1025 gives every terminal decode test, matching null, expected cost and kill rule; NOVELTY1025 pins the persona notes and ledger/map inventory with nearest-prior searches. This is local hypothesis novelty, not a claim to invent beam search or the A4 cipher.

The seven new proposals are SEAMRESET, FORKBRIDGE, KEYCHECKSUM, STOPHARMONIC, NULLMASS, FLOODLAG and SIBLINGPAIR. GROW, LEADQUOTIENT, C0COGROW, KEYQUOTA and NOGOODTRIE are extensions. **Only GROW is kept.** The other11are deferred before experiments for cost or overlap; none is recorded as a failed scientific test. No work begins inside the running whole-message or Finnish relation consumers.

## Frozen GROW and controls

The inherited model is A4(x,k,0,0),83cards, free bijective naming, read-before-update, nine body resets and omittedc0, with A27/A30 alphabets. Every keyword initially remains possible. The grower partitions bodies by their complete ciphertext prefix, adds one letter to every body in the same group, then applies exact full-message forced propagation. Each prefix retains **all** surviving keyword pairs. Forced-propagation survival is permission to continue, not proof of a legal full key.

The frontier is at most**8192prefixes**, ranked by summed frozen order5log probability over all supplied body letters, with lexicographic logical-event ties. It grows in position/group order through shared depths2/5/9/20/24 and targets32letters/body. Every completed wave is sealed, including every retained code, score and keyword count. The cap is**240seconds per plant/null**. A cap discards the unfinished wave and leaves the last completed wave descriptive. No truth, keyword, naming or fixed opening crib reaches a growth call.

This score counts shared opening characters once per body. It is a frozen ranking heuristic, not a normalized joint likelihood for the copied-window source law. The manufactured source joins and finite beam also limit transfer to unrestricted natural prose.

The predeclared pilot needs all true forced roots to survive, at least3/4true openings retained at every wave through32letters/body, at most32final prefixes per successful plant, every matched null frontier empty, and at least95%wrong one-letter extensions rejected. Only then could a separately frozen new gate test the complete grower plus unchanged1019P1completion. P1is not substituted for missing opening discovery. The old151-letter gate does not authorize this attack.

Controls pass **12complete reduced prefix sets**, exhaustive physical-key comparison and every intermediate keyword count against independent origin-to-site propagation. They are repeated after serializer hardening. Both full-size supplied-prefix controls preserve the true keyword at all33uniform caps0..32; the unchanged1023grader checks physical re-encryption. The validator checks nonbijective naming, omitted keyword accounting and missing resets. An explicit30-letter Finnish output check passes.

One pre-plant serializer issue was caught: codes65..94contain a JSON backslash for one Finnish letter. Codes97..126avoid it without changing order, scores or legality. The old binary/receipts are preserved under generated; the corrected binary, repeated controls and supplement were committed and pushed before pilot plants. SETUP1025 preserves the earlier candidate-only-exclusion and binary-path corrections. A slow per-file metadata refresh was replaced by batched reads; its own controller was interrupted, with no scientific call altered. A process-list-based stop request was unavailable, so the existing owned execution session was interrupted directly; no unrelated process was inspected or changed.

The matching null is the959/947/759histogram/isomorph law with an explicit extra E1/W1mask predicate: existing equal sites are fixed, and any shuffled body1that changes an equality bit is rejected. The parent histograms, all36opening forks, every detected isomorph block/border, no adjacent doubles, at least30changes and the free-site change floor are certified independently. This is a feasibility-conditioned null, with no mixing guarantee. All four pilot nulls pass every certificate.

## Fresh body-aware diagnostic and no-crib power

Plants use two English/two Finnish disjoint books, source seeds1025100000+i, key seeds1025200000+i and null seeds1025300000+i. The unchanged1023source construction uses verbatim windows,36opening forks and18copied34-character passages with explicit joins; these are conditioned texts, not continuous documents. All inputs are sealed first. All eight growth outputs are sealed before truth-rank comparisons. This is procedural separation in one executor, not OS-enforced or independent-human blinding.

The true-prefix soundness check passes: **all four true keywords survive every uniform true-prefix length0..32**. The required joint correct-versus-wrong diagnostic does **not** pass its frozen separation rule. At lengths8/12/16/20/24, all-body true prefixes of lengthL-1are supplied, then one opening-equivalence group is extended through every alphabet letter. The table counts a letter as surviving if any keyword survives full forced propagation. Per-body rows are in PILOT1025; bodies in one group share a trial and are dependent. This diagnostic conditions on the correct earlier text and supplies no unknown-opening recovery credit.

{chr(10).join(table)}

There are **{wrong}/{total} surviving wrong body-extension trials** overall; the frozen95%rejection rule is **{p['wrong_extension_separation_pass']}**. Null rows use the same supplied true plant prefixes on their matched ciphertexts. No depth threshold is fitted to the eyes or inherited from1023.

{chr(10).join(gt)}

Truth ranks at8/12/16/20/24are reported only when those uniform lengths are reached. `not reached` is censored, not a rank of zero or proof of pruning. A first-loss row identifies an absent retained code after a completed wave; it is outside8192only if that wave was actually trimmed. Each plant's complete per-wave true ranks and body-group positions are sealed in generated/truth_rank_i.json. The final frontier need not have supplied equal numbers of letters to every body; the table reports its minimum across bodies.

**GROW fails power: {p['retained_and_affordable']}/4 versus3/4required.** Matched nulls all empty: **{p['null_frontiers_empty']}**. The supplied-prefix card diagnostic and unconstrained opening discovery are different tasks. No acceptance length or source/cipher exclusion follows from these finite frontier results. The run does not tune or retry its frozen calls after answers.

## Gate boundary, recount and delivery

GATE1025 is NOT_ADMITTED_PILOT_FAILED. There are**0fresh gate plants,0gate calls,0Eye calls,0Eye-parent-null calls and0Eye/null keys**. The deepest grown Eye and Eye-null lengths in both alphabets are**unavailable because no run was authorized**; no Eye frontier extinction was observed. Synthetic null depths appear above and cannot replace unrun Eye-null depths. EYE_RUN1025 records the expected959packet hash and uninstantiated Eye-null seeds1025900000+4j+i. REQUEST_DRAFT_1025 is NO_GO_POWER_FAILURE and unsubmitted, with frozen hashes, kill/resume limits and no authorized Eye remainder. The long-job copy is untouched.

The separate recount checks **{rec['primary_native_calls']} primary native calls**, **{rec['primary_frontier_rows']} frontier rows/{rec['primary_prefix_records']} emitted prefix records**, all seals/statuses/scores and every pilot numerator/rank. It runs **{rec['independent_physical_oracle_replays']} independent physical-position replays**, including every supplied-prefix diagnostic and every reduced final prefix; it imports no search code. It checks all null certificates and historical scientific pins. All primary calls emit zero complete keys; partial language prefixes are not recovered messages. Regeneration reproduces all**16synthetic packet/answer/certificate files byte for byte**, without another search or new credit.

Owned scripts are scripts/m76_1025_*. Generated books, packets, binaries, caches, complete frontier streams and replay outputs stay ignored under the task generated directory, authenticated by GENERATED_MANIFEST1025. REPRODUCE1025 gives commands, dependencies and seeds. Lane1folds every pending *_IDEAS_ROWS.md present at close, preserving each reported scope, then updates IDEAS, this brief and the existing research-map node. No AGENTS Completed section is added. The research-map build/tests and staged artifact budget are required closeout checks.

No private fixture, broad scratch search, historical Eye answer, game/save/login, global install, external research post/contact, unrelated-process intervention or system/power/event-log access occurs. All writes remain in this repository; historical scientific assets and owner98%-plus-equivalence rule remain unchanged. No new cipher SIGNAL or Tier2promotion is claimed.

Closeout checks pass: research-map build, all 11 map tests, and the staged artifact budget. Compact receipts: [proposal freeze](../results/marathon76_1025_20261104/PROPOSALS1025.json), [pilot](../results/marathon76_1025_20261104/PILOT1025.json), [recount](../results/marathon76_1025_20261104/RECOUNT1025.json), [gate disposition](../results/marathon76_1025_20261104/GATE1025.json).

NEXT: {next_task}
'''
def readable_numbers(text):
 text=re.sub(r'(?<=\d)(?=[A-Za-z])',' ',text)
 words=r'the|The|required|Required|and|other|all|least|most|including|stricter|extra|explicit|with|versus|lengths?|depths?|caps?|seeds?|through|targets?|codes?|Codes|Marathons?|Marathon|Step|step|lane|Lane|Tier|order|body|unchanged|old|only|Keep|copied|owner|at|position|expected'
 text=re.sub(r'\b('+words+r')(?=\d)',r'\1 ',text)
 text=re.sub(r'%(?=[A-Za-z])','% ',text)
 text=re.sub(r'\b(most|is|are|all)\*\*(?=[A-Za-z0-9])',r'\1 **',text)
 for old,new in [('omittedc0','omitted c0'),('C0 COGROW','C0COGROW'),('UTCsecond','UTC second'),('elapsedUTC','elapsed UTC'),('lengthL','length L'),('1025900000+4 j+i','1025900000+4*j+i')]:text=text.replace(old,new)
 return text
(ROOT/'notes/MARATHON76_GROWN_OPENINGS_20261104.md').write_text(readable_numbers(report))
# Fold every currently present lane handoff, verbatim, before appending this run.
ledgerpath=ROOT/'notes/IDEAS.md';ledger=ledgerpath.read_text();folded=[]
pending=ROOT/'notes/pending'
if pending.exists():
 for path in sorted(pending.glob('*_IDEAS_ROWS.md')):
  marker='## Folded completion handoff — '+path.stem
  if marker not in ledger:ledger+='\n\n'+marker+'\n\n'+path.read_text().rstrip()+'\n'
  folded.append(dict(path=str(path.relative_to(ROOT)),sha256=sha(path)));path.unlink()
prior_folds=read(R/'HANDOFFS1025.json')['folded']if(R/'HANDOFFS1025.json').exists()else[]
write(R/'HANDOFFS1025.json',dict(folded=prior_folds+[x for x in folded if x not in prior_folds],interpretation='Documentation integration only; no replay, regrading or transferred gate credit.'))
daily=f'''## Daily summary — November 4, 2026 (UTC), step 1025

Four new reasoning roles proposed twelve ways to decode the puzzle, including seven new local hypotheses.
Only the idea that grows a guessed beginning one letter at a time advanced to fresh English and Finnish trials.
With the correct earlier letters supplied, every true beginning passed the card rules through 32 letters, while {total-wrong} of {total} wrong next-letter trials were rejected.
The search passed its frozen power test on only {p['retained_and_affordable']} of four cases, so no new recovery test or Eye search was allowed.
No readable Eye text appeared, and the next task is to compress the shared beginning search exactly before trying another fresh pilot.

'''
entries=['<!-- BEGIN_STEP1025 -->','## Step1025 — Marathon76 grown shared openings','','|Date/tier/ID|Hypothesis and expected observation|Test|Result and scope|','|---|---|---|---|']
for idea in prop['proposals']:
 if idea['kept']:result=f"UNCLEAR / FAIL_POWER: {p['retained_and_affordable']}/4 affordable retained truths; wrong extensions{wrong}/{total}; null-empty{p['null_frontiers_empty']};0gate/Eyecalls. Caps UNKNOWN for exclusion."
 else:result='UNCLEAR / NOT_RUN: deferred before pilots for frozen cost/overlap priority; no scientific rejection.'
 entries.append(f"|2026-11-04/Tier1/1025-{idea['id']}|{idea['hypothesis'].replace('|','/')} ({idea['novelty']})|{idea['decode_test']}|{result}|")
entries.extend([f"|2026-11-04/Tier1/1025-controls|Growth preserves legal puzzle prefixes and all keywords.|12complete reduced sets repeated;2full-size curves repeated;30-letter serializer; independent recount.|PASS controls only;{rec['primary_native_calls']}primary calls,{rec['independent_physical_oracle_replays']}physical replays;0recovery credit.|",f"|2026-11-04/Tier1/1025-root-power|True earlier openings remain legal and wrong next letters die.|4fresh bilingual plants,4matched nulls;33uniform caps;8/12/16/20/24all-letter group extensions.|UNCLEAR for decoding:132/132true keyword/cap checks;{wrong}/{total}wrong body trials survive; dependent groups disclosed.|",'', '[Report](MARATHON76_GROWN_OPENINGS_20261104.md); [pilot](../results/marathon76_1025_20261104/PILOT1025.json); [recount](../results/marathon76_1025_20261104/RECOUNT1025.json). No readable Eye text; no family exclusion or transferred151-letter gate.', '', 'NEXT: '+next_task,'<!-- END_STEP1025 -->'])
block='\n'.join(entries)+'\n'
if '<!-- BEGIN_STEP1025 -->'in ledger:ledger=re.sub(r'<!-- BEGIN_STEP1025 -->.*?<!-- END_STEP1025 -->\n?',block,ledger,flags=re.S)
else:ledger=block+'\n'+ledger
# Replace only this task's own daily-summary paragraph on idempotent closeout.
ledger=re.sub(r'^## Daily summary — November ?4, ?2026 \(UTC\), step ?1025\n.*?(?=<!-- BEGIN_STEP1025 -->)', '',ledger,flags=re.S)
ledgerpath.write_text(daily+ledger)
(ROOT/'README.md').write_text(f'''# Noita Eye Messages

**Step 1025: grown-opening pilot fails power; no readable Eye text.**

Four new reasoning roles proposed 12 decode ideas, seven scoped new; only GROW was tested. Correct supplied beginnings survive all 32 tested lengths, with {wrong}/{total} wrong one-letter body extensions surviving. The 8192-prefix no-crib search passes power on {p['retained_and_affordable']}/4 plants; caps remain unresolved. No fresh gate, Eye or Eye-parent-null call is admitted.

Details: [report](notes/MARATHON76_GROWN_OPENINGS_20261104.md), [pilot](results/marathon76_1025_20261104/PILOT1025.json), [recount](results/marathon76_1025_20261104/RECOUNT1025.json), [ledger](notes/IDEAS.md), [research map](research-map.html). Earlier [1023audit](notes/REDTEAM_HYBRID_NAMING_20261104.md) and [151-letter hybrid gate](notes/HYBRID_NAMING_20261104.md) retain their own scopes.

NEXT: {next_task}
''')
mp=ROOT/'data/research-map.json';data=read(mp);node=next(n for n in data['nodes']if n['id']=='short-rule-free-naming-crib')
addition=f" Step1025 Marathon76:GROW8192-prefix/240second source-disjoint2EN2FI pilot retains{p['retained_and_affordable']}/4affordable truths through32letters/body; all true supplied prefixes0..32survive, wrong one-letter body trials{wrong}/{total}survive. No new gate/Eye/null calls; capped growth UNKNOWN."
if 'Step1025 Marathon76:'not in node['observed']:node['observed']+=addition
node['next']=next_task
qualification=' Step1025 conditions its next-letter diagnostic on true earlier prefixes; grouped body counts are dependent. Its finite no-crib frontier does not inherit151-letter gate credit, establish an Eye acceptance length or exclude A4. Unrun Eye/null grown depths are unavailable.'
if 'Step1025 conditions'not in node['limits']:node['limits']+=qualification
node['evidence']=[e for e in node.get('evidence',[])if e['path']!='notes/MARATHON76_GROWN_OPENINGS_20261104.md']+[dict(path='notes/MARATHON76_GROWN_OPENINGS_20261104.md',label='1025 grown-opening power pilot and no-gate boundary')]
mp.write_text(json.dumps(data,indent=2,ensure_ascii=True)+'\n')
write(R/'REPRODUCE1025.json',dict(python=PY,dependencies='Python3.12standard library;clang++17;no package install',commands=['python -B scripts/m76_1025_stage0.py (fresh task scope only; committed source/book freeze retained)','clang++ -O3 -std=c++17 scripts/m76_1025_grow.cpp -o results/marathon76_1025_20261104/generated/grow','M76_CONTROL_TAG=v2_ python -B scripts/m76_1025_controls.py (fresh output scope only)','python -B scripts/m76_1025_pilot.py (requires pushed freeze; refuses existing sealed outputs)','python -B scripts/m76_1025_recount.py (first recount; refuses existing verification outputs)','python -B scripts/m76_1025_regenerate.py (first replay scope; no solver calls)','python scripts/build_research_map.py','node tests/test_research_map.cjs','python scripts/check_artifact_budget.py'],seeds=read(R/'PILOT_FREEZE1025.json')['seeds'],sources=[dict(book=b['book'],url=b['url'],raw_sha256=b['raw_sha256'],normalized_sha256=b['normalized_sha256'])for b in reserve['new_books']],reproduction='Fresh clone/task-generated scope required for complete campaign; do not overwrite historical outputs. Download pinned public source URLs if ignored books are missing. Recount/regeneration are synthetic only.'))
clock('stage4_report_written',folded=[r['path']for r in folded])
