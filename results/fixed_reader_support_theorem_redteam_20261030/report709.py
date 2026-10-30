#!/Users/vycdev/eyeloop/venv/bin/python
import json,pathlib,hashlib
p=pathlib.Path(__file__).resolve().parent
root=p.parents[1]
c=json.loads((p/'CENSUS.json').read_text()); clock=json.loads((p/'CLOCK.json').read_text()); ctl=json.loads((p/'CONTROLS.json').read_text())
lines=[]
for n,a in [(3,2),(4,2),(3,3),(5,2)]:
 x=[c[f'N{n}_A{a}_L{l}'] for l in range(1,5)]
 lines.append(f"| {n} | {a} | {x[0]['total']:,} | "+' / '.join(f"{z['suppressed']:,}" for z in x)+' | '+' / '.join(f"{z['returning']:,}" for z in x)+' |')
table='\n'.join(lines)
report=f'''# Fixed-reader support theorem: independent red team, step 709

**PROVED within the stated model; finite census agrees.** No readable text was sought or appeared. There are 203,328 fork/horizon instances, zero iff disagreements, and zero support-cost violations in the separate finite transposition menu. The theorem supplies no source frequency, S2 prediction, target measurement, weight, key-entropy estimate, or recovery credit.

## Definitions and proof

A deck D is a bijection from positions to named cards. For permutations p and q, write (p ∘ q)(x)=p(q(x)); the physical update is D'(i)=D(U_a(i)). Emission of input a is D(r_a) **before** this update. After two successive actions a then b, D''=D ∘ U_a ∘ U_b. Starting from the same deck, process the differing fork inputs a and b; lag 1 is the next emission, with no intervening common update. Lag j+1 emits reader c after j common actions w=(w1,...,wj), so U_w=U_w1 ∘ ... ∘ U_wj, with the empty product identity.

The two physical labels at that emission are D(U_a(U_w(r_c))) and D(U_b(U_w(r_c))). Since D is injective, equality holds exactly when V=U_a^-1 ∘ U_b fixes U_w(r_c). Thus absence of equality for **every** common word and next symbol through lag L is equivalent in both directions to Q_L=union of these reader images over |w|<L being contained in supp(V). The empty word contributes all A distinct readers, hence |Q_L|≥A. This is a statement for each fixed pair of actions and fixed readers, not an average over keys; it applies to all keys satisfying these hypotheses. All common words must be admissible.

Immediate covariance also follows physically: for any label permutation σ, E=σ ∘ D implies E ∘ U_w=σ ∘ D ∘ U_w and each emission is σ of its counterpart; this holds from the first shared action and for decks reached by arbitrary prefixes. This covariance is label relabelling, not a claim that unequal decks produce equal labels.

If U_a=S ∘ T_a and U_b=S ∘ T_b, V=T_a^-1 ∘ T_b. A representation of T_a using k_a transpositions touches at most 2k_a sites, and the support of a product is contained in the union of its factors' supports. Therefore |Q_L|≤|supp(V)|≤2(k_a+k_b), or ≤4k when both representations use at most k transpositions. These are bounds for **any specified representations**, not a claim that k is minimal. The minimal transposition length is separately N minus the number of cycles, including fixed points. At A=27 or 30 the reader-only bound gives k≥ceil(A/4)=7 or 8, respectively, only under these assumptions; it is not a new measured Eye constraint. Neither the necessary cost nor a finite census proves sufficiency, a frequency bound, or a theorem for every deck cipher.

## Complete finite protocol and results

The alphabet is 0..A−1, actions and reader injections are ordered, forks are ordered distinct letters, horizons are 1..4, and every word of each length below L and every next reader is tested. Literal route copies named card lists and physically updates both fork branches for each word; a separately written inverse-index route calculates V and propagates the reader set. The saved per-instance rows include both answers, Q size and first return through L; `none` means none through that L, not infinity. The compact [CENSUS.json](../results/fixed_reader_support_theorem_redteam_20261030/CENSUS.json) records all positive and negative counts, Q-size distributions, earliest-return distributions and disagreements.

| N | A | ordered fork cases per L | suppressed L1/L2/L3/L4 | returning L1/L2/L3/L4 |
|---:|---:|---:|---|---|
{table}

Totals use (N!)^A × N!/(N−A)! × A(A−1), except N5: 120² × 2 with readers (0,1). The N5 normalization covers all 20 ordered distinct reader pairs: choose a coordinate permutation h taking (0,1) to the pair and replace each U by h ∘ U ∘ h^-1. This is a bijection on ordered action pairs, preserves every equality and Q size, and each pair has the same aggregate count. Thus multiplication by 20 gives the full ordered-reader totals, although the saved census is the normalized domain. Initial identity labels suffice because any initial deck is a bijective relabelling; all six decks were separately checked on 30 N3 action/fork fixtures and all four horizons.

The separate N5 menu deduplicates permutations, not generating words: 46 distinct T values have minimal distances 0:1, 1:10, 2:35. Two S values (identity and (0 1 2 3 4)), 46² ordered T pairs each, give 4,232 pairs and 16,928 horizons. Cycle counts independently determine minimum distances. All 4,232 satisfy |supp(T_a^-1 T_b)|≤2(k_a+k_b), and all 7,742 suppressed horizons satisfy |Q_L|≤support. An equality witness for the full bound is identity S and T_a, T_b=(0 1), readers (0,1), L=1: Q size=support=2=2(k_a+k_b). The menu has 162 pairs attaining the support bound, including the zero case. Failure to find another witness in this menu would not strengthen the general theorem.

## Controls and pilot

The noncommuting hand fixture uses U0=(01)=[1,0,2], U1=(012)=[1,2,0], readers (0,1), initial deck [0,1,2], fork 0/1 and common actions 0,1, then reader 0. Left decks are [1,0,2] → [0,1,2] → [1,2,0]; right decks are [1,2,0] → [2,1,0] → [1,0,2]; both emit 1. On the same actions, U0(U1(0))=0 while the deliberately reversed path computes U1(U0(0))=2. This explicit faulty implementation is caught by the hand expectation. The off-by-one mutant includes one extra word layer and fails the independently enumerated N3 fixture U0=[0,2,1], U1=[2,0,1], readers (0,1): correct suppression is true at L1 and false at L2, with Q sizes 2 and 3. The faulty L1 reports false.

Q1 is exactly the reader set, identity forks immediately return, relative derangements return at no tested lag, and Q sizes are monotone; relabellings and all N3 coordinate conjugacies preserve outcomes on the selected 30 fork fixtures. Serialized success, refutation, empty, budget, count-fault and scope-fault branches have explicit expected outcomes. Pilot covers all 432 N3/A2 ordered forks across four horizons, physical and set routes, both returning and suppressed cases, lexicographic first returning witness, independent serialization/summary rebuild and receipt writing. The pilot scaled forecast for the remaining census was {ctl['pilot_forecast_seconds']:.2f}s; twice that plus 1,200s reserve fit within {ctl['remaining_seconds']:.1f}s remaining. This simple size-scaling forecast is not a general runtime bound; the full rerun through validation took {clock[-1]['elapsed_seconds']:.3f}s. One harness repair was necessary before the authoritative full rerun: the off-by-one mutant had not actually been tested, and the summary and scope replay were not independent enough. The defect, fix, and rerun are recorded in [REPAIR.json](../results/fixed_reader_support_theorem_redteam_20261030/REPAIR.json).

A third direct enumerator checks all 8,208 N3 ordered fork cases, and 200 deterministically stratified cases across all four domains. A separate reducer reconstructs all JSON counts from the saved rows, and the report table is generated from those counts. Saved scope-edge paths are replayed by a separate state checker; pilot and transposition witnesses receive an additional [independent audit](../results/fixed_reader_support_theorem_redteam_20261030/WITNESS_AUDIT.json). [VALIDATION.json](../results/fixed_reader_support_theorem_redteam_20261030/VALIDATION.json) records these checks; the finite receipts establish only their stated domains.

## Scope-edge witnesses

The deterministic guard emits the next cyclic position's card if the candidate equals the branch's last emitted label; otherwise it emits the candidate. It updates by the original U after emission and stores the emitted label. The moving-reader machine uses position (r_c+offset) mod N, emits its card, updates by U, then stores emitted label mod N as its next offset. Both start with no prior label/offset 0, and their fork emissions establish state. These are fully specified toy extensions, not general extension theorems.

Both lexicographically first witnesses are N3, U0=U1=identity, readers (0,1), fork 0/1, L1. The naive fixed-reader criterion predicts a return because V is identity. In the guard machine, the branches emit fork labels 0/1; next reader 0 emits 1/0 and next reader 1 emits 1/2, so no return. In the moving-reader machine, offsets after the fork are 0/1; next reader 0 emits 0/1 and reader 1 emits 1/2, again no return. Every branch is saved and independently replayed in [EDGES.json](../results/fixed_reader_support_theorem_redteam_20261030/EDGES.json). Search order was N=3..5, lexicographic ordered action/readers/forks, L=1..3, with a ten-minute bound per extension; both stopped after the first of the bounded menu, establishing minimum N and L in that order, not exhaustion or a universal claim. The fixed-reader guard-free theorem is untouched.

## Reproduction and provenance

Conservative task start 2026-10-30T12:46:29Z, hard awake cap three hours with 20 minutes reserved; the machine was specified nonsleeping, so UTC elapsed is conservative. One Python process, no numerical worker pool. Checkpoints and timings are in [CLOCK.json](../results/fixed_reader_support_theorem_redteam_20261030/CLOCK.json). Synthetic permutations and card names only; no Eye input, fit, source data or natural text used. Historical results and shared ledgers remain untouched.

From the repository root, run:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/fixed_reader_support_theorem_redteam_20261030/enumerate709.py
/Users/vycdev/eyeloop/venv/bin/python results/fixed_reader_support_theorem_redteam_20261030/audit709.py
/Users/vycdev/eyeloop/venv/bin/python results/fixed_reader_support_theorem_redteam_20261030/report709.py
```

Run outputs with timing fields and the manifest will vary with elapsed time; deterministic numerical receipts and report conclusions are reproducible. Bulk rows live in ignored `generated/rows.jsonl`. [MANIFEST.json](../results/fixed_reader_support_theorem_redteam_20261030/MANIFEST.json) lists byte sizes and SHA-256 for the four named step685 inputs and delivered receipts, source scripts, and bulk rows, excluding itself and this report to avoid recursion. Only those named step685 dependencies were pinned; IDEAS/research-map were checked for the scoped 685 precedent. No other clone was written.
'''
(root/'notes/FIXED_READER_SUPPORT_THEOREM_REDTEAM_20261030.md').write_text(report)
inputs=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon34_20261030')
paths=[inputs/x for x in ('THEORY.md','machines685.cjs','controls685.cjs','COVARIANCE.json')]+[p/x for x in ('enumerate709.py','audit709.py','report709.py','WITNESS_AUDIT.json','CENSUS.json','CONTROLS.json','EDGES.json','PILOT.json','TRANSPOSITIONS.json','VALIDATION.json','CLOCK.json','REPAIR.json','generated/rows.jsonl')]
manifest={str(x):{'bytes':x.stat().st_size,'sha256':hashlib.sha256(x.read_bytes()).hexdigest()} for x in paths}
(p/'MANIFEST.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
