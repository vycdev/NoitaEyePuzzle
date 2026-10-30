from common742 import *
from tables742 import write_all

def main():
 clock('delivery_before');final=read(D/'FINAL.json');pilot=read(D/'PILOT_SUMMARY.json');controls=read(D/'controls.json');sizes=read(D/'ENCODING_SIZES.json');transfer=read(D/'TRANSFER.json');validation=read(D/'VALIDATION.json');repairs=read(D/'REPAIRS.json');write_all()
 used=(D/'EYE_STARTED').exists();cprange=[min(r['cp']['variables'] for r in sizes),max(r['cp']['variables'] for r in sizes)];cnfrange=[min(r['cnf']['clauses'] for r in sizes),max(r['cnf']['clauses'] for r in sizes)]
 text=f'''# Step 742: compiled deck-free WF relaxation

No new readable text appeared. The eyes were {'used once for status only' if used else 'not used'}. **{final['verdict']}**; arbitrary-deck cells excluded: **{', '.join(final['excluded']) or 'none'}**. All verdicts have weight zero; no Eye key bits are claimed removed.

Start **2026-10-30 18:01:15 UTC**, four-hour measured-awake cap, last 25 minutes reserved for delivery. Wall time is conservatively charged as awake time on the owner-described nonsleeping Mac. Each computational/native solver runs serially with one worker/thread; Python is the required absolute venv executable. Stage clocks and checkpoints: [CLOCK.jsonl](../results/wf_compiled_relaxation_20261030/CLOCK.jsonl).

## Exact compilation and sizes

[THEORY_C.md](../results/wf_compiled_relaxation_20261030/THEORY_C.md) proves both encodings equivalent to 736's exact relaxation: the public prefix permutation auxiliaries are uniquely determined by the shared letters/selectors, and only the original within-body comparisons through L are imposed. Both include unequal pairs, shared opening-tree letters, distinct siblings and every exceptional crossing. A41 covers all legal smaller alphabets in these 40 cells. A42 is illegal. No deck entry is modelled.

CP-SAT compiles integer public-permutation wiring, action-group tables and emission element constraints. The separately written CNF builder compiles seven-bit wiring, one-hot letters/groups, globally shared selectors, and explicit XOR inequalities. No lazy window nogoods remain. Both reuse the byte-pinned 736 sound equal-chain reducer; an immediate reducer contradiction is one shared proof with two native empty-constraint confirmations, not two independent reducer proofs. Exact source copies and pins: [PINS.json](../results/wf_compiled_relaxation_20261030/PINS.json).

The Eye-independent size template has nine published body lengths and 1,027 distinct nominal edge labels, hence 1,027 tree nodes and 11,622 local pairs at L12. This is a compile-only structural skeleton, not a legal 1,027-face planted deck. CP uses {cprange[0]:,}–{cprange[1]:,} variables; CNF uses {cnfrange[0]:,}–{cnfrange[1]:,} clauses. Native CP-SAT internal clause counts are not exposed; its explicit constraint counts are reported instead. Every cell's variables, constraints/clauses, measured compile seconds and compile hash are in [ENCODING_SIZES.json](../results/wf_compiled_relaxation_20261030/ENCODING_SIZES.json) and [SIZES_TABLE.md](../results/wf_compiled_relaxation_20261030/SIZES_TABLE.md). Inclusive pilot caps include compilation and native loading/search.

## Controls completed before first pilot call

{controls['toy_word_keys']:,} exhaustive N11 A3/4 word/selector assignments, modulo all 11! deck face renamings, satisfy both compiled encodings. All {controls['toy_status_fixtures']} equality-pattern feasibility fixtures agree with independent brute force and both unchanged 736 encoders. Degenerate toy action choices are retained, including duplicated actions. This is an exhaustive four-position domain, not a claim about arbitrary toy message lengths.

All 80 full-size uniform-deck witnesses (64 exact 736 plants plus 16 fresh namespace-742 plants; 40 English/40 Finnish; eight cells; TB3/A+BE3; all nine bodies/1,027 characters) satisfy the independent physical checker and both integer/bitwise auxiliary extensions. {controls['pinned_full_size_SAT']}/8 complete nine-body pinned native controls return SAT in both encoders. **{controls['unaided_both_SAT']}/8 unaided full-size plants return SAT in both encoders**; any remaining caps are an explicitly measured SAT-instrument limitation, never a legal-key exclusion. No recovery credit is claimed. Eight full-size UNSAT fixtures have a hand proof: two distinct root children are both forced to letter0 by gap3. Both encoders return UNSAT in all eight.

Seven actual wrong consumers are caught: composition order, reader off by one, gap off by one, selector sharing dropped, opening-tree sharing dropped, unequal pairs dropped, and crossing edge wrong. The serialized gate/futility validator, complete nine-body checker, whole-pilot validator, seal/replay/rebuild adapters, standard Node loader on synthetic messages-shaped input, gap match/mismatch paths, all seven final verdict branches, and Markdown renderer were rehearsed before the first pilot. [CONTROL_CHECKLIST.json](../results/wf_compiled_relaxation_20261030/CONTROL_CHECKLIST.json) names every VERDICT consumer and its DONE receipt. Descriptive tables/scope are explicitly late and cannot gate a verdict.

## Frozen power pilot

[PILOT_PLAN.json](../results/wf_compiled_relaxation_20261030/PILOT_PLAN.json) was committed before exclusive PILOT_STARTED. Sixteen saved K0 blocks include all four 736 anchors, plus twelve more split six/six across the same two saved bulks. Eight uniform no-double blocks use the same sampler as 736. K0 at both frozen attempts receives priority over report-only streams. Each first encoder has 60 inclusive seconds; CNF runs only on first-encoder UNSAT, also 60 seconds. Only two UNSAT results count as joint UNSAT. A first-encoder SAT is real local feasibility, not hidden among caps. A second non-UNSAT K0 outcome makes 15/16 unreachable for that cell; subsequent views are NOT_RUN. No block, encoding, threshold or cap changed after the first pilot call. One predeclared L24 retry follows failure at L12, under the same one-hour stage limit.

'''
 text+='**All 12 joint UNSAT views were proved by the unchanged shared reducer. No nonempty compiled instance returned SAT or UNSAT within the pilot cap.** Thus this study added no completed compiled-search proof beyond that reducer.\n\n'+(D/'PILOT_TABLE.md').read_text()+'\n'+(D/'COST_TABLE.md').read_text()+'\n'
 text+='Exact per-cell binomial pass chances for at least15of16, computed by the real finalizer (iid Bernoulli assumption for this calculation only; no independence claim for repeated cell views):\n\n'
 for r in final['binomial_per_cell']:text+=f"- True rate {r['rate']}: {r['pass_at_least15of16_exact']} = {r['decimal']:.12f}.\n"
 text+='\nThe three-cell joint chance is not determined by marginal rates without a dependence assumption. The gate requires each cell separately. Uniform controls never gate.\n\n'+(D/'ANCHORS_TABLE.md').read_text()+'\n'
 text+=f"Stage 3 took {pilot['stage_seconds']:.3f} seconds, including 0.078 seconds of end bookkeeping beyond the nominal 3600-second boundary. Gates: {json.dumps(pilot['gate_by_L'],sort_keys=True)}. The four anchor statuses above are compared directly against the committed 736 rows. Solver seconds, native status, compilation sizes and caps are retained per call; aggregate table seconds are inclusive process seconds. [PILOT_SEAL.json](../results/wf_compiled_relaxation_20261030/PILOT_SEAL.json) pins outputs before report consumption. [SPECIFICITY.json](../results/wf_compiled_relaxation_20261030/SPECIFICITY.json) is descriptive only; the hour boundary left only one shortened cross-cell call, UNKNOWN, so no specificity conclusion is claimed.\n\n"
 if not used:text+='The frozen power gate failed, so Stages 4 and 5 were forbidden and did not run. No raw Eye file was opened, hashed, copied, loaded or fitted; the committed Eye gap receipt was not opened. This is COMPILED_WEAK on the declared budget, not a mathematical assertion that the relaxation is always feasible.\n\n'
 else:text+='Stage 4 fresh controls and UNPOWERED_CELL qualifiers are in STAGE4.json. PROTOCOL_C was committed before exclusive EYE_STARTED, and the gap receipt was checked first. SAT assignments were never retrieved, decoded, scored, printed, saved or extended. Every individual Eye UNSAT is limited to its tested cell, common resets and this sole reading, for all legal alphabets and all 83! initial decks.\n\n'
 text+='## Transfer and wider-grid cost (report only)\n\n'+(D/'TRANSFER_TABLE.md').read_text()+'\n'
 text+=f"The 1,722 wider WF cells retain the theorem; 1,599 use A<=41 and 123 degenerate cells only A<=3. Geometry-specific UNSAT does not transfer without solving that exact geometry. The four original WF cells give a mean both-encoder compile time of {transfer['forecast']['WF_mean_both_compile_seconds']:.3f}s on the synthetic skeleton, or {transfer['forecast']['1722_times_mean_compile_seconds']:.1f}s under linear 1,722-cell extrapolation. Both 60-second solver caps alone would permit 206,640 seconds. New hole widths alter action groups and propagation; neither extrapolation is a timing guarantee. No wider-grid Eye test ran. Secret K0/near-class action tables do not reduce to these public compiled tables. Ledger/map inventory and scope conditions are in [TRANSFER.json](../results/wf_compiled_relaxation_20261030/TRANSFER.json); running 740/741 entries were omitted.\n\n"
 text+='## Validation, repairs and delivery\n\nEvery pilot (and, if applicable, Eye) UNSAT is rechecked from the committed seals; eight saved K0 blocks are independently physically re-encrypted from saved source key/plaintext packets. All 40 synthetic compilation hashes are rebuilt. Every primary table is reconstructed in an empty directory, with canonical JSON and Markdown equality. [VALIDATION.json](../results/wf_compiled_relaxation_20261030/VALIDATION.json) records the receipts.\n\n'
 text+='Repairs: '+json.dumps(repairs,sort_keys=True)+'. All compilation design, L choices, source block selection, frozen caps and threshold are post hoc to 736, and pre-pilot here. No 736 Stage A solver was rerun or changed. No running 740/741 note/result, private fixture, historical Eye answer, game/save/login, external post/contact, other process, power/event log, system setting or global installation was touched. Other-clone inputs were read only. Shared ledgers/maps/AGENTS and other pending files remain untouched. All task/temp/cache/bulk writes are repository-local. The owner-reported loop restart left commits and files intact; validation completed successfully, and the same campaign resumed without repeating the pilot. The original four-hour clock remained active and wall time across the restart was charged conservatively.\n\n'
 text+='[REPRODUCE.md](../results/wf_compiled_relaxation_20261030/REPRODUCE.md) gives the exact commands and spent-run boundary. Only owned files and notes/pending/step742_IDEAS_ROWS.md are committed; staged artifact budget checks pass before each commit.\n'
 nexttask='Search exhaustive small WF systems for a stronger action-independent short-gap invariant, then prove or refute it at N83 without Eye data.'
 text+='\nNEXT: '+nexttask+'\n'
 note=ROOT/'notes/WF_COMPILED_RELAXATION_20261030.md';note.write_text(text)
 pending=ROOT/'notes/pending/step742_IDEAS_ROWS.md';pending.parent.mkdir(exist_ok=True)
 pending.write_text(f'''Step 742 compiled two exact deck-free WF relaxation encodings and completed exhaustive toy, full-size witness, faulty-consumer and pipeline controls. The frozen K0 power study returned {final['verdict']}; the eyes were {'used once for status only' if used else 'not used'}, no new readable text appeared, and no Eye key bits are claimed removed.

|Tier|ID|Idea and exact scope|Status|Evidence|Weight|
|---|---|---|---|---|---:|
|1|742a|Compiled integer/bitwise public-prefix wiring for 40 WF-catalogue cells, arbitrary initial decks, common resets, one reading; L12 and frozen L24 retry|{final['verdict']}|[Report](../WF_COMPILED_RELAXATION_20261030.md); [pilot](../../results/wf_compiled_relaxation_20261030/PILOT_TABLE.md)|0|
|1|742b|Report-only transfer to 1722 wider WF dials and public-action families; secret K0 tables not covered|DESCRIPTIVE|[Scope](../../results/wf_compiled_relaxation_20261030/TRANSFER_TABLE.md)|0|

NEXT: {nexttask}
''')
 manifest=[{'path':str(p.relative_to(D)),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(G.rglob('*')) if p.is_file()]
 save(D/'BULK_MANIFEST.json',manifest)
 import numpy,ortools,pysat
 save(D/'DEPENDENCIES.json',{'python':sys.version,'numpy':numpy.__version__,'ortools':ortools.__version__,'python_sat':pysat.__version__})
 clock('delivery_checkpoint')
if __name__=='__main__':main()
