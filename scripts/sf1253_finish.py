"""Compact documentary closeout for the failed Stage2 pilot; no new search."""
from sf1253_audit import *

def main():
 clock('closeout_start');grade=read(R/'GRADE_B_s2_pilot.json');assert not grade['passed'],'Passing ladder needs its own complete report'
 assert (R/'SEAL_B_s2_pilot.json').exists();audit_main=__import__('sf1253_audit').main;audit_main()
 audit=read(R/'AUDIT1253.json');g=grade['grades'];elapsed=clock('research_and_replay_finished')
 def num(x):return f'{x:,}'
 anatomy=[]
 for row,ar in zip(g,audit['pilot_reproduction']):
  z=row['anatomy'];anatomy.append('|'+('EN'if row['tag'].endswith('_0')else'FI')+'|'+row['status']+'|'+f'{row["seconds"]:.3f}'+'|'+num(z.get('nodes',0))+'|'+num(z.get('contradictions',0))+'|'+str(z.get('max_depth'))+'|'+str(z.get('best_prefix_equations'))+'/1027|'+str(ar['guided']['discoveries'])+'|')
 counts=read(R/'EXHAUSTIVE1253.json');total=counts['total_keys']+counts['unknown_B']['keys_enumerated']
 content=f'''# SWAPFIND — step 1253, lane 2

**B supplied, s=2: {grade['plant_successes']}/2 fresh pilots certified. Both searches capped.**
Whole plaintext and card names were given, yet no legal fitted key was returned.
The four-plant/two-null cohort, wider s, unknown B and L100 are **not eligible and
not run**, as required by the first-rung stop. No newly readable text appeared;
the prose was supplied as input. Capped search is UNKNOWN for family exclusion.
The full family's known-letter minimum remains **not established**.

|Pilot|Result|Inclusive seconds|Nodes|Contradictions|Max branch depth|Best leading endpoint count|Supplied-witness discoveries|
|---|---|---:|---:|---:|---:|---:|---:|
{chr(10).join(anatomy)}

The best leading count is the most simultaneously satisfied initial equations at
any searched node, not recovered letters or full-message coverage. The fixed order
is emission time, then body index, across all nine bodies. Contradictions and depth
histograms are retained in `GRADE_B_s2_pilot.json`. The first-hit partition remains
branch-heavy: many legal replacement values survive an individual failed endpoint,
and each choice must replay earlier endpoints. A post-answer supplied-witness
walk reaches exact endpoint agreement in the last column's discoveries. It checks
that repeated-letter paths retain the planted branch; it is not recovery or a
post-answer regrade. No supports were supplied to the production pilots.

NOVELTY1253: Unlike 1245 matrix SAT, 1249 chronological SMT arrays and 1250
power-consensus/residual CP-SAT, this solver discovers changes directly from failed
endpoint paths. Unknown residuals provisionally close assigned permutation chains
and leave untouched sites fixed. Every legal alternative differs first at some
unfixed row visited by the failed path. Search branches over every legal value at
that row and pins earlier path rows to the provisional values, partitioning all
completions exactly. Repeated occurrences of each letter are replayed together.
Single-hit endpoint partners are ordered first, without discarding multi-hit
possibilities. Unknown B rows use the same mechanism without a support bound.
This is repository-relative novelty. Code/protocol freeze **216b1e024** was pushed
before either recovery pilot was generated; all frozen bytes remain unchanged.

The 1250 encoder, exact-support generator and independent physical certifier are
function-identical copies, with task-local bookkeeping and pins. The model is
83 cards, A27 readers 3a, emit before update, U_a(x)=B[T_a(x)], support(T_a)≤s,
and nine reset bodies totaling 1,027 characters (98–136 per body). Plants use exact
support s; no no-double filter. **B supplied is a sub-case with more given than
the family allows.** Whole plaintext and initial card names are also supplied.
Success requires a legal key re-encrypting every body; original-key equality is
unnecessary. These supervised tests give no owner recovery-gate credit.

Correctness: ten full-size known-key endpoint/physical/native replays pass
**10,270 characters**; 18 reduced exhaustive sets at 6/8/10 cards, s=2/3, plus one
four-card unknown-B set agree exactly with brute force (**{num(total)} total keys**).
Two injected reset/interior emission faults are rejected by both replay and solver.
An initial known-B-only control pass is preserved; the complete final rerun follows
the prospective unknown-B extension. No correctness check failed.

Fresh works reserved before controls: PG75310 (*The secret of the caves*), PG75314
(*Emmanuel Appadocca*, volume 2), and Finnish Wikisource *Kuoleman kynnyksiltä* and
*Hirsalassa*. The 1250-style audit checks provider IDs, whole/distinctive titles and
linked Gutenberg/Runeberg aliases against committed reservations, including
1245/1246/1249/1250; it is not an exhaustive anthology census. A27-folded paragraph
windows undergo the pinned S3 projection: patched prose, not untouched natural text.
Sources, source recipes, seeds and schemas are pinned. Both outputs were hash-sealed
before grading; this is procedural separation, not OS blinding. The audit reproduces
both input/answer packets and verifies all historical and frozen implementation pins.

Start **2026-11-10T12:17:43Z**; hard deadline **15:47:43Z**. Research/replay checkpoint
**{utc()}**, **{elapsed:.1f} charged awake seconds**. The nonsleeping Mac's UTC elapsed
is charged conservatively. Every stage checks time and ≥6 GiB free space; one
single-thread solver child runs at a time, foreground timed and reaped. The 300s
call cap includes setup, search and replay; 2s is reserved for output. Compact
receipts: `results/swapfind_1253_20261110/`; ignored bulk/cache/temp:
`generated/sf1253/`. `scripts/sf1253_audit.py` reproduces inputs and branch membership
without search; the bulk manifest lists source restoration and regeneration.
No Eye/private/forbidden-generated input, game/account, install, external research
post, other-process intervention, system/power setting or event-log access. Shared
ledgers/maps are untouched; only this step's pending rows are supplied. No SIGNAL.

Tracked row: **2026-11-10 | 1253 | exact first-hit discovery v1 | B supplied, s=2,
83 cards/A27, B∘T_a | known letters needed: not established; all 98–136/body plus
card names fail | 300s/pilot; 600s cohort not reached.**

NEXT: Add sound multi-endpoint support propagation to first-hit discovery with B
supplied at s=2, proving it against reduced exhaustive sets before fresh pilots.
'''
 (ROOT/'notes/SWAPFIND_20261110.md').write_text(content)
 pending=f'''# Step 1253 — lane 2 pending rows

The exact first-hit solver passed its correctness checks, but certified {grade['plant_successes']}/2 fresh practice cases even with the whole text, card names and shared shuffle supplied.
Both searches capped, so the ladder stops; no new readable text appeared and the full-family known-letter minimum remains unestablished.

|Tier 1 hypothesis|Test and expected observation|Result|Numerical evidence|
|---|---|---|---|
|SWAPFIND1253: failed endpoint paths can discover small per-letter changes with B supplied.|Exact first-divergence branches, frozen before fresh EN/FI s=2 pilots; expect legal full-message replay within 300s.|UNCLEAR; search capped, no family exclusion or recovery-gate credit.|{grade['plant_successes']}/2 certified; {', '.join(f"{r['seconds']:.3f}s"for r in g)}; no cohort/null/wider/unknown-B runs.|
|SWAPFIND1253 semantic qualification.|Known-key replay, full reduced solution-set equality, injected ciphertext faults.|PASS; semantics only.|10,270 characters; 19 exhaustive sets/{num(total)} keys; 2/2 faults rejected.|

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
|2026-11-10|1253|Exact first-hit discovery v1|83 cards/A27, U_a=B∘T_a, support≤2; B supplied (more given than family allows), whole text and card names supplied.|Not established: all 98–136 letters/body (1,027 total) fail.|300s/pilot; 600s cohort not reached.|

Report: [SWAPFIND](../SWAPFIND_20261110.md). Receipts: `results/swapfind_1253_20261110/`. No shared ledger/map changes, Eye input, new SIGNAL or gate credit.

NEXT: Add sound multi-endpoint support propagation to first-hit discovery with B supplied at s=2, proving it against reduced exhaustive sets before fresh pilots.
'''
 (ROOT/'notes/pending').mkdir(parents=True,exist_ok=True)
 (ROOT/'notes/pending/step1253_IDEAS_ROWS.md').write_text(pending)
 dump('RUNTIME1253',dict(utc=utc(),start=START.isoformat(),deadline=DEADLINE.isoformat(),charged_awake_seconds=elapsed,production_workers=1,all_children_reaped=all(row['anatomy'].get('reaped')for row in g),stage2='pilot failed; ladder stopped',cohorts_run=0,nulls_run=0,Eye_reads=0,tracked_known_letters=None))
 clock('closeout_complete');checkpoint('final SWAPFIND report receipts pending rows and input audit')

if __name__=='__main__':main()
