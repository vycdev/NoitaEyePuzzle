"""Final scoped report, lane1 ledger integration and compact delivery receipts."""
from gr1029_common import *
def prose_spacing(text):
 words='past in is conservative adds committed and Eight English Finnish Later first takes inside are stays same reached version priced costs finite order There selected on Arm arm with least profile Profile versus paths true paths minimum pooled selected exposed after any before counts physical reported source native B D Step step Tier1 surviving expected all'.split()
 text=re.sub(r'\b('+ '|'.join(sorted(set(words),key=len,reverse=True)) +r')(?=\d)',r'\1 ',text)
 text=re.sub(r'(?<=\d)(?=[A-Za-z])',' ',text)
 text=text.replace('ArmB','Arm B').replace('ArmD','Arm D').replace('selectedB','selected B').replace('selectedD','selected D').replace('selectsB','selects B').replace('selectsD','selects D')
 text=re.sub(r',(?=\d{4}\b)',', ',text).replace(',D=',', D=')
 return text
clock('closeout_start')
e=read(R/'ENGINE1029.json');s=read(R/'ARM_SELECTION1029.json');rec=read(R/'RECOUNT1029.json');an=read(R/'ANATOMY1029.json');source_join=read(R/'SOURCE_JOIN_ANATOMY1029.json');assert rec['status']=='PASS'
assert not s['power_pilot_admitted'],'Conditional pilot/gate closeout requires its actual results; do not replace them with this early-stop report.'
next_task='Test a source-aware opening score that resets context at declared source joins and counts each shared segment once, on the exposed 1025 plants before any fresh pilot.'
# All stage boundaries are explicit; no failed development screen is a new gate.
reason='Neither frozen arm retains/visits the true opening past8letters/body in at least2of4 exposed plants.'
write(R/'DISPOSITION1029.json',dict(status='STOP_EXPOSED_DEPTH',reason=reason,selected_arm=s['selected_arm'],counts_past8=s['counts_past8'],fresh_power_plants=0,power_calls=0,p1_calls=0,gate_plants=0,gate_calls=0,eye_calls=0,eye_null_calls=0,readable_complete_messages=0,owner_gate='98%plus proven ciphertext equivalence remains unchanged; no gate was admitted or run.',depth_eye=None,depth_eye_null=None,scope='Unrun Eye depths are unavailable. Empty finite beams and capped discrepancy searches provide no family exclusion.'))
write(R/'REQUEST_DRAFT_1029.json',dict(status='NO_GO_EXPOSED_DEPTH_FAILURE',submitted=False,reason=reason,selected_arm=s['selected_arm'],engine=pin(R/'ENGINE1029.json'),protocol=pin(R/'ARM_FREEZE1029.json'),packet_expected_sha256=read(OLD/'EYE_RUN1025.json')['packet_expected_sha256']if(OLD:=ROOT/'results/marathon76_1025_20261104')else None,eye_null_seed_law='1029900000+4*j+i, never instantiated',eye_machine_minutes=40,authorized_eye_remainder=0,kill_rule='Do not instantiate any Eye/null call or gate until a new fresh power pilot and frozen owner gate pass. Do not resume sealed/capped exposed calls as fresh evidence.',resume_rule='New owner/orchestrator task and new protocol; keep current seals and grades unchanged. Long-job paths untouched.'))
# Fold all handoffs present in this checkout; refresh from shared main before
# invoking closeout so newly landed1027/1028 rows are included.
ledgerpath=ROOT/'notes/IDEAS.md';ledger=ledgerpath.read_text();folds=read(R/'HANDOFFS1029.json')['folded']if(R/'HANDOFFS1029.json').exists()else[]
for path in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
 marker='## Folded completion handoff — '+path.stem
 text=path.read_text();rebased=re.sub(r'\]\(\.\./([^()]+\.md)\)',r'](\1)',text)
 if marker not in ledger:ledger+='\n\n'+marker+'\n\n'+rebased.rstrip()+'\n'
 reports=[str((path.parent/target).resolve().relative_to(ROOT))for target in re.findall(r'\]\((\.\./[^()]+\.md)\)',text)]
 row=dict(path=str(path.relative_to(ROOT)),sha256=sha(path),summary=text.split('\n\n')[0],reports=reports)
 if not any(f['path']==row['path']for f in folds):folds.append(row)
 path.unlink()
