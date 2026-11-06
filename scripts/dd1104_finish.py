"""Compact final report, owned ledger handoff and ignored-artifact manifest."""
from dd1104_common import *
import importlib.metadata
NOTE=ROOT/'notes/DECKDOMAIN_20261106.md';PENDING=ROOT/'notes/pending/step1104_IDEAS_ROWS.md'

def main():
 awake=clock('stage5_closeout_before');pilot=read(R/'PILOT1104.json');eye=read(R/'EYE_DOMAIN1104.json');recount=read(R/'RECOUNT1104.json');replay=read(R/'SEED_REPLAY1104.json');control=read(R/'DOMAIN_CONTROLS1104.json');res=read(R/'RESERVATIONS1104.json')
 assert all(read(R/p)['status']=='PASS'for p in ['RECOUNT1104.json','SEED_REPLAY1104.json','CORE_REPLAY1104.json','PRESERVATION1104.json'])
 source=[]
 for i in range(4):
  x=read(G/f'answers/pilot{i}.json');source.append(dict(case=i,recipe=x['recipe']['name'],seed=x.get('seed',1089010200+i),book=x.get('book'),role='exposed_development_only',fresh_gate_credit=False))
 write(R/'SOURCE_USAGE1104.json',dict(used_ids=sorted({x['book']for x in source}),books=source,new_book_downloads=0,reserved_pool_used_ids=[],fresh_gate_plants=0,qualification='Fresh exposed seeds use already-public development books. No new book or source-freshness recovery-gate claim; the160candidate reservation remains unused.'))
 core_rows=read(ROOT/read(R/'CORE_REPLAY1104.json')['artifact']['path'])['rows'];parent=[r for r in eye['rows']if r['packet']=='Eye'];sizes={r['recipe']:r['origin_set_sizes']for r in core_rows if r['packet']=='Eye'}
 ctab='\n'.join(f"|{r['recipe']}|EYE_DOMAIN_DEAD|"+'; '.join(f"{['E1','W1','E2','W2','E3','W3','E4','W4','E5'][q['body_index']]}[{q['position']}]={q['glyph']}"for q in r['core']['facts'])+f"|{sizes[r['recipe']][0]} / {sizes[r['recipe']][1]}|"for r in parent)
 ptab='\n'.join(f"|{r['recipe']}|{r['case']} {r['kind']}|{r['summary']['status']}|{sum(r['summary']['naming_domain_sizes'])}|{r['summary']['position_pairs']['total']}|"for r in pilot['power'])
 ltab='\n'.join(f"|{r['case']} {r['kind']}|{r['complete']}|{r['capped']}|{r['domain_empty']}|{r['mean_leaf_seconds']:.6f}|"for r in pilot['leaves'])
 commits=subprocess.check_output(['git','log','--format=%h %s','--','scripts/dd1104_common.py',str(R.relative_to(ROOT))],text=True).strip()
 text=f'''# Whole-message legality domains for the 1086 decks — step 1104, lane 2

No readable text appeared. **All six admitted recipes are EYE_DOMAIN_DEAD**, each with a two-fact, deletion-minimal F3 core. The four strict Eye-parent nulls also die for every recipe. This exactly excludes these recipes under the 933 framing; it supplies no preference for a cipher, significance claim, new recovery gate, or Tier 2 promotion.

Start **2026-11-06T04:49:06Z**; hard cap **12,600 measured awake seconds**. This nonsleeping Mac charges all elapsed time. Stage 0 completed at 310.556 seconds, the domain freeze at 364.567, Stage 2 at 855.400, and the Eye census at 914.022. Closeout begins at {awake:.3f} seconds. At most two research workers run, each with one library thread. The Stage 0 metadata audit and synthetic control construction overlap; the Stage 0 snapshot includes the completed controls. No fresh source or Eye input was used during that overlap. The separately pushed DOMAIN1104 freeze precedes Stage 2, and the separately pushed EYE_LEGALITY_FREEZE1104 precedes the sole raw Eye read.

## Settled legality verdicts

Positions are zero-based after dropping the conventional opening header, in E1/W1/E2/W2/E3/W3/E4/W4/E5 order. Every body resets to the same unknown deck. These are observed glyph equalities, not guessed source letters.

|Recipe|Verdict|F3 core|Possible origin-site counts at the two facts|
|---|---|---|---:|
{ctab}

Each pair of origin-site sets is disjoint. A fixed glyph has only one initial card site under a bijective naming, so no source sequence, initial naming or legal action history can realize both facts. For H27 the reachability union permits either action independently at every step, which includes every fixed 27-bit source-class map; the contradiction therefore excludes all such maps too. These are **new F3 facts**, not the earlier F or F2 clock assumptions. The first common pair uses E3[5]=E4[9]=2; the shifted-bank pair uses E1[1]=W4[71]=5.

The independent checker constructs literal physical card-array reachability, then independently reconstructs card-position reachability under inverse public actions. It agrees on all **30** Eye/null cores, **60** occurrence facts and **60** single-deletion physical witnesses. Each one-fact remainder admits a physical card path under a fixed public parity map, plus a bijective naming completion. This is deletion-minimality of the selected fact core, not a claim that deleting one cell repairs the whole Eye packet. Exact sets and witnesses are retained under CORE_REPLAY1104 and its ignored artifact.

Every Eye-parent null is dead under all six recipes: **24/24** null recipe calls, alongside **6/6** Eye calls. Seeds 1104300000–1104300003 change 411, 402, 426 and 387 cells respectively, preserving the strict 1084 law. All four packets and rejection histories replay exactly. Nulls dying alike means legality shared with that null law, not evidence for a cipher. Some nulls acquire earlier two-fact cores; no null was selected or redrawn from a domain result.

The Eye domain calculations total {sum(r['domain_summary']['seconds']for r in parent):.3f} seconds; all 30 domain calculations total {sum(r['domain_summary']['seconds']for r in eye['rows']):.3f} seconds, excluding independent core extraction and replays. Every full domain histogram and failure record is retained. PORT10 has **zero surviving opening pairs**, since the crib-free parent is already impossible. No Eye naming branch, naming selection, selector, language score or source-text output ran.

## Solver and proof

The production checker uses the unchanged 1086 public bank/action recipes. It follows initial origin sites through the exact conjugated swap circuit, with an origin domain for every deck component and a source-letter/action domain at every ciphertext position. Equal observed prefixes share the deterministic reset path. Each observed position keeps the surviving (initial origin site, source-letter) pairs; H27 retains its shared unknown source-class bits.

A single naming variable N_g maps each of all 83 glyphs, including unobserved glyphs, to an initial site. Exact bipartite matching checks Hall feasibility and removes precisely the edges absent from every perfect matching, using alternating-cycle components. Local transition, source/action, observation and naming constraints iterate to a fixed point. DOMAIN_SOUNDNESS1104 was written before the controls: every deletion lacks support in a necessary exact local relation, so every complete legal physical witness survives. EMPTY is a proof; OPEN is a necessary relaxation, not an assertion of complete deck feasibility or a selected key.

The exact seeded leaf circuit changes coordinates to inverse naming and origin components. It enforces every original swap, observation and all-different relation, and excludes whole source vectors one at a time, just as 1099. The frozen five-second cap includes domain conditioning and CP model setup. Only COMPLETE class sets could be ranked by unchanged SELECTOR1076; all caps remain UNRESOLVED. No language prior prunes legality. SELECTOR1076 is pinned but never invoked here, and A27 v3 remains report-only and unused.

DOMAIN1104 binds the source, checked-hash bytecode executable, Python interpreter and controls. Stage 2 and Stage 3 load that authenticated bytecode. The executable and all pinned sources remain unchanged. The retained copied original-circuit and selector adapters are reference files; the production census uses dd1104_seeded.py.

## Synthetic controls

The frozen reduced positive matrix is n=7/8 crossed with TOPDECK/PORT10/BANK2 and two seeds per cell: **12** complete physical naming enumerations. Three independently impossible shared-site faults add three more complete enumerations. Together these examine **{control['total_physical_namings']:,}** physical namings. Every legal witness's source, action, naming and every origin component remains in the fixed point; EMPTY agrees with the finite census in all 15 packets. The reduced recipes retain distinct banks/ports modulo n. They are explicit reduced analogues, not full-size recovery claims.

Four full-size plants—PORT10, TOPDECK, BANK2 and H27, **4,108 characters**—pass with hidden naming and again with the full key supplied. Truth remains in every domain. Four proven-premise faults all return EMPTY: a one-cell replacement producing a repeated glyph in disjoint first-two occupied banks; wrong parity pair; wrong bank site; and mismatched shared position. Every premise was saved before its domain call. Disabling matching admits the shared-site fault, as required. Another **128** arbitrary small matching graphs agree edge-for-edge with complete permutation enumeration. The exact seeded circuit's nine-pair class unions agree with all 12 reduced physical class sets.

## Power, pruning and price

The required four synthetic plants are the two already-exposed 1099 PORT10 plants and two fresh exposed TOPDECK/BANK2 source/key draws. The latter use already-public development books, not fresh recovery-gate books. Every packet has its strict 1084 null. **Plants killed: 0/4. Nulls killed: 4/4.** No new source book was downloaded or used for a gate.

|Recipe|Packet|Domain|Sum of naming-domain sizes|Surviving position pairs|
|---|---|---|---:|---:|
{ptab}

PORT10 retains **88/729** opening pairs on plant 0 and **63/729** on plant 1: exact exclusions **641/729 (87.929%)** and **666/729 (91.358%)**. Both true pairs survive. These exclusions also rigorously exclude at least those shares of all 27^9 nine-letter paths. All **128/128** frozen uniform nine-letter samples per plant and per null are rejected. The observed sample exclusion is 100%, not an exact zero-survivor census; the per-packet Wilson 95% upper retained fraction is **2.914%**, and no simultaneous confidence bound is claimed. True nine-letter plants are separately preserved by the whole-witness controls.

The unchanged random 180-pair sample is rerun on both PORT10 plants and both strict nulls, plus each exposed true pair as a separate diagnostic. Results:

|Packet|COMPLETE /180|Capped /180|Domain EMPTY /180|Mean leaf seconds|
|---|---:|---:|---:|---:|
{ltab}

**{recount['complete_random_calls']}/720 = 95.556%** random calls complete, versus 12/720 completed EMPTY calls in 1099. All completed calls here are EMPTY, and all capped calls emit zero classes. Both exposed true leaves remain UNRESOLVED at five seconds; no complete global top-1, character accuracy or selector discrimination is claimed. Including the diagnostic true pairs there are **724** calls, of which 690 complete and 34 cap.

The frozen extrapolation is **{pilot['one_parent_four_null_729trees_two_workers_seconds']:.3f} seconds = {pilot['one_parent_four_null_729trees_two_workers_seconds']/60:.3f} minutes** for one parent plus four strict-null 729-leaf trees at two workers, using the maximum observed parent/null per-leaf means. Domain conditioning and CP setup are included per call; the once-per-tree base domain costs less than a second and is listed separately in POWER receipts. It is a sampled runtime forecast, not a universal bound. **Stage 2 PASS** meets both the 50% completion and 75-minute price conditions.

## Gate disposition and limits

Stage 4 is skipped by its explicit condition: **PORT10 is EYE_DOMAIN_DEAD**. There is no fresh gate, no gate plant, no actual Eye recovery tree and no recovery-gate authorization credit. REQUEST_DRAFT_1104_READY is not issued for an already excluded recipe. No stage is externally blocked or unfinished. The owner 98% plus proven-equivalence rule remains unchanged.

The exclusions quantify over every source sequence and initial naming for the six specified recipes under the 933 reset framing, including all H27 class maps. They do not exclude other banks, public actions, body clocks, resets or framings. The model family outside this finite six-recipe menu remains open.

## Replay, freshness and delivery

The independent physical seed replay checks **{replay['independent_physical_characters']:,}** characters across reduced witnesses, full-size controls and exposed plants. It reproduces all source/key seeds, source provenance and all four synthetic strict nulls. The pinned source assembly is replayed literally; encryption is independently implemented with physical card arrays. Every sealed leaf output hash/status, the exact 180-pair sample, pruning counts and price are recounted. Caps are verified from seals, not independently re-solved or promoted to EMPTY.

An initial replay adapter compared Python provenance tuples directly with JSON lists; plaintext, naming and source-class equality had already passed. Canonical JSON comparison fixes only that representation mismatch; the complete replay then passes. REPLAY_ADAPTER1104 preserves this correction. A concurrent push rejection during the independent-core checkpoint was followed by a refused rebase because verification clocks were appended too early. Those owned changes were committed, then the two owned commits rebased and pushed cleanly; no scientific search was rerun for delivery.

The safe administrative audit covers reservations 1004 and 1006–1104, explicitly including used_ids/books and rejecting corrected 1066 tolerant aliases, named protected long jobs, ls1101 and the m69 queue namespace before listing or reading. It records **{res['audit']['observations']:,}** observations. Missing/excluded descriptors: {', '.join(map(str,res['audit']['missing_steps']))}. Coverage is conditional on accessible committed metadata, and the own 1104 reservation was not yet committed at audit time. The 160-book candidate reservation remains unused; SOURCE_USAGE1104 names the reused exposed books honestly. Protected jobs and scientific namespaces are unopened.

All task, temporary, cache and bulk writes remain repository-local under the step 1104 ownership paths. op1099 and ot1096 remain read-only; all inherited pins and the owner rule pass preservation checks. No private fixture, scratch search, historical Eye answer, other-clone write, game/Steam/save/login, package install, external research post/contact, unrelated process intervention, system/power setting or event-log access occurred. Network use was authorized Git delivery and metadata fetch. No helper remains after closeout.

The only ledger handoff is notes/pending/step1104_IDEAS_ROWS.md, with Tier 1 rows and two summary sentences. Shared IDEAS, README, AGENTS and research-map files are untouched. No research-map build runs. GENERATED_MANIFEST1104 binds ignored bulk, source books, bytecode, inputs, answers, outputs and exact replay commands. Artifact-budget and whitespace checks run on every checkpoint; final validation records the delivered ancestry.

Checkpoint ancestry before final closeout:

```
{commits}
```

NEXT: Construct a new bank/action deck recipe that admits F, F2 and both F3 cores before source and recovery pilots.
'''
 NOTE.write_text(text)
 PENDING.parent.mkdir(exist_ok=True)
 rows='\n'.join(f"|1104-{r['recipe']}|1|Whole-message legality under933|EYE_DOMAIN_DEAD|F3: "+'; '.join(f"{['E1','W1','E2','W2','E3','W3','E4','W4','E5'][q['body_index']]}[{q['position']}]={q['glyph']}"for q in r['core']['facts'])+"; independent minimal2fact core; strictnulls4/4dead.|"for r in parent)
 PENDING.write_text(f'''# Step 1104 lane-2 ledger handoff

|ID|Tier|Test|Result|Evidence|
|---|---:|---|---|---|
|1104-DOMAIN|1|Whole-message origin/source domains with exact naming matching|PASS|15reduced complete censuses/322560namings;4full plants;4faults;matching-off mutant;128matching graphs;12seeded class unions.|
|1104-PRICE|1|Frozen1099two-letter sample with domain seeding|PASS|0/4plants killed;4/4strictnulls killed;688/720complete;6.781minparent+4nulltwo-worker price;trueleaves capped;no recovery claim.|
{rows}

All six admitted deck recipes are impossible on the eyes under the fixed reset framing, each by an independently checked pair of glyph occurrences whose possible initial card sites are disjoint. The domain pruner preserves every planted witness and makes the sampled two-letter procedure affordable, but the dead Eye parent makes a fresh gate or decode tree unnecessary; no readable text appeared.

Report: [DECKDOMAIN_20261106.md](../DECKDOMAIN_20261106.md). Receipts: results/deckdomain_1104_20261106/. Owner98%+equivalence rule unchanged; no Tier2promotion or cipher SIGNAL. Null deaths are shared legality,not evidence.

NEXT: Construct a new bank/action deck recipe that admits F,F2and bothF3cores before source and recovery pilots.
''')
 files=[]
 for p in sorted(G.rglob('*')):
  if p.is_file()and p.name!='.gitignore':files.append(pin(p))
 bulk=G/'GENERATED_INDEX1104.json';write(bulk,dict(files=files));#index excludes itself to avoid a self hash
 # Re-index if a prior index existed; keep the manifest nonrecursive.
 files=[p for p in files if p['path']!=str(bulk.relative_to(ROOT))];write(bulk,dict(files=files))
 write(R/'GENERATED_MANIFEST1104.json',dict(status='SEALED',index=pin(bulk),files=files,total_files=len(files),total_bytes=sum(p['bytes']for p in files),python=sys.version,packages={p:importlib.metadata.version(p)for p in ['numpy','ortools']},runtime_binary=read(R/'DOMAIN1104.json')['domain_binary'],dependencies='Appleclang++for two task-local strictnull detector libraries;Python3.12,numpy,ortools. One numerical thread perworker.',source_rule='Copies from exact existing pinned public development sources only; source IDs and pins inSOURCE_USAGE/PILOT_INPUT_SEAL. No download needed.',regeneration_order=['dd1104_stage0.py (administrative audit;historicalreservations retained,do not redraw)','dd1104_controls.py','dd1104_freeze.py (writes exactsource/bytecodefreezeandcheckpoint)','dd1104_pilot.py prepare;domains0..3;dd1104_jobs.py0and1(max2workers);dd1104_pilot.py grade','dd1104_eye.py freeze (push first);run (one-shot guarded legalityonly)','dd1104_core_replay.py (sameStage3frozenlegalityscope,no new rawread)','dd1104_verify.py synthetic_replay;recount','dd1104_finish.py'],safe_replay_commands=['PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/dd1104_verify.py synthetic_replay','PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/dd1104_verify.py recount'],warning='Do not rerun whole one-shot Eye census or overwrite sealed artifacts casually. Historical CPcapped runtimes/statuses are seals,not deterministic seed-replayclaims. Domain bytecode carries the original absolute code filename and is pinned for this interpreter/clone.'))
 write(R/'FINAL_VALIDATION1104.json',dict(status='PASS',utc=dt.datetime.now(dt.timezone.utc).isoformat(),awake_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds(),stage2='PASS',Eye_dead_recipes=6,Eye_null_dead_calls=24,core_replay=pin(R/'CORE_REPLAY1104.json'),recount=pin(R/'RECOUNT1104.json'),seed_replay=pin(R/'SEED_REPLAY1104.json'),manifest=pin(R/'GENERATED_MANIFEST1104.json'),shared_files_untouched=True,research_map_not_run=True,helpers_finished=True,pre_final_head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()))
 clock('stage5_complete');checkpoint('stage5 compact report manifest and lane1 handoff',extra=[str(NOTE.relative_to(ROOT)),str(PENDING.relative_to(ROOT))])
if __name__=='__main__':main()
