"""Conditional stage closeouts, compact archive and lane1 research ledger."""
from ks1116_evaluate import *
def tidy_visible(text):
    prefixes=r'\b(full|reserves|with|Running|and|The|unshared|cover|return|the|first|strict|has|at|complete|are|range|error|is|most|contains|remains|least)(?=\d)'
    text=re.sub(prefixes,r'\1 ',text)
    text=re.sub(r'(\d{4}-\d{2}-\d{2}) T(\d{2}:\d{2}:\d{2}) Z',r'\1T\2Z',text)
    text=re.sub(r'(?<=\d) e(?=[+-]\d)', 'e',text)
    return text.replace('Urelaxation','U relaxation').replace('%correct','% correct')
def conditional(stage):
    clock(f'stage{stage}_before');p=read(R/'PILOT1116.json');assert not(p['POWERED']and p['PRICED']),'Powered branch needs its frozen census implementation'
    if stage==3:
        write(R/'EYE_CENSUS_DISPOSITION1116.json',dict(status='NOT_RUN_KSHARE_WALL',POWERED=p['POWERED'],PRICED=p['PRICED'],qualifying_cohort=p['qualifying_cohort'],FREEZE1116_created=False,Eye_reads=0,Eye_hashes=0,Eye_calls=0,Eye_parent_null_calls=0,Eye_key_counts=None,reason='Stage2doesnotendPOWEREDandPRICED. No Eye packet path is opened, hashed or passed to a solver. No certificate or plaintext claim is made.'))
    elif stage==4:
        write(R/'OWNER_GATE_DISPOSITION1116.json',dict(status='NOT_RUN_NO_ELIGIBLE_EYE_MEMBERS',fresh_gate_plants=0,fresh_gate_nulls=0,Eye_decode_calls=0,readable_Eye_text=False,owner_rule_unchanged=True,reason='No permitted Stage3census and no Eye-key member set. Diagnostic source plants do not earn gate credit. The gate is not reported as passed or failed.'))
    else:raise ValueError(stage)
    clock(f'stage{stage}_complete',Eye_calls=0);checkpoint(f'stage{stage} close unqualified conditional branch without Eye access')
def fold_final():
    old=read(R/'LEDGER_FOLD1116.json');raw=(ROOT/'notes/IDEAS.md').read_bytes();rows=[];deferred=[]
    subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True)
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        rel=str(p.relative_to(ROOT));m=re.fullmatch(r'step(\d+)_IDEAS_ROWS.md',p.name);step=m[1]if m else None
        log=subprocess.check_output(['git','log','origin/main','--format=%H %s','--grep='+step],text=True)if step else''
        closes=[v for v in log.splitlines()if re.search(r'final.*(close|deliver|report|audit)|closeout|handoff|closing',v,re.I)]
        if not closes:deferred.append(dict(path=rel,reason='No terminal close commit on origin/main; payload not read'));continue
        blob=p.read_bytes();save=G/'ledger_fold'/p.name;save.parent.mkdir(parents=True,exist_ok=True);save.write_bytes(blob)
        if blob not in raw:raw+=b'\n\n'+blob
        rows.append(dict(path=rel,pin=pin(save),final_close_commit=closes[0].split()[0]));p.unlink()
    (ROOT/'notes/IDEAS.md').write_bytes(raw)
    write(R/'LEDGER_FOLD_FINAL1116.json',dict(stage0=old,additional_rows=rows,deferred=deferred,origin_main=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()))
    return rows