for fold in folds:
 if not fold.get('reports'):
  prior=subprocess.check_output(['git','show','HEAD:'+fold['path']],text=True)
  fold['reports']=sorted(set(re.findall(r'\bnotes/[A-Za-z0-9_]+\.md',prior)))
write(R/'HANDOFFS1029.json',dict(folded=folds,scope='Prose/rows preserved; relative report links rebased for IDEAS. Documentation integration only; no replay, regrading, exclusion or gate credit transferred.'))
rows=['|Plant|Alphabet|B true depths by body|B last true rank|D true depths by body|D last true rank|B null end|D null end|','|---:|---|---|---:|---|---:|---|---|']
short=[]
for i in range(4):
 b=next(g for g in s['grades']if g['case']==i and g['arm']=='B');d=next(g for g in s['grades']if g['case']==i and g['arm']=='D')
 bn=b['null']['summary'];dn=d['null']['summary'];rows.append(f"|{i}|A{b['A']}|{','.join(map(str,b['true_body_depths']))}|{b['true_rank']}|{','.join(map(str,d['true_body_depths']))}|{d['true_rank']}|{bn['status']}, depth {bn.get('complete_depth','unavailable')}, {bn.get('retained','unavailable')} retained|{dn['status']}, {dn.get('max_events','unavailable')} events visited, pending work|")
 short.append(f"plant{i}:B{b['true_uniform_depth']}(rank{b['true_rank']}),D{d['true_uniform_depth']}(rank{d['true_rank']})")
