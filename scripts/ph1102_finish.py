"""Lane1 ledger, report, map, manifest and Git delivery for the completed branch."""
from ph1102_common import *
from ph1102_verify import manifest
NEXT='Freeze a small phase/chart catalogue using 1094 banks whose two four-site gaps have cyclic index distance 1–6, and screen both F and F2 before any Eye access.'
def main():
 elapsed=clock('stage5_close_before');u=read(R/'EYE_UNARY1102.json');assert u['verdict']=='EYE_UNARY_DEAD';rec=read(R/'RECOUNT1102.json');theory=read(R/'F2_THEORY1102.json');assert rec['status']==theory['status']=='PASS'
 write(R/'GATED_STAGES1102.json',dict(branch='EYE_UNARY_DEAD',fresh_plants=0,fresh_nulls=0,new_books_used=0,gate_grade='NOT_RUN_UNARY_DEAD',Eye_naming_sweeps=0,Eye_selector_calls=0,stage3='SKIPPED_BY_EXACT_UNARY_DEATH',stage4='SKIPPED_BY_EXACT_UNARY_DEATH',no_readable_Eye_text=True,not_an_external_blocker=True,scope='Every frozen member is already impossible. No capped exposed pilot earns recovery credit; no gate or Eye naming permission consumed.'))
 write(R/'EXECUTION_QUALIFICATION1102.json',dict(planned_research_workers=1,numerical_threads=1,brief_extra_own_timing_probe=dict(utc='2026-11-06T03:45:31Z',native_seconds=0.1017107919906266,wall_seconds=0.920921916,scope='One exposed-synthetic transport timing probe briefly overlapped the serial main worker. This was a brief deviation from the one-worker request. It exited immediately; no persistent second worker, no other process touched.'),no_subagents=True,all_task_writes_repository_local=True,no_downloads_or_installs=True,Eye_read_scope='Single sealed unary-only pass on Eye and four strict nulls; scalar closeout recount and certificate checks only. No naming/selector/text search.'))
 folded=fold()
 daily='''<!-- BEGIN_DAILY_STEP1102 -->
## Daily summary — November 6, 2026, step 1102

We tested two ways to change each message's public clock after its shared beginning.
Synthetic checks admitted 5,316 settings, but none could encode the real messages or any of four scrambled controls.
One repeated symbol sixty positions apart explains every failure in this frozen catalogue.
Independent checks verified the rule tables, symbol constraints, planted examples and scrambled-control seeds.
No readable Eye text appeared, and the next task is to test banks whose larger gaps sit closer together.
<!-- END_DAILY_STEP1102 -->

'''
 rows=f'''<!-- BEGIN_STEP1102 -->
## Step 1102 — Fork-respecting phases and early boundary-fixing charts

|Date / Tier 1 / ID|Hypothesis and exact test|Verdict and numerical scope|
|---|---|---|
|2026-11-06 / Tier 1 / 1102-PHASE|Seven gated banks, all nine binary per-body phases after their required forks; 1054 invariants, exact F admission, then 1085 transport on two fixed exposed plants.|NOTHING for the frozen catalogue: 3,584 candidates, 3,538 retained; 18 invariant failures, 28 F failures; Eye open 0/3,538 and every strict null 0/3,538. No naming run. [Report](PHASEFORK_20261106.md).|
|2026-11-06 / Tier 1 / 1102-EARLY-SWAP|Same seven banks, eight independent optional early transpositions outside each switch bank, followed by the fixed late chart; same ordered synthetic screens.|NOTHING for the frozen catalogue: 1,792 candidates, 1,778 retained; 14 F failures. Eye open 0/1,778; each strict null 0/1,778. Early changes admit F but not F2. [Catalogue](../results/phasefork_1102_20261106/CATALOGUE1102.json).|
|2026-11-06 / Tier 1 / 1102-PRICE|Price complete member-hidden naming censuses plus unchanged SELECTOR1076 on two exposed plants per family; caps remain unresolved.|UNCLEAR for recovery: phase unions 1 and 36 classes, complete; swap first 17,088 complete, second 22,560 partial classes with 2 time caps including true member. No fresh owner gate credit; partial union not ranked. All 10,632 cached unary dictionaries match census output. [Prices](../results/phasefork_1102_20261106/PRICE_PILOT1102.json).|
|2026-11-06 / Tier 1 / 1102-F2|Extract deletion-minimal cores for every dead Eye member and seek one fact covering at least 90%; certify the bank difference algebra independently.|NOTHING for all 5,316 members: E3[66]=E3[126]=1, lag 60, kills 100%. Fixed post-fork phase and static chart preserve the disjoint banks. All four strict nulls also have zero open members; F counts 52/33/45/41 versus Eye 37, legality only. [Theory](../results/phasefork_1102_20261106/F2_THEORY1102.json).|
|2026-11-06 / Tier 1 / 1102-REPLAY|Independent literal rule reconstruction, domain/matching recount, planted seed replay and strict-null seed replay.|PASS: {rec['complete_tables']:,} tables; {rec['Eye_null_domain_dictionaries']:,} Eye/null dictionaries; {rec['deletion_minimal_cores']:,} cores and {rec['scalar_removal_witnesses']:,} removal witnesses; {rec['pilot_canonical_union_witnesses']:,} canonical exposed witnesses re-encrypt. Twenty reduced cases, four full-size controls and four null seeds replay. [Recount](../results/phasefork_1102_20261106/RECOUNT1102.json).|
|2026-11-06 / Tier 1 / 1102-NEXT-BANK|Move the two four-site gaps closer: a 23-site arc, complementary to 60, needs seven gaps containing both long gaps.|UNCLEAR / IDEA ONLY: 162/351 existing bank geometries admit lag60; 189 forbid it. No new natural plants, model pilot, gate or Eye call on the 162. A separate synthetic public schedule certifies F and F2 can coexist. [Theory](../results/phasefork_1102_20261106/F2_THEORY1102.json).|

NEXT: {NEXT}
<!-- END_STEP1102 -->

'''
 p=ROOT/'notes/IDEAS.md';s=p.read_text();assert '<!-- BEGIN_STEP1102 -->' not in s;p.write_text(daily+rows+s)
 note=f'''No readable Eye text appeared.

# Phase after fork and early boundary-fixing charts — step 1102, lane 1

Start **2026-11-06T03:34:33Z**; hard cap **12,600 measured awake seconds**. This Mac does not sleep, so all elapsed time is charged. Stage 0 finished at 331.692 seconds, the catalogue and decoder seal at 2,584.036 seconds, and Stage 2 at 2,650.250 seconds. Closeout begins at {elapsed:.3f} seconds; final validation and delivery ancestry are in the compact receipts under `results/phasefork_1102_20261106/`.

**Result: EYE_UNARY_DEAD.** There are zero open members in either family and in each of four strict Eye-parent nulls. Fresh recovery gates and Eye naming/selector sweeps are skipped by the exact Stage 2 branch, not left incomplete. There is no recovery-gate grade, Eye text, language score or top-five Eye list to report. The owner 98% plus proven-equivalence rule is unchanged.

## Frozen catalogue

The seven ordered banks have 25 gaps of three sites and two gaps of four. Their four-gap index pairs are `(0,13), (1,8), (2,20), (4,15), (7,18), (9,23), (3,19)`. The first six are the named, previously gated 1094 geometries; the last is the gated 1098 OFFSET4 bank. The minimum gap of three proves that a phase insertion with increment two still cannot emit an adjacent double. This is a **bounded seven-bank catalogue**, not all 351 geometries or all public-clock designs. Using the same banks for both families holds geometry fixed for the comparison; other 1098 banks were not tested here.

The body order is E1/W1/E2/W2/E3/W3/E4/W4/E5. Switch positions are `[49,49,25,6,10,6,21,21,21]`. Every switch is strictly after that body's last required shared-opening fork, and E1/W1 retain identical output tables through position 48. All 36 opening forks and the full 49-position mask survive the two exposed synthetic parents. The pinned opener-stripped 933 packet SHA256 is `92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f`; clocks reset separately in each body and the conventional header events remain included.

**PHASE_AFTER_FORK:** all nine independent bits choose zero or one extra public tick from that body's switch onward, `q=t+bit*1[t>=switch] mod83`. A late fixed chart starts at 49, fixes its first occupied bank and cycles the complement by the original 1094 rule. Body zero's chart is identity.

**EARLY_FIXED_BOUNDARY_SWAP:** the clock is `q=t`. Eight bits, for bodies 1–8, select an optional deterministic transposition outside the body's switch bank. The early chart is composed after the fixed late chart. Fixing the switch bank preserves the boundary; static permutations preserve disjoint adjacent banks afterward. Body zero has no early swap. Exact choices and every complete rule table are sealed in CATALOGUE1102 and its ignored table file.

|Family|Candidates|1054 reject|F reject|1085 reject|Retained|
|---|---:|---:|---:|---:|---:|
|Binary phases|3,584|18|28|0|3,538|
|Early swaps|1,792|0|14|0|1,778|
|Total|5,376|18|42|0|5,316|

Every retained member passes, in order, the pinned 1054 scalar screen on both exposed plants, exact UNARY_SCREEN1100 F admission, and the 1085 copied-transport thresholds on both plants. No Eye input was used for selection. The global coordinate shift is absorbed by the free glyph naming and normalized to zero, an 83-fold gauge. Uniform post-fork bits are **not** quotiented: switches differ. Body zero's first 49 ordered tables fix every normalized source-bank offset and all 83 physical coordinates, so different retained full table signatures are distinct under source-preserving coordinate naming. Source-rank rotations are not absorbed. The reduced quotient exhausts 564,480 coordinate permutations; duplicate reduced chart keys caused by absent bodies are reported, not counted as distinct full members.

## Controls, prices and engineering corrections

Twenty distinct reduced members across site counts 7/8/9 are checked against literal enumeration of every naming, 1,814,400 namings in total. Four supplied-key full-size controls recover and re-encrypt all 4,108 characters exactly. Six independently impossible adjacent-double faults are rejected. Every retained member also has source-injective tables and disjoint adjacent occupied sets at every body position.

The two exposed plants per family reuse already revealed 1094 prose and earn no fresh-gate credit. The whole-family census uses the unchanged free-naming matching decoder, a 30-second member cap, 65,536-class cap and 300-second exposed packet cap. Complete unions alone use unchanged SELECTOR1076. Phase unions have 1 and 36 classes. The first swap union completes with 17,088 classes; the second has 22,560 classes from completed calls and **two UNRESOLVED_TIME calls**, including its true member. Its partial union is not ranked. The two caps remain unresolved and do not support recovery or exclusion.

An initial harness error loaded the first `COPIES` assignment but omitted the following `+=` statement, so only three of eighteen coordinates were loaded. Its all-rejected result is preserved under INITIAL_ADAPTER receipts and is invalid as a scientific result. The corrected adapter first passes both old known-good packets. A missing function alias was also fixed before a member result. Later, an extra exposed-price assertion stopped on the correctly unresolved true-member call; the resume wrapper seals all four already finished sweeps without rerunning any naming search. Catalogue admission uses the task's actual criteria—exact controls and unary forecast—not an invented complete-recovery price gate. No model, input, key redraw, member cap, class cap or selector was changed by that resume.

Repeated occupied masks are cached for unary-only work. All **10,632** cached domain dictionaries equal the saved naming-census initial dictionaries on the exposed packets. The measured combined catalogue forecast is **4.776 seconds**, below 45 minutes. Python, source, language table, compiled scorer and both detector libraries are sealed before Eye access in DECODER_SEAL1102. Exact compiled hashes are retained.

## Unary-only Eye census

|Packet|Phase open / total|Swap open / total|All open / total|F witnesses|
|---|---:|---:|---:|---:|
|Eye|0 / 3,538|0 / 1,778|0 / 5,316|37|
|Strict null 0|0 / 3,538|0 / 1,778|0 / 5,316|52|
|Strict null 1|0 / 3,538|0 / 1,778|0 / 5,316|33|
|Strict null 2|0 / 3,538|0 / 1,778|0 / 5,316|45|
|Strict null 3|0 / 3,538|0 / 1,778|0 / 5,316|41|

The null seeds are 1102040000–1102040003. The unchanged strict 1084 law preserves each body's histogram, lengths, opening forks, E1/W1 mask, no doubles and all original detected spans plus borders; it changes at least 30 cells and the global equality pattern. Nulls carry F too: **open rates are legality, not evidence**, a p-value or independent samples of the same member calls.

Only occupied-site unary domains were computed. No matching search, source naming, selector, plaintext or score was used on the Eye or its nulls. The Eye pass including per-member core extraction took 23.025 seconds; null passes took 5.283–5.434 seconds each. Every dead Eye member has a scalar-certified two-fact deletion-minimal core with a site witness after each single deletion.

## F2: the sixty-position repetition

**Glyph 1 occurs at E3[66] and E3[126]**, using zero-based opener-stripped body positions. That pair alone kills **5,316/5,316 members, 100%**, exceeding the requested 90% criterion.

Both occurrences lie after every relevant switch. Their public phase difference is therefore exactly 60 and the same fixed body permutation acts at both positions. A fixed permutation cannot turn disjoint sets into intersecting ones. All seven banks satisfy `B intersection (B+60) = empty`, so the same fixed glyph preimage cannot serve both occurrences. This argument does not infer equal plaintext letters or depend on language, a copied-passage interpretation, source order or search budget. Each one-fact subproblem remains satisfiable; deleting a fact is not claimed to repair the rest of the whole packet.

The bank reason is exact. A separation of 60 on an 83-site ring is complementary to 23. A 23-site arc in a 3/4-gap bank must contain exactly seven gaps and both long gaps. It exists precisely when the cyclic index distance between the two four-site gaps is at most six. All seven chosen pairs have larger distance. Independent rule-level enumeration of all 351 old bank geometries gives **162 admitting lag60, 189 forbidding it**. This is a bank-property audit, not new Eye calls or an unknown-key campaign on those 162.

The separately sealed synthetic existence design uses public clocks 0/27/54 and one spare-site visit at 56. Its adjacent occupied banks are disjoint, its common opening positions agree, and its occupied-site union is all 83. F uses site 0; F2 uses distinct site 27, both with source rank zero at the witness coordinates. Any legal naming taking those sites to glyphs 22 and 1 realizes both facts. Its complete tables are independently checked. This demonstrates admission only; it is not a full Eye fit, readable message, natural-source/transport test, recovery gate or proposal asserted to satisfy all Eye facts.

## Independent verification and scope

The independent implementation imports neither the production model nor naming decoder. It reconstructs every retained table literally, agrees on all **{rec['Eye_null_domain_dictionaries']:,}** Eye/null domain dictionaries, verifies **{rec['deletion_minimal_cores']:,}** cores and **{rec['scalar_removal_witnesses']:,}** scalar removal witnesses, and checks independent matching counts on exposed calls where that finite counter completes. It re-encrypts **{rec['pilot_canonical_union_witnesses']:,}** canonical complete/partial exposed-union witnesses, **{rec['pilot_reencrypted_characters']:,} characters**; partial output verification grants no completeness. Raw per-member emitted classes are counted separately rather than falsely described as all individually replayed. All serialized complete tables and all four strict-null packet/rejection seeds also replay exactly. Historical pins, decoder build and AGENTS.md pass preservation checks.

These results exactly close the specified 5,316-member catalogue under the pinned framing. They do not exclude arbitrary body clocks, new banks, nonstatic charts, source-dependent clocks or other framings. No new cipher SIGNAL or Tier 2 promotion is claimed. There is no actual-input recovery attempt or fresh owner-gate credit.

## Freshness, resources and housekeeping

The safe committed-metadata audit covers requested steps 1004 and 1006–1102, explicitly parsing `used_ids` and `books`, and excludes tolerant/protected aliases before reads. It records 3,120 observations and reserves 320 book IDs. Missing descriptors at audit time are 1006/1011/1015/1016/1045/1050/1101/1102; protected absences and the own not-yet-committed reservation are disclosed. No new book was drawn, downloaded or used. Only exact reservation metadata were eligible in concurrent protected step namespaces.

There is one serial main research worker with numerical threads fixed to one. One 0.102-second exposed-synthetic timing probe briefly overlapped it, a recorded deviation from the one-worker request; it exited immediately. No persistent second worker or subagent ran, and no other process was touched. All helpers exit on completion. All task writes, caches and bulk are repository-local and bulk is ignored under `generated/ph1102/`; the manifest is split into compact parts to meet artifact limits.

Stage 0 delivered pending rows: zero. Closeout folds any newly delivered pending payload verbatim and records hashes in LEDGER_FOLD1102. IDEAS receives Tier 1 rows and five full plain-English daily sentences; existing map nodes and README are updated. AGENTS.md is unchanged. No private fixture or scratch search, historical Eye answer, protected scientific job, other-clone write, game/Steam/save/login, package install, contact/external research post, unrelated-process intervention, system/power change or event-log access occurred. Network use was Git delivery and the metadata fetch.

Regeneration order, dependencies, seeds and bulk hashes are in GENERATED_MANIFEST1102. The Python executable used is `/Users/vycdev/eyeloop/venv/bin/python`; the unqualified `python` shell alias was absent. One-shot guards prevent an accidental new Eye run. Replay commands document reconstruction; preserve sealed artifacts and do not overwrite them casually.

Checkpoint commits: Stage 0 `60138960d`; final catalogue `cbe506381`; decoder seal `71ea725c1`; Stage 2 `7a7cec3f1`. Final closeout ancestry and validation clocks are in FINAL_VALIDATION1102. Each executed stage is committed and pushed.

NEXT: {NEXT}
'''
 (ROOT/'notes/PHASEFORK_20261106.md').write_text(note)
 (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**Step 1102: No readable Eye text appeared.**

The frozen fork-respecting catalogues contain 3,538 phase settings and 1,778 early body-chart settings. None has a legal unary domain on the Eye Messages or any of four strict scrambled controls. A single repeated glyph sixty positions apart certifies every failure; fresh recovery gates and Eye decoding sweeps were skipped.

[Report](notes/PHASEFORK_20261106.md) · [Unary census](results/phasefork_1102_20261106/EYE_UNARY1102.json) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)