def finish():
    clock('stage5_closeout_before');pilot=read(R/'PILOT1116.json');replay=read(R/'INDEPENDENT_REPLAY1116.json');seed=read(R/'SEED_REPLAY1116.json');rows=pilot['calls'];complete=[r for r in rows if r['result']['status']!='CAPPED'];caps=[r for r in rows if r['result']['status']=='CAPPED'];nullrows=[r for r in rows if r['kind']=='null'];plantrows=[r for r in rows if r['kind']=='plant'];est=[r['result']['knuth_estimated_nodes']for r in rows];knuthse=[r['result']['knuth_standard_error']for r in rows];depths=read(R/'KSHARE_WALL1116.json')['anatomy'];members=read(R/'MEMBERS1116.json')
    plant_table='|Case / true member|Status / exact key count|Found key lower bound|Nodes|Knuth tree estimate|\n|---|---|---|---|---|\n'
    for p in pilot['plants']:plant_table+=f"|{p['case']} / {p['true_uid']}|{p['search_status']} / {p['exact_key_total']if p['exact_key_total']is not None else'UNKNOWN'}|{p['found_key_lower_bound']}|{p['nodes']:,}|{p['knuth_estimated_nodes']:.6g}|\n"
    null_table='|Trial member|Complete zero-key nulls|Capped nulls|\n|---|---|---|\n'
    for n in pilot['nulls']:null_table+=f"|{n['uid']}|{n['zero_key_nulls']}/4|{sum(r['result']['status']=='CAPPED'for r in nullrows if r['uid']==n['uid'])}/4|\n"
    depth_visits=collections.Counter()
    for r in rows:
        for d in read(ROOT/r['result']['output']['path'])['profile']:depth_visits[d['depth']]+=d['visited']
    hottest=depth_visits.most_common(3)
    text=f'''# KSHARE — step 1116

No readable decoded text appeared. **KSHARE_WALL**: the exact shared-map search did not power or price the requested Eye census. There are **zero Eye ciphertext reads or hashes, zero Eye census calls, zero fresh owner-gate cases and zero Eye decoder calls**. Capped calls remain UNKNOWN for puzzle-model exclusion.

Start **2026-11-06T09:20:34Z**; 12,600 measured awake seconds maximum on this nonsleeping Mac. Every stage has a pushed checkpoint. One serial research worker and one numerical thread are used; all task bulk, sources, temporary files and caches stay under ignored generated/ks1116. The shell has no `python` alias, so commands use `/Users/vycdev/eyeloop/venv/bin/python -B`. A request to lower the own launch priority with nice was denied by the sandbox; it continued with inherited priority. No other process or system setting was changed.

The fixed model is the 40 inherited Eye-OPEN KTIER1110 U members: one common reset naming, one global 27-letter-to-three-action map, arithmetic bank, emit before update and the original933/959clock framing. Initial naming and map choices are shared by all resets. Concrete deterministic advancement is paired with the full1110multi-body origin/action/source/matching circuit and the added shared element relation action=h[letter]. First unresolved glyphs branch over legal unused bank origins; first unresolved letters branch over legal actions. Language never prunes. [SOUNDNESS1116](../results/kshare_1116_20261106/SOUNDNESS1116.md) states the exact preservation argument, gauge and difference from KCLASS1106's general SAT inversion. OPEN relaxed action choices are not keys.

Stage0 pins every selected member/arm ID and its four historical null statuses. The repaired fail-closed audit processes **4,010** accessible allowlisted administrative observations across1004and1006–1116 and reserves69book IDs before content reads. Both batch and per-blob allowlist assertions run before access, with10path tests. Running1114/1115scientific namespaces and1066protected aliases are excluded; missing descriptors are listed in RESERVATIONS1116. Freshness claims are conditional on accessible metadata. The1114pending handoff was folded only after its final close commit appeared on origin/main; later folds use the same rule.

Stage1passes **12** reduced all-map/all-naming exhaustive key-set comparisons, **4** full-size supplied-key plants, **4** independently proved impossible packets and **12** map-unshared1110U verdict comparisons. One impossible packet has a literal shared-naming witness with different maps in its two bodies but no common naming/map under exhaustive enumeration. The soundness note precedes controls. There are zero failed controls and zero control repairs. Four supplied-key plants cover4,108characters; they are implementation checks and earn no recovery credit.

The final independent supplement removes the action=h[source] loop from Shared.propagate itself and retains all other new lookahead code. It agrees with the frozen1110Urelaxation on all **16** reduced/fault packets. The original12mutant tests primarily checked the adapter by invoking the inherited circuit directly; this limitation is preserved in MAP_UNSHARED_SUPPLEMENT1116 rather than treating identical inherited calls as an independent implementation test. Production solver bytes and every frozen pilot verdict remain unchanged.

The pilot uses catalogue ranks0,5,11,16,22,27,33,39, with member IDs{','.join(str(members[i]['uid'])for i in PILOT_INDEX)}. Seeds1116200000–3draw hidden planted members, balanced random maps and random namings; trial calls receive only ciphertext and the public trial member. All64outputs are sealed and pushed before planted answers are evaluated. This is procedural separation, not operating-system blinding.

Source preflight initially found no single-book full opening tree. A pushed preplant amendment pooled the already specified fresh prose books and used each actual body length for no-double eligibility; that word-boundary pool still had no complete tree. A second pushed preplant amendment allowed arbitrary character starts, keeping every entire body one continuous normalized public prose window. No fragments were pasted, no source characters were invented and no window was selected by solver results. Fifteen text books are used as a source pool; two text URLs return404and a third source fails the minimum length rule. Those source-only skips do not make a research stage incomplete. All four final parents satisfy the36exact reset forks, all nine lengths and no adjacent ciphertext repeats, but **none matches the historical first49sharing mask**. This is a **nonqualifying diagnostic cohort**, earns zero gate credit and independently blocks Eye release. All source amendments, failed support receipts and original freezes are preserved.

Four strict1084-law synthetic-parent nulls lock each actual parent's first49cells, reset forks, every detected span and border; they preserve lengths and body histograms, prohibit adjacent repeats, change global equality and move790,791,776,763cells. No parent-text exclusion or recovery-score conditioning chooses a null. The null rule is identical for each trial member.

Across64frozen calls: **{len(complete)}complete**, **{len(caps)}capped**, **{pilot['total_nodes']:,}visited nodes**, **{pilot['total_search_seconds']:.3f}search seconds** and **{pilot['total_probe_seconds']:.3f}probe seconds**. Each call has30seconds/1,000,000nodes and four Knuth random paths, each capped at10seconds. Plant calls complete{sum(r['result']['status']!='CAPPED'for r in plantrows)}/32; null calls complete{sum(r['result']['status']!='CAPPED'for r in nullrows)}/32. Complete counts and capped lower bounds are separately recounted with exact Python integer unused-entry multiplicities; native floating totals are previews. Full per-depth profiles remain in pinned ignored outputs.

{plant_table}

True keys are retained in{sum(p['true_key_retained_in_enumerated_set']for p in pilot['plants'])}/4enumerated sets. Separate supplied-key replay accepts all four true keys; that does not replace an incomplete search or earn gate credit.

{null_table}

Strict-null complete zero-key counts by member are{','.join(str(n['zero_key_nulls'])for n in pilot['nulls'])}of4. A capped null with no found leaf is unresolved, never certified unreadable or EMPTY. Diagnostic POWERED={pilot['diagnostic_powered']}; qualifying POWERED={pilot['POWERED']}; PRICED={pilot['PRICED']}. The frozen completed-call timing projection is **{pilot['price']['forecast_seconds']:.3f}seconds** for200calls against3,000seconds, but excludes the unresolved capped-call completion costs and therefore supplies no price certificate. Including observed capped runtimes gives a separate **{pilot['price']['all_call_timing_projection_seconds']:.3f}second** projection, still without completion. Knuth estimates range{min(est):.6g}–{max(est):.6g}nodes with maximum standard error{max(knuthse):.6g}; four-path means are noisy diagnostics, not bounds. The largest explored branch depth is{max(d['maximum_branch_depth']for d in depths)}, and at most{max(d['max_consumed_cells']for d in depths)}/1,027cells are consumed in a legal explored prefix. KSHARE_WALL1116records naming-versus-map branching and domain/physical failure counts for every call. No justified under40hour completion request is issued and no queue is written.

The visited search prefix contains{sum(d['naming_branch_nodes']for d in depths):,}naming-branch nodes and{sum(d['map_branch_nodes']for d in depths):,}map-branch nodes. The busiest sampled decision depths are{', '.join(str(d)+' ('+format(n,',')+' visits)'for d,n in hottest)}. Every naming or map child copies the full circuit and recomputes its fixed point, so large branching and repeated propagation both contribute to the measured wall. These are capped-prefix profiles, not complete level censuses. Conflict learning and incremental domains are the single proposed next implementation task; a modest speedup alone would not establish affordability for the largest tree estimates.

Stage3is a completed conditional skip: no FREEZE1116, Eye packet read/hash, Eye-parent null, census, EMPTY certificate or decryption. Stage4likewise generates no fresh owner-gate plant/null and runs no Eye decode. The owner rule remains3/4fresh cases with at least98%correct, every residual certified ciphertext-equivalent, exact full reencryption and readable-free matched nulls; unique plaintext requires exact recovery. This task neither passes nor changes it.

Stage5independent literal swap-then-rotate card arrays reencrypt **{replay['keys']}reported/control/plant keys** across **{replay['characters']:,}characters**, with zero differences. Four fresh prose parents and four strict nulls, including all deterministic rejection histories, replay exactly for **{seed['characters']:,}planted characters**. Exact count/profile identities and all historical pins pass. GENERATED_MANIFEST1116binds all owned ignored files, sources, input/output receipts, binaries, dependencies, seeds and regeneration commands. Ledger/map tests and staged artifact/whitespace checks complete before the final commit.

The first seed-replay helper stopped because it compared regenerated integer book-ID dictionary keys against string keys read from JSON. The old helper is archived in ENGINEERING1116. The repaired predicate requires the exact original serialized answer bytes, and all four answers plus null histories match. No source, seed, key, solver setting or verdict changed; this is a representation check correction, not a cipher-control repair or a redrawn case.

No private fixture, scratch search, historical Eye answer, pe1115or m91_1114scientific content, long-job copy, m69queue-generated output, game/save/Steam/login, external research post/contact, installation, other-process intervention, persistent setting or power/event log is accessed. Historical sources, freezes, receipts and the owner gate remain preserved.

NEXT: Build a trail-based shared-map propagator with conflict learning, then benchmark complete synthetic key counts on continuous prose parents before another Eye census proposal.
'''
    # Keep the technical note readable without accidental fused words in prose.
    replacements={'1110multi':'1110 multi','27-letter-to-three-action':'27-letter-to-three-action','933/959clock':'933/959 clock','1004and1006':'1004 and 1006','1114/1115scientific':'1114/1115 scientific','1066protected':'1066 protected','69book':'69 book','10path':'10 path','1114pending':'1114 pending','Stage1passes':'Stage 1 passes','1110U':'1110 U','4,108characters':'4,108 characters','Stage0':'Stage 0','Stage3is':'Stage 3 is','Stage4likewise':'Stage 4 likewise','Stage5independent':'Stage 5 independent','NEXT:':'NEXT:','pe1115or':'pe1115 or','m91_1114scientific':'m91_1114 scientific','m69queue':'m69 queue'}
    for a,b in replacements.items():text=text.replace(a,b)
    # Split compact numerical tokens used by the generator into normal prose.
    text=re.sub(r'(?<=\d)(?=[A-Za-z])',' ',text)
    prose_prefix=r'\b(All|all|Across|across|Stage|stage|seeds|Seeds|ranks|IDs|before|after|over|under|in|of|for|by|exact|original|frozen|move|changes|rule|against)(?=\d)'
    text=re.sub(prose_prefix,r'\1 ',text)
    text=tidy_visible(text)
    (ROOT/'notes/KSHARE_20261106.md').write_text(text)
    folds=fold_final()
    daily='''<!-- BEGIN_DAILY_STEP1116 -->
## Daily summary — November 6, 2026, step 1116

We built an exact search that forces every message to use the same secret letter map and starting deck.
All small exhaustive comparisons, supplied-key tests and deliberately impossible examples passed.
Fresh continuous prose plants and carefully scrambled controls exposed a search tree that did not meet the required recovery and cost conditions.
No readable decoded text appeared, and the real messages stayed closed because the pilot did not qualify.
The next useful task is to reduce repeated propagation work and learn from conflicts before testing this search again on synthetic messages.
<!-- END_DAILY_STEP1116 -->

'''
    ledger=f'''<!-- BEGIN_STEP1116 -->
## Step 1116 — Exact shared-letter-map puzzle-key search

|Date / Tier 1 / ID|Hypothesis, expected observation and test|Result and numerical scope|
|---|---|---|
|2026-11-06 / Tier 1 / 1116-CONTROL|A shared map, naming and physical multi-body search must preserve exactly every tiny legal key.|PASS: 12 all-map/all-naming exhaustive sets, four full supplied-key plants, four independently proved faults including a different-body-map witness; 12 original unshared adapter comparisons plus16new-lookahead map-unshared mutant comparisons; zero repairs. [Report](KSHARE_20261106.md).|
|2026-11-06 / Tier 1 / 1116-SOURCE|Use full continuous natural-prose windows with exact resets and strict nulls.|15 fresh accessible-metadata-audited prose texts; preplant source-pool/start amendments preserved. Four exact36fork/no-double parents; 0/4 historical49mask matches, diagnostic only and zero gate credit. Null changes790/791/776/763.|
|2026-11-06 / Tier 1 / 1116-POWER|Eight spread catalogue members on four hidden-member plants and four strict1084nulls; seal64outputs before answers.|UNCLEAR / KSHARE_WALL: {len(complete)} complete, {len(caps)} capped, {pilot['total_nodes']:,} nodes; true-member returned-key retention {sum(p['true_key_retained_in_enumerated_set']for p in pilot['plants'])}/4. POWERED false; capped zero-leaf outputs remain UNKNOWN.|
|2026-11-06 / Tier 1 / 1116-PRICE|A complete40member Eye+four-null census must fit50minutes on one worker.|PRICED false: completed-only timing {pilot['price']['forecast_seconds']:.3f}s/200calls excludes unresolved costs; all-call timing {pilot['price']['all_call_timing_projection_seconds']:.3f}s still lacks completion. Knuth estimates {min(est):.6g}–{max(est):.6g} nodes are noisy diagnostics, not bounds; no justified under40h request.|
|2026-11-06 / Tier 1 / 1116-EYE-GATE|Only powered/priced qualified settings may read the Eye packet, then a fresh owner gate may release one decode.|Conditional stages closed: zero FREEZE1116, Eye reads/hashes/census/parent-null/decoder calls, zero gate plants/nulls; no readable text or model exclusion. Owner98%plus certified-equivalence rule unchanged.|
|2026-11-06 / Tier 1 / 1116-REPLAY|Every emitted key must physically reencrypt, and source/null seeds and exact totals must reproduce.|PASS: {replay['keys']} literal keys / {replay['characters']:,} characters; four prose parents / four strict nulls and histories replay, {seed['characters']:,} planted characters. Exact integer multiplicities, profile identities and historical pins preserved.|

NEXT: Build a trail-based shared-map propagator with conflict learning and measure complete synthetic key counts on continuous prose.
<!-- END_STEP1116 -->

'''
    ledger=re.sub(r'(?<=\d)(?=[A-Za-z])',' ',ledger)
    ledger=re.sub(prose_prefix,r'\1 ',ledger)
    ledger=tidy_visible(ledger)
    old=(ROOT/'notes/IDEAS.md').read_text();assert '<!-- BEGIN_STEP1116 -->'not in old;(ROOT/'notes/IDEAS.md').write_text(daily+ledger+old)
    subprocess.run([sys.executable,'-B','scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
    files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()]
    engineering=read(R/'ENGINEERING1116.json');engineering.update(status='HARNESS_FIXED_FROZEN_BYTES_IDENTICAL',answer_byte_matches=4,null_history_matches=4,resolution_check=pin(R/'SEED_REPLAY1116.json'));write(R/'ENGINEERING1116.json',engineering)
    write(R/'GENERATED_MANIFEST1116.json',dict(files=files,file_count=len(files),bytes=sum(f['bytes']for f in files),seeds=dict(plants=list(range(1116200000,1116200004)),nulls=list(range(1116250000,1116250004))),dependencies=dict(python=sys.version,platform='macOS Apple Silicon',numpy=np.__version__,compiler='clang++ -O3 -std=c++20; literal -O2 -std=c++17',workers=1,numerical_threads=1),regeneration=['/Users/vycdev/eyeloop/venv/bin/python -B scripts/ks1116_verify.py','generated/ks1116/kshare generated/ks1116/calls/control0.txt generated/ks1116/tmp/replayed_control0.json'],qualification='Verify reconstructs the frozen prose windows and strict nulls from original source bytes without a new freshness draw or network call. Exact finite/control counts and literal physical keys replay; time-capped node counts and timings need not reproduce under scheduling differences. Do not rerun mutation/checkpoint drivers just to verify the archive.',scripts=[pin(p)for p in sorted((ROOT/'scripts').glob('ks1116_*'))]))
    clock('stage5_complete',keys=replay['keys'],characters=replay['characters'],Eye_calls=0)
    write(R/'FINAL_VALIDATION1116.json',dict(status='PASS',map_build=True,map_tests=11,independent_literal_replay=pin(R/'INDEPENDENT_REPLAY1116.json'),seed_replay=pin(R/'SEED_REPLAY1116.json'),recount=pin(R/'RECOUNT1116.json'),owned_helpers_finished=True,Eye_reads=0,Eye_hashes=0,owner_gate_unchanged=True,artifact_and_whitespace='Executed on the staged final changes by checkpoint; command must succeed before commit.'))
    checkpoint('stage5 final report literal replay seed recount manifest ledger and map checks',extra=['notes/IDEAS.md','research-map.html',*[r['path']for r in folds]])
if __name__=='__main__':
    if sys.argv[1]=='finish':finish()
    elif sys.argv[1]=='polish':
        clock('stage5_report_polish_before')
        p=ROOT/'notes/KSHARE_20261106.md';p.write_text(tidy_visible(p.read_text()))
        p=ROOT/'notes/IDEAS.md';s=p.read_text();end=s.index('<!-- END_STEP1116 -->')+len('<!-- END_STEP1116 -->');p.write_text(tidy_visible(s[:end])+s[end:])
        subprocess.run([sys.executable,'-B','scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
        m=read(R/'GENERATED_MANIFEST1116.json');m['scripts']=[pin(p)for p in sorted((ROOT/'scripts').glob('ks1116_*'))];write(R/'GENERATED_MANIFEST1116.json',m)
        clock('stage5_report_polish_complete',scientific_results_unchanged=True)
        checkpoint('polish final report spacing with unchanged frozen results and passing map checks',extra=['notes/IDEAS.md','research-map.html'])
    else:conditional(int(sys.argv[1]))