null_empty_B=sum(g['arm']=='B'and g['null']['summary']['status']=='EMPTY'for g in s['grades']);null_empty_D=sum(g['arm']=='D'and g['null']['summary']['status']=='EMPTY'for g in s['grades'])
body='\n'.join(rows)
report=f'''# GROW2 incremental shared-prefix engine — step1029

No complete readable message was recovered. **The engine passes; the exposed arm comparison stops at its frozen depth gate.** Arm **{s['selected_arm']}** is selected, but neither arm reaches past8letters per body in2of4plants. No fresh power plant, P1 completion, owner gate, Eye or Eye-parent-null call is admitted.

Start **2026-11-04 20:43:29UTC**, lane1. Every elapsed UTC second is charged on the owner-declared never-sleep Mac. The tighter budget is210machine minutes including20for closeout, within the four-hour awake ceiling. CLOCK1029 records stage/call starts. One serial numerical worker handles the final controls, all8prices and all16frozen arm calls. Two early development controllers had a conservative0.362416-second possible overlap; RESOURCE_DEVIATION1029 discloses it and adds60seconds to the charge. At most2numerical children existed during that deviation; it is not presented as compliance with the task's one-worker development rule. Final performance evidence was remeasured serially. All owned workers finish.

## Pins and source freshness

PINS1029 authenticates the unchanged1025grower, origin-to-site oracle and E1/W1-mask-preserving null builder, PILOT1025 inputs/seals, MODELS1013 score/action assets,1023grader,1019P1binary and committed959framing metadata. The expected Eye hash comes from committed metadata only; no Eye payload is read or hashed. Sources and models in lane3 stay read-only. The long job, its copy and its paths are untouched.

The audit reads **31,761 committed metadata files and1,346explicit ID-list fields** across all15lane heads plus fetched shared main, including1004and1006–1028 reservations and used_ids fields. Eight1025reserved, never-planted books are retained: English56602/56603/56605/56608 and Finnish57727/54306/71137/56125. Later1026/1027/1028 inventory fields reflect these existing reservations; there are no foreign actual-source descriptors for those IDs. RESERVATIONS1029 records each reflection and its committed metadata hash. No fresh source is planted in this step.

## Engine, price and exactness

The profile runs the unchanged1025 numerical logic for its first3waves. It takes13.222807seconds, with3.546941seconds inside15,194,736closure calls and0.457938seconds selecting action tables. These nested timer measurements include instrumentation overhead. The remaining time includes large child copies/preparation and ranking; it is not falsely assigned to a measured function.

GROW2 retains each node's full surviving keyword set and evaluates a child only from that parent set. Physical body traces are cached by the exact keyword and letter prefix, independently of other bodies' naming constraints. Each body starts from its own reset deck. An exact sparse fast case applies only when every body's next ciphertext label is unbound; then the full fixed point has no more forced moves and only the new naming binding must be checked. Otherwise the engine merges known physical constraints and runs full-message forced propagation. The general incremental state cache is bounded at64MiB; the body tables are bounded separately. Packet epochs prevent cross-packet reuse. Direct-map cache hits compare the complete keyword and prefix, never just the hash.

The beam tests prospective children in frozen score/code order and stops once its8192legal retained children outrank every unexamined option. This yields exactly the old retained frontier; it does not pretend to count all discarded legal children. `rank_bounded_unexamined` records this skipped work.

**All8old completed-wave outputs match in retained codes and keyword counts**, with score agreement to serialization precision. Minimum native completed-wave speedup is **{e['minimum_speedup']:.3f}×**; pooled speedup is **{e['aggregate_speedup']:.3f}×**. The final serial timings are1.29–1.87seconds per case, versus the old20–195seconds (ENGINE1029 gives exact values). The priced frontier stays8192; no width is tuned after truth comparisons.

Controls reproduce all12reduced complete prefix sets by exhaustive physical enumeration. Every intermediate keyword set equals both unchanged1025propagation and the independent origin-to-site oracle. All4exposed true keywords survive every event prefix and all33uniform lengths0..32. Exhaustive brute force selects the three fault packets before engine tests: dropping a surviving keyword, reusing stale results across a reset packet, and omitting a body reset each changes the oracle result and is caught. The LDS arm independently enumerates the same12complete reduced sets. These are implementation controls, not recovery or owner-gate credit.

Development history is preserved: a correct first cache reached3.53×; a physical-trace version4.74×; one faster hash-only lookup was caught by the old-output equality check and rejected; exact tags, sparse fixed-point handling and direct short-trace reads then yielded the final validated engine. No fresh plant, gate or Eye input was used in these corrections.

## Frozen arm comparison

Both arms, their score, budgets and selection rule are frozen before calls. B is the priced8192-prefix beam. D is complete language-ordered limited-discrepancy DFS: best next letter costs0, every other letter costs1, with increasing exact discrepancy bands over a finite32-letter/body tree. D carries per-keyword parent propagation states; its general path has different copying costs from B's sparse frontier path. The score remains the frozen order5 sum over all body letters, counting a copied opening once per body. It is a heuristic, not a normalized joint likelihood for the manufactured copied-window source.

There are16serial exposed calls at300seconds each maximum: four old plants and four matched nulls under each arm. All outputs are sealed before evaluator truth ranks. This is one-executor procedural separation, not independent-human or OS-enforced blindness. The pre-call evaluator supplement corrects collection of both arm grades without changing the rule or any search setting.

Arm{ s['selected_arm'] } wins the frozen comparison: paired depth wins are B={s['wins']['B']},D={s['wins']['D']}. B exceeds8letters/body on{s['counts_past8']['B']}/4plants; D does so on{s['counts_past8']['D']}/4. The rule requires at least2/4for some arm. B null frontiers empty on{null_empty_B}/4; D empty on{null_empty_D}/4. A capped D call with0completed leaves has pending search work and is never called an empty frontier.

{body}

“True depth” is the largest verified true logical prefix reached in completed beam waves or D visits, summarized by each body's supplied length. B rank is among retained prefixes at that event depth. D rank is among unique legality-verified visited prefixes at that same event depth; it is not a global breadth rank or an exhaustive frontier. ARM_SELECTION1029 has every event's true rank, frontier/visited-set size and null survival, including unvisited/censored depths. ANATOMY1029 gives first beam loss, pre-legality score rank and D discrepancy requirements. Language ordering or finite search loses/delays the true branch; the true card keyword itself passes all supplied-prefix checks. No discarded candidate is re-searched to manufacture a rank. A separate post-seal provenance annotation places{source_join['aligned_cases']}/{source_join['total_cases']}first beam losses at source-window starts, where the frozen score still carries context across a manufactured join. This is descriptive evidence about the source/scorer mismatch; no alternative score is tested here.

## Boundary, recount and delivery

The exposed depth stop is scientific outcome, not a missing implementation or external-data blocker. Stage3fresh power, Stage4owner gate and the conditional Eye run are **NOT_ADMITTED**. The conditional fresh-pilot/P1 wrapper is prepared but unused; no power/gate protocol is claimed to have passed. The existing owner98%-plus-certified-equivalence rule is unchanged. All grown Eye and Eye-null depths are unavailable because no such run occurred. REQUEST_DRAFT_1029 is an unsubmitted NO_GO record, with hashes, uninstantiated1029900000+4*j+i null seeds and kill/resume limits; it contains no authorized remainder.

Independent recount authenticates **{rec['all_native_calls']}native growth calls**, including development and deliberately faulty controls, with {rec['primary_calls']} primary final-engine calls. It checks{rec['surviving_prefix_occurrences_checked']}reported surviving-prefix occurrences and{rec['score_checks']}scores, then independently replays **{rec['distinct_physical_prefix_keyword_replays']}distinct prefix/keyword witnesses** with zero physical-position propagation failures. Repeated occurrences are authenticated and deduplicated for replay. Full keyword-set equality at every reduced/true-path control remains separately authenticated against both consumers. Deliberately corrupted controls and rejected development versions are counted and sealed, not accepted as surviving prefixes. All four inherited null certificates are independently recertified, including the E1/W1mask, histograms, all opening forks, copied isomorphs, fixed borders, no doubles and change floors. Every historical scientific pin is unchanged. All primary calls emit0complete keys. Another{rec['consumer_verification_native_calls']}batched consumer calls and1baseline profile call are separately authenticated; they are not silently omitted from the call census.

Bulk packets, frontier streams, binaries, caches and replay outputs stay ignored under this task's generated directory; GENERATED_MANIFEST1029 and REPRODUCE1029 identify them. Lane1folds every pending handoff present at close with prose/rows preserved and report links rebased, preserving other lanes' scopes without transferred recovery credit. IDEAS receives Tier1rows and a five-sentence non-specialist summary; the existing map node and short brief are updated. No new AGENTS Completed section is added. No private fixture, broad scratch search, game/save/login, package/global install, contact/external research post, other-process intervention, system/power-setting change or power/event-log access occurs.

NEXT: {next_task}
'''
# Keep numbers and ordinary prose readable without altering formal identifiers.
report=re.sub(r'(?<=\d)(?=[A-Za-z])',' ',report)
report=re.sub(r'\b(the|The|all|All|both|with|including|within|Arm|arm|Step|step|lane|Lane|B|D|at|least|most|requires|exceeds|on|through|lengths|calls|every|its|old|new|final|unchanged|into|plus|only|maximum|of)(?=\d)',r'\1 ',report)
report=prose_spacing(report).replace('UTCsecond','UTC second')
(ROOT/'notes/GROW_ENGINE_20261104.md').write_text(report)
daily=f'''## Daily summary — November 4, 2026 (UTC), step1029

The new puzzle engine checks shared guessed beginnings much faster while preserving the previous legal possibilities.
It passed the exact controls and was at least {e['minimum_speedup']:.2f} times faster on all eight old plant and null cases.
The beam and language-ordered searches were compared on the four exposed test messages, but neither met the required opening-depth rule.
No complete readable message was recovered, so no fresh power test, owner recovery gate or Eye search was allowed.
The next task is to test whether respecting the source joins and counting each shared segment once keeps the correct beginning in the search.

'''
block=f'''<!-- BEGIN_STEP1029 -->
## Step1029 — GROW2 incremental shared-prefix legality

|Date/tier/ID|Hypothesis and expected observation|Test|Result and scope|
|---|---|---|---|
|2026-11-04/Tier1/1029-engine|Shared body-prefix state and parent keyword survivors reduce GROW cost without changing legal openings.|Profile1025;12exhaustive reduced sets; every intermediate keyword set versus1025and origin-to-site oracle;4true paths0..32;3preselected fault packets;8equal-output prices.|UNCLEAR for decoding / PASS implementation: minimum{e['minimum_speedup']:.3f}x, pooled{e['aggregate_speedup']:.3f}x. No recovery/gate credit. Hash-only development cache rejected before final controls.|
|2026-11-04/Tier1/1029-arms|A priced beam or complete language-ordered discrepancy search retains true openings far enough for a fresh pilot.|Frozen B(width8192)/D(increasing bands),16exposed plant/null calls,300seconds each; all outputs sealed before truth ranks.|UNCLEAR / STOP_DEPTH: selected{s['selected_arm']}; past8letters B{s['counts_past8']['B']}/4,D{s['counts_past8']['D']}/4; null empty B{null_empty_B}/4,D{null_empty_D}/4. No fresh power/gate/Eye calls; finite pruning/caps UNKNOWN for exclusion.|
|2026-11-04/Tier1/1029-recount|Saved output witnesses obey independent physical puzzle propagation.|All call seals/statuses, scores/ranks, four null certificates, every distinct final-engine surviving prefix/keyword witness.|UNCLEAR for solving / PASS control: {rec['all_native_calls']}growth calls authenticated;{rec['distinct_physical_prefix_keyword_replays']}physical prefix replays,0failures,0complete keys/readable messages.|

[Report](GROW_ENGINE_20261104.md);[engine](../results/grow2_1029_20261104/ENGINE1029.json);[arm comparison](../results/grow2_1029_20261104/ARM_SELECTION1029.json);[recount](../results/grow2_1029_20261104/RECOUNT1029.json).

NEXT: {next_task}
<!-- END_STEP1029 -->
'''
block=prose_spacing(block);daily=prose_spacing(daily)
ledger=re.sub(r'<!-- BEGIN_STEP1029 -->.*?<!-- END_STEP1029 -->\n?','',ledger,flags=re.S)
ledger=re.sub(r'^## Daily summary — November4,2026\(UTC\), step1029\n.*?(?=\n## |\Z)','',ledger,flags=re.S)
ledger=re.sub(r'<!-- BEGIN_DAILY_STEP1029 -->.*?<!-- END_DAILY_STEP1029 -->\n?','',ledger,flags=re.S)
ledgerpath.write_text('<!-- BEGIN_DAILY_STEP1029 -->\n'+daily+'<!-- END_DAILY_STEP1029 -->\n'+block+'\n'+ledger.lstrip())
# Update the existing free-naming branch, retaining every historical scope.
map_path=ROOT/'data/research-map.json';data=json.loads(subprocess.check_output(['git','show','HEAD:data/research-map.json'],text=True));node=next(n for n in data['nodes']if n['id']=='short-rule-free-naming-crib')
for field in['description','observed','limits']:
 node[field]=re.sub(r' Step ?1029:.*$','',node[field],flags=re.S)