NEXT: {NEXT}
''')
 p=ROOT/'data/research-map.json';mp=read(p)
 for n in mp['nodes']:
  if n['id'] in ['common-clock-universal-norepeat','small-key-recovery-gate-controls']:
   n['observed']='Step1102: 5376candidate/5316frozen fork-respecting binary-phase and early-static-chart members; Eye0open and all4strictnulls0open. F2 E3[66]=E3[126]=1, lag60, exactly kills5316/5316; 26580independentdomains and5316cores verified. No freshgates/0Eye naming sweeps; no readable text. '+n['observed']
   n['limits']+=' Step1102scope: seven specified3/4gapbanks; binaryphases only; fixedpost49charts; 933framing. Exposed2swapcalls cap, no recoverycredit. 162otheroldgeometries admitlag60 at rulelevel only; not natural-screened or Eye-tested under new phases/charts.'
   n['next']=NEXT;n['evidence'].insert(0,dict(label='Step1102 fork catalogues, unary death and F2 bank proof',path='notes/PHASEFORK_20261106.md'))
 write(p,mp)
 manifest();mapcheck();clock('stage5_complete',gate='NOT_RUN_UNARY_DEAD',Eye_open=0,members=5316)
 write(R/'FINAL_VALIDATION1102.json',dict(status='PASS',start_utc=START.isoformat(),checked_utc=dt.datetime.now(dt.timezone.utc).isoformat(),awake_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds(),recount=pin(R/'RECOUNT1102.json'),seed_replay=pin(R/'SEED_REPLAY1102.json'),null_seed_replay=pin(R/'NULL_SEED_REPLAY1102.json'),theory=pin(R/'F2_THEORY1102.json'),preservation=pin(R/'PRESERVATION1102.json'),map_tests=11,artifact_budget='Checked on staged changes by checkpoint immediately after this receipt.',no_Eye_naming_or_selector=True,delivery_parent=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),pending_folded=len(folded)))
 extra=['notes/PHASEFORK_20261106.md','notes/IDEAS.md','README.md','data/research-map.json','research-map.html']+[r['path'] for r in folded]
 checkpoint('stage5 independent recount, F2 proof, ledger, map and final delivery',extra=extra)
if __name__=='__main__':main()
