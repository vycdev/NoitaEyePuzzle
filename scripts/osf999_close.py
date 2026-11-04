from osf999_common import *
def bound(z):return str(z['minimum'])if z.get('minimum')is not None else f"[{z.get('lower_bound','?')}, {z.get('upper_bound','?')}] UNKNOWN"
def main():
 law=read(R/'EYE_LAWS999.json');fr=read(R/'FREE_R999.json');pilot=read(R/'PILOT999.json');gate=read(R/'GATE_RESULT999.json');eye=read(R/'EYE999_RESULT.json');rec=read(R/'RECOUNT999.json');controls=read(R/'CONTROLS999.json');matched=fr.get('eye_parent_nulls',[])
 curves=[s for s in pilot['summaries']if s['route']=='curve'];gpassed=sum(z['label']=='GATE_PASS'for z in gate['members']);nmin={str(A):dict(lower_min=min(z['free'][str(A)]['lower_bound']for z in matched),lower_max=max(z['free'][str(A)]['lower_bound']for z in matched),upper_min=min(z['free'][str(A)]['upper_bound']for z in matched),upper_max=max(z['free'][str(A)]['upper_bound']for z in matched),exact=sum(z['free'][str(A)].get('minimum')is not None for z in matched))for A in[27,30]}
 curve_table='\n'.join(f"|{s['A']}|{s['h']}|{s['r']}|{', '.join(str(c)+'/1027'for c in s['plant_correct'])}|{', '.join(f'{v:.6f}'for v in s['plant_scores'])}|{max(s['null_scores']):.6f}|"for s in curves)
 member_table='\n'.join(f"|`{s['member']}`|{', '.join(str(c)+'/1027'for c in s['plant_correct'])}|{', '.join(f'{v:.6f}'for v in s['plant_scores'])}|{max(s['null_scores']):.6f}|{s['threshold']:.6f}|{s['label']}|"for s in pilot['summaries']if s['route']!='curve')
 cap_table='\n'.join(f"|`{z['map']}`|{z['A']}|{z['capacity']['witness']['state']if z['capacity']['witness']else'—'}|{z['capacity']['witness']['count']if z['capacity']['witness']else'—'}|{z['capacity']['maximum']}|{z['fallback_capacity']['label']}|"for z in law['rows'])
 ctrl_table=[]
 for cohort in['996_arithmetic','944_leading']:
  rr=[z for z in controls['controls']if z['cohort']==cohort];ctrl_table.append(f"|{cohort}|{len(rr)}|{sum(len(z['capacity_holds'])for z in rr)}/{58*len(rr)}|")
 for name,rr in[('synthetic block nulls',controls['nulls']),('Eye-parent block nulls',matched)]:
  ctrl_table.append(f"|{name}|{len(rr)}|{sum(len(z['capacity_holds'][str(A)])for z in rr for A in[27,30])}/{116*len(rr)}|")
 thresholds=', '.join(f'A{k.replace("_", " / h")}: {v:.6f}'for k,v in sorted(pilot['thresholds'].items()))
 elapsed_now=elapsed();allocated_bound=2*(elapsed_now+600);assert allocated_bound<=18000,'300_MACHINE_MINUTE_CONSERVATIVE_LIMIT'
 accounting=dict(start_utc=START.isoformat(),research_checkpoint_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=elapsed_now,worker_limit=2,conservative_machine_seconds_including600s_close_reserve=allocated_bound,machine_limit_seconds=18000,hard_awake_limit_seconds=14400,method='Twice ALL elapsed awake time plus ten minutes reserved for final Git/checks. This overcharges serial stages, code writing, Git/network waits and idle time; it bounds allocated research worker minutes without inspecting unrelated processes or power logs.',helper_status='All completed or explicitly interrupted owned exec sessions collected; proof subprocesses waited synchronously; ThreadPoolExecutor joins both workers before sealing.',long_job='Only required longjob_runner.sh status command, recorded at stage boundaries. No job-copy or jl964 access.')
 write(R/'ACCOUNTING999.json',accounting)
 note=f'''# Observable-state puzzle ciphers — step999, lane2

No readable Eye text appeared. Every one of the58 frozen deterministic observable-state maps fails exact ciphertext capacity for both English A27 and Finnish A30. Two-homophone capacity holds for6 English maps and12 Finnish maps. The free-map minimum is **{bound(fr['eye']['27'])}** for A27 and **{bound(fr['eye']['30'])}** for A30; these are certified bounds, not recovered minima. The Eye upper bound is not certified below every matched-null lower bound, so there is no ciphertext-only structural SIGNAL.

The compiled unknown-table solver completed its recovery curves, free-map pilots and the homophonic fallback. {len(pilot['eligible'])} members qualify for an owner gate; {gpassed} gates pass. There are {gate['plants']} gate plants and {gate['nulls']} gate nulls, {eye['eye_calls']} Eye decode calls and {eye['null_calls']} Eye-parent decode calls. An empty eligible set is a completed conditional stop, not an actual-input search or family-wide exclusion.

## Scope, pins and prior work

Start: {START.isoformat()}, four measured awake hours; checkpoint {elapsed_now/60:.2f} awake minutes. PINS999 records HEAD, exact reused source/model hashes, the933 packet hash from metadata before input access, owned paths and the two-worker limit. The conservative machine allocation including ten minutes for closeout is {allocated_bound/60:.2f} minutes, below300. Boundary clocks and the required long-job status queries are retained. The Mac is stipulated never to sleep; no power/event logs were accessed.

The933 adapter drops each original c0 and preserves nine bodies of lengths98,102,117,101,136,123,118,119,113, totaling1027. One raw read authenticates b91075cf... and the framed SHA256 92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f. All-nine published facts were already known; no held-out-message claim is made.

NOVELTY999 quotes the nearest committed ledger rows; NOVELTY_SUPPLEMENT999 pins the exact945/938 report definitions. Earlier ciphertext-autokey rows fix additive/difference/keyword readouts;945/938 fix arithmetic E. Here E is an unknown injective substitution per public ciphertext state, fitted by language. IM18-CA's unrun previous-output table queue is related; this is a scoped extension, not a claim of no historical overlap. Neither998 glyph orders nor994 numeric-source work is used. Shared scripts and lane1's ledger/map/README/AGENTS are not edited by this task.

## Exact laws and limits

For OS(k,g), s[t]=g(c[t-k..t-1]) and c[t]=E(s[t],p[t]). Each fixed-state E is injective from A plaintext letters into83 labels. Therefore the observed union of labels at each state has size<=A, independently of plaintext, language and copies. A state with A+1 labels is an exact contradiction for every key under that g. Conversely a passing packet admits some legal row-table plaintext; capacity alone does not identify language. With h disjoint homophones per letter the exact bound is h*A.

The58 public maps are three individual base5 digits, three digit pairs, previous-label mod/bands2..11, and three two-label same-digit sums, each reset or carried. Padding is label0; carried history uses the declared packet order. The nominal25-state digit pairs can have inactive states because labels stop at82. Every map and designer reason is STATE_MAPS999.

Copy consistency equates D(sA,a)=D(sB,b) only under the additional identical-plaintext passage interpretation. Equal recent k ciphertext labels give equal states; equal next plaintext then gives equal output until the next plaintext difference. Public clock components would also have to agree. Union-find plus exact row-injectivity/coloring gives a constructive witness or rejection; capped coloring is UNKNOWN. Ciphertext isomorphism alone does not establish the copy premise. These report-only copy checks add no unconditional cipher exclusion.

**Push-order qualification:** the original LAWS999/menu/capacity/free-partition code was pushed before the raw read, as were the maximal-class algorithm and positive controls. The supplementary exact copy extension was locally committed, but its push was rejected and the executor mistakenly launched the law call before resolving that rejection. Its Eye result is descriptive/uncredited; no Eye rerun occurred. All58 maps were already rejected by the previously pushed unconditional capacity law. PUSH_ORDER_QUALIFICATION999 preserves the exact sequence.

## Controls and free-state optimization

All232 planted OS cases retain capacity and applicable copy consistency (100%); supplied keys decode exactly. The partition implementations agree on24 finite exhaustive cases, with minima1..5, plus8 impossible single-predecessor cases. The copy checker has24 legal witnesses and one injected row conflict. The substitution solver matches24 tiny exhaustive best objectives (864 keys total), replays8 full supplied-key packets and catches all3 fault mutants, including the final character.

|Cohort|Packets|Deterministic capacity passes / frozen map tests|
|---|---:|---:|
{chr(10).join(ctrl_table)}

These are conditional finite control rates, not population rejection rates. Full per-map counts and certificates are CONTROLS999 and EYE_PARENT_NULLS999.

Free k1 g partitions all83 previous labels so each class's successor union fits A. Reset padding is0. Initial CP-SAT gives a legal partition and sound lower bound. The stronger frozen method removes subset-dominated successor sets, exhaustively enumerates maximal feasible classes, then minimizes their set cover. Integer dual weights, if available, are checked against every class before rounding a lower bound. A complete cover converts to a legal partition. Solution-count bounds refer to unlabelled partitions: at least one witness, at most Bell(83), with no uniqueness claim.

The first synthetic null has201341/841027 maximal classes for A27/A30, and its30s nominal proof budget actually costs34.56/85.57s including model construction. The projected15 remaining pairs would miss Stage1. The owned helper was stopped, its partial output preserved, and effort moved to the frozen240s Eye proof and16 directly matched nulls. The240s nominal Eye proof also exceeds its total-wall forecast (actual walls are in CLOCK999); resulting mathematical bounds are retained without a within-budget recovery claim. Exact real-size minima remain UNKNOWN because the bounded proof did not close its primal/dual gap; this is the incomplete part of Stage1, not a missing implementation or a claimed exclusion.

Sixteen fresh certified Eye-parent nulls use the unchanged997/904/759 builder and independent959 certificate, with seeds999900016..999900031. They retain body histograms, fixed reset/fork values, no doubles, detected copied blocks/common relabelling and nontrivial free-position changes. This directly matched cohort was made explicit after the parent law result and before its generation; the original16 arithmetic-parent nulls are preserved separately. No threshold, map or retry was selected from the null outcomes.

|Alphabet|Eye free r|Matched-null lower bounds|Matched-null feasible upper bounds|Null exact minima|
|---|---|---|---|---:|
|A27|{bound(fr['eye']['27'])}|{nmin['27']['lower_min']}..{nmin['27']['lower_max']}|{nmin['27']['upper_min']}..{nmin['27']['upper_max']}|{nmin['27']['exact']}/16|
|A30|{bound(fr['eye']['30'])}|{nmin['30']['lower_min']}..{nmin['30']['lower_max']}|{nmin['30']['upper_min']}..{nmin['30']['upper_max']}|{nmin['30']['exact']}/16|

Lower/upper ranges above are ranges of certificates across nulls, not ranges of proven minima. They do not establish the Eye minimum below every null. FREE_R999 retains every feasible map and all proof statuses.

## Solver, recovery curve and fallback

The solver swaps row assignments under simulated annealing. Per-state injectivity is hard; h2 uses distinct slots with at most2 labels per letter. Unused entries have a legal completion. Every selected candidate is independently checked across all1027 characters. Homophonic re-encryption includes an explicit legal selector trace, since random selection among the disjoint sets is part of that model.

The frozen977 models are order4, with fixed A27/A30 orders and hierarchical interpolation. Its metadata contains no order5 model; none was invented or silently substituted. Pilots use16 restarts,200000 steps/restart and15s/call. Free-map pilots first find two capacity-feasible partitions with the frozen20s CP budget, then decode both and select by the same score. The actual Eye free minimum need not equal the available upper bound, and that qualification is carried into the pilot.

Sources reuse the exact997 reset-tree/copy-context conditioning, including its explicit synthetic edits and joins; they are not untouched continuous prose. Every null uses IID letters on the same reset/copy equality components and preserves the fork inequalities, with the same random table prior and budget. Thus nulls are legal and capacity-feasible; they are not merely malformed packets that fail early. All pilot inputs/answer commitments precede solving, and the whole cohort is sealed before any grading. Separation is procedural, not independent-human or OS blinding.

|A|Homophones|r|Correct characters, two plants|Plant scores|Best null score|
|---:|---:|---:|---|---|---:|
{curve_table}

The recovery curve uses previous-label mod r; r2 can emit at most54/60 total labels and is not an83-occupied Eye-compatible example. It is a solver capability control, not a back door to an Eye gate. Each fallback family/reset/alphabet has one minimum-r representative; results do not transfer gate credit to untested digit pairs.

|Candidate|Correct characters|Plant scores|Best null|Acceptance score|Verdict|
|---|---|---|---:|---:|---|
{member_table}

The acceptance formula was frozen before pilot generation: optimized legal null maximum+0.10 separately per alphabet/h. Frozen thresholds are {thresholds}. Gate eligibility requires both plants>=98%, exact valid re-encryption, and the acceptance margin. Curves are diagnostic only. No failed/capped pilot is regraded as a cipher-family exclusion.

GATE999 and EYE_RUN999 are frozen and pushed before any gate generation, including an empty member list. The owner rule remains >=3/4 fresh plants at98% with every residual certified ciphertext-equivalent, exact re-encryption of all messages and no readable matched null. When no member qualifies, no fresh gate-book or owner-gate recovery claim is made. Every actual-input search remains subject to the gate; none was substituted with a partial, supplied-key or known-plaintext run.

## Recount, artifacts and input qualifications

Independent replay checks {rec['native_calls']} production solver calls ({rec['all_native_calls_including_controls']} including native tiny controls), {rec['scored_key_proposals']:,} production proposals and {rec['independent_reencrypted_characters']:,} selected/nonselected candidate characters. Every native begin/end receipt reconciles with the seals. The separate state arithmetic reproduces {rec['capacity_rows']} frozen Eye rows and verifies all saved free-partition witnesses and available integer dual certificates. There is one raw Eye law read and {eye['eye_calls']} Eye decode calls. RECOUNT999 states the exact scope.

An initial filename-discovery find command used output path exclusions rather than directory pruning and could traverse excluded directory entries. It emitted only AGENTS.md; no private fixture/historical-answer content was opened or hashed. Later reads were exact allowlisted scripts, public metadata, task-owned generated files and the authorized Eye packet. INPUT_SCOPE999 records this qualification; no claim of zero broad filename traversal is made.

No game/install/saves/login, private fixture content, historical answer content, external research post/contact, unrelated-process intervention, persistent system/power setting or event-log access occurred. Only own helpers were stopped; the unrelated long job was queried by its required status command. No global package installation was needed. Task/temp/cache/bulk writes remain local to this repository; exact read-only977 model binaries came from another lane. Compact receipts are committed; books, binaries, inputs, answers, outputs and class censuses are ignored generated artifacts with SHA256/size manifest. Do not rerun a consumed Eye call or remove its marker during replay.

NEXT: Prove tighter free-map capacity bounds with a compact branch-and-price/set-cover certificate on synthetic83-label packets before another observable-state language-recovery campaign.
'''
 (ROOT/'notes/OBSERVABLE_STATE_20261104.md').write_text(note)
 pending=f'''# Step999 lane2 handoff

All58 frozen deterministic public-state maps exceed the English and Finnish per-state label capacities, and no readable Eye text appeared. The language-recovery pilots and homophonic fallback supplied no authorized Eye decoder; exact free-state minima remain bounded and unresolved.

|Date / Tier / idea|Hypothesis and test|Result / exact scope|Receipt|
|---|---|---|---|
|2026-11-04 / Tier1 /999-capacity|Unknown injective substitution selected by58 fixed observable ciphertext histories; exact output-bank capacity.|NOTHING:0/58 Eye maps hold for A27;0/58 for A30. Complete key-independent contradictions for these maps only.|notes/OBSERVABLE_STATE_20261104.md; EYE_LAWS999.json|
|2026-11-04 / Tier1 /999-free-r|Partition83 predecessor labels into successor banks of size<=A; CP bounds plus frozen maximal-class proof.|UNCLEAR: Eye A27 {bound(fr['eye']['27'])}; A30 {bound(fr['eye']['30'])};16 certified Eye-parent nulls, no certified separation. Nominal proof/model-construction price overrun and partial census preserved.|FREE_R999.json; STAGE1_PRIORITY999.json|
|2026-11-04 / Tier1 /999-recovery|Unknown row tables by frozen order4 annealing, two plants/two legal nulls per candidate; r2/5/8/12 curves.|{len(pilot['eligible'])} eligible members; {gate['plants']} gate plants; {gpassed} owner gates pass; {eye['eye_calls']} actual Eye searches. Every saved output physically/legal-table replayed.|PILOT999.json; GATE999.json; EYE_RUN999.json; RECOUNT999.json|
|2026-11-04 / Tier1 /999-homophones|Two disjoint labels per letter per observable state; same pilots and gates.|Capacity holds6/58 English and12/58 Finnish; frozen family representatives tested. No automatic recovery or universal-family exclusion credit.|STATE_MAPS999.json; PILOT999.json|
|2026-11-04 / Tier1 /999-qualifications|Preserve protocol/input/order exceptions.|Supplementary copy extension locally committed but push rejected before law call: descriptive/uncredited. Original capacity/free law push valid. Initial filename traversal qualified; no private content/hash.|PUSH_ORDER_QUALIFICATION999.json; INPUT_SCOPE999.json|

NEXT: Prove tighter free-map capacity bounds with a compact branch-and-price/set-cover certificate on synthetic83-label packets before another observable-state language-recovery campaign.
'''
 (ROOT/'notes/pending/step999_IDEAS_ROWS.md').write_text(pending)
 if not(R/'REQUEST_DRAFT_999.json').exists():write(R/'REQUEST_DRAFT_999.json',dict(submitted=False,requests=[dict(task='Develop compact exact lower/upper certificates for free observable-state capacity on synthetic83-label successor graphs.',reason='Current complete-class census/model construction is too costly; real-size minima remain UNKNOWN. No additional Eye search authorized by this draft.',proposed_budget='Freeze a synthetic-only60-minute solver-price study,2worker maximum, before proposing any new actual-input work.')],leftover_eye_runs='None authorized; failed/unavailable gate members consume no Eye decode allowance. No rerun requested.'))
 # Own transient progress is retained as ignored diagnostic bulk, not duplicated.
 for name in['POWER_PROGRESS999.json','PILOT_CALLS_PROGRESS999.json','EYE_LAWS_PROGRESS999.json','FREE_EYE_PROOF_PROGRESS999.json']:
  p=R/name
  if p.exists():p.rename(G/name)
 manifest=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p))for p in sorted(G.rglob('*'))if p.is_file()]
 write(R/'GENERATED_MANIFEST999.json',dict(files=manifest,total_bytes=sum(z['bytes']for z in manifest),regeneration='Use the owned osf999 setup/laws/power/partition-controls/solver-controls/pilot scripts in a fresh isolated copy. Preserve historical consumed Eye markers and use independent recount on the cached packet; never repeat an Eye law/decode call. Seeds and frozen caps are in PINS/LAWS/PILOT/GATE. Wall-cap truncation can change heuristic output; archived output replay is exact.',requirements='Python3.12,numpy,scipy,ortools,clang++; frozen977 model binaries/public-book reconstruction metadata; no private fixture or game data.'))
 print(canon(dict(note='notes/OBSERVABLE_STATE_20261104.md',awake_minutes=elapsed_now/60,machine_bound_minutes=allocated_bound/60,generated_bytes=sum(z['bytes']for z in manifest))))
if __name__=='__main__':stage('stage5_close',main)