node['description']+=' Step1029: incremental shared-prefix GROW2 and a priced beam versus complete language-ordered discrepancy search on exposed 1025 plants.'
node['observed']+=f" Step1029: engine controls pass12sets/4truepaths/3faults; all8old completed-wave outputs match with minimum{e['minimum_speedup']:.3f}x and pooled{e['aggregate_speedup']:.3f}x speedup.16exposed B/Dcalls select{s['selected_arm']}, past8letters B{s['counts_past8']['B']}/4,D{s['counts_past8']['D']}/4; null-empty B{null_empty_B}/4,D{null_empty_D}/4. STOP_DEPTH;0fresh power/gate/Eye calls. Independent{rec['distinct_physical_prefix_keyword_replays']}prefix/keyword replays pass; no readable complete text."
node['limits']+=' Step1029: Exposed arm selection earns no fresh recovery credit. D ranks count visited legal prefixes rather than an exhaustive breadth frontier; caps remain pending. Copied-prefix letters are still scored once per body. No Eye payload read/hash/fit; unrun grown Eye/null depths unavailable. A0.362416s early development overlap is disclosed and charged60s; final benchmarks and arm calls are serial.'
node['next']=next_task
for label,path in [('Step1029GROW2engine and scope','notes/GROW_ENGINE_20261104.md'),('Step1029frozen exposed arms','results/grow2_1029_20261104/ARM_SELECTION1029.json'),('Step1029independent prefix replay','results/grow2_1029_20261104/RECOUNT1029.json')]:
 if not any(x['path']==path for x in node['evidence']):node['evidence'].append(dict(label=label,path=path))
for fold in folds:
 node['limits']+=' Folded completion handoff '+Path(fold['path']).stem+': '+fold.get('summary','Its reported scope is preserved in IDEAS.')+' No recovery credit is transferred to GROW2.'
 for report_path in fold.get('reports',[]):
  if not any(x['path']==report_path for x in node['evidence']):node['evidence'].append(dict(label='Folded '+Path(fold['path']).stem,path=report_path))
for field in ['description','observed','limits']:
 parts=re.split(r'( Step ?1029:)',node[field],maxsplit=1)
 if len(parts)==3:node[field]=parts[0]+prose_spacing(parts[1]+parts[2])
data['updated']='2026-11-04';map_path.write_text(json.dumps(data,indent=2,ensure_ascii=True)+'\n')
fold_brief=' '.join('Folded ['+Path(f['path']).stem+']('+p+'): '+f.get('summary','Scope preserved in ledger.')for f in folds for p in f.get('reports',[]))
(ROOT/'README.md').write_text(prose_spacing(f'''# Noita Eye Messages

**Step 1029: GROW2 engine passes; opening search stops at the exposed depth gate. No readable Eye text.**

Exact cached propagation is at least {e['minimum_speedup']:.2f} times faster across all eight old completed-wave cases. The frozen beam/discrepancy comparison selects{s['selected_arm']}, but neither reaches the true opening past eight letters per body on two of four plants. No fresh power test, owner gate or Eye run is admitted; caps and finite pruning remain unresolved for the cipher family.

Details: [report](notes/GROW_ENGINE_20261104.md),[engine](results/grow2_1029_20261104/ENGINE1029.json),[arm comparison](results/grow2_1029_20261104/ARM_SELECTION1029.json),[recount](results/grow2_1029_20261104/RECOUNT1029.json),[ledger](notes/IDEAS.md),[research map](research-map.html). Other lanes' completion handoffs retain their own limits in the ledger.\n\n{fold_brief}

NEXT: {next_task}
'''))
# Manifest only owned generated data; never traverse another lane or scratch.
files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()]
write(R/'GENERATED_MANIFEST1029.json',dict(files=files,scope='Owned generated data only; no other-clone writes. Sealed inputs/outputs are preserved; capped search counts are timing-dependent on regeneration.'))
write(R/'REPRODUCE1029.json',dict(python=PY,dependencies=['Python3.12standard library','clang++17ornewer','pinnedMODELS1013/A4actionassets','unchanged1019P1binary unused after depth stop'],commands=['python scripts/gr1029_stage0.py','python scripts/gr1029_profile.py','clang++ -std=c++17 -O3 scripts/gr1029_engine.cpp -o results/grow2_1029_20261104/generated/grow2_v6','python scripts/gr1029_build_consumers.py','python scripts/gr1029_fault_packets.py','python scripts/gr1029_controls.py','python scripts/gr1029_benchmark.py','python scripts/gr1029_arms.py freeze','python scripts/gr1029_arms.py run','python scripts/gr1029_build_replay.py','python scripts/gr1029_anatomy.py','python scripts/gr1029_recount.py','python scripts/gr1029_close.py'],regeneration='Use a new owned generated directory or verify existing seals; never overwrite sealed outputs. Exact control/price prefix sets are deterministic; capped exposed-search counts depend on measured runtime. Old1025packets/seals and model assets are pinned; no fresh source draw or Eye input is needed.',seeds='1029xxxxxx for new development controls;1025seeds only for mandated replay of old exposed plants; Eye1029900000+4*j+i never instantiated.'))
now=dt.datetime.now(dt.timezone.utc);seconds=(now-START).total_seconds()
write(R/'ACCOUNTING1029.json',dict(start_utc=START.isoformat(),utc=now.isoformat(),awake_seconds=seconds,extra_conservative_seconds=60,charged_machine_minutes=(seconds+60)/60,limit_machine_minutes=210,reserved_closeout_minutes=20,awake_limit_hours=4,numerical_workers_primary=1,brief_development_overlap=pin(R/'RESOURCE_DEVIATION1029.json'),helpers_remaining=0,clock_basis='All elapsedUTCseconds charged under ownernever-sleep contract; no power/event-log audit.'))
clock('closeout_documentation_complete')
