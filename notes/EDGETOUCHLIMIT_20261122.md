# EDGETOUCHLIMIT · Step 1643 · Lane 3

The short-return clauses can always be hit with at most three touches per update on the pinned three-way opening tree. The unrestricted pilot gave **0/4 width-four contradictions in English and 0/4 in Finnish**, so the run stopped at the frozen pilot gate. No readable text appeared.

## The capacity test

The test uses the step 1616 body framing and retains phase-incompatible same-glyph sightings connected by at most 32 trie edges, including paths across bodies. A sighting is taken before emission. The common reset gives the root deck, and at any fixed deck a ciphertext glyph identifies its unique reader and deterministic action. This gives one deck per ciphertext prefix. Each edge is named by the first-encounter ID of its child prefix. [Predecessor framing](COMPACTTOUCH83_20261122.md) · [Frozen protocol](../results/edgetouchlimit_1643_20261122/FREEZE.json)

Under the +1 pull convention, pure advance sends the card at site `s` to `s−1` modulo 83. A card that follows pure advance has invariant phase `s+d` at depth `d`. A glyph observed at depth `d` has phase in the floor-reader set shifted by `d`. If the two reader-phase sets are disjoint, the glyph must depart from advance on at least one edge of the path between those sightings.

For the pinned width-four rule, a row pulls from `T_a(i)+1` modulo 83 at output site `i`, where `T_a` is identity for row zero and has four nonfixed sites for each other row. At a fixed site of `T_a`, the actual card equals the pure-advance card. At every nonfixed site it differs because the deck is a permutation. Counting mismatched output sites counts exactly the distinct glyphs whose destinations differ from their pure destinations. Thus a physical update supplies at most four true edge/glyph incidences. Each distinct incidence in the path clauses is a Boolean. Incidences outside the clauses can be omitted from the relaxation by setting them false. Both arms require every path clause to be hit, and the capped arm also limits the number of true incidences on each edge to four.

## Why these paths cannot force width four to fail

For each pair, choose its deeper sighting, breaking depth ties by prefix ID. Its incoming edge lies on the connecting path because the chosen sighting is strictly below the lowest common ancestor. Assign the pair's glyph to that incoming edge. All glyphs charged to the incoming edge of a state are among the distinct glyphs emitted at that state. The number of charges is therefore at most the state's outdegree. This works for any collection of the stipulated pair clauses, regardless of cutoff or phase domains, and also when the sightings come from different bodies.

Every framed pilot trie had maximum outdegree three, as required by the pinned pairwise opening lengths. The matching suffix shuffles preserve those lengths. This geometric bound explains why a global minimum touch count, such as step 1616's 107, can coexist with low per-edge loads in this relaxation. The assignments certify path feasibility only.

## Independent proof checks

The solver used the indexed trie and bitmask paths. The verifier reconstructed all clauses and edge IDs with full prefix tuples and independently checked every feasible witness. If the endpoint assignment exceeded the cap, the solver branched over every unsaturated edge of an unhit path. The verifier recomputed the unhit clause and every available choice from the selected literals. A refutation ends each branch at an unhit path with every edge saturated.

- All **17,408** tiny clause families agreed with exhaustive touch masks in both arms. The verifier checked **12,070** refutations including two at capacity four. The cutoff toy included gaps 31 and 32 and excluded gap 33.
- **4,608** tiny physical packets replayed **36,864** emissions and hit **7,104** raw paths. Literal deck replay and the inverse-site replay agreed.
- The aggregate counterexample has a sum of independent minima of **10** and **12** total slots. Nine glyphs need one of the same two edges, which together supply only eight slots. The cap-four refutation checked **252** nodes. Four deliberately corrupted certificates were rejected.
- An 83-card physical control used the pinned floor readers, a common reset, and one ten-touch row. Five glyphs were observed both before and after the same update across its synthetic branches. The five resulting singleton paths form a deletion-minimal conflict on edge **6**. The uncapped witness passed and the verifier replayed the five-node cap-four refutation. [Precheck and physical witness](../results/edgetouchlimit_1643_20261122/PRECHECK.json)

## Matched pilot and stop rule

Each trio used the same step 1616 text, reset, reader layout, and opening geometry. Every width-four packet also supplied a separate opening-preserving suffix shuffle. Across the **32** packets, both arms returned independently checked feasible witnesses. The **24** plants replayed **24,648** emissions, and their full physical touch masks passed the arm-specific limits. The unrestricted masks peaked at **83** touches, width-four masks at **4**, and pure-advance masks at **0**. The pure arm supplied zero path clauses.

| Capped and uncapped feasible | English | Finnish |
| --- | ---: | ---: |
| Width four | 4/4 | 4/4 |
| Unrestricted | 4/4 | 4/4 |
| Pure advance | 4/4 | 4/4 |
| Suffix shuffle | 4/4 | 4/4 |
| Certified unrestricted contradictions | 0/4 | 0/4 |

The unrestricted packets had **129–176** raw paths, and their checked endpoint assignments peaked at **one or two** touches. The pilot required at least **3/4** certified contradictions per language. Confirmation and the single public evaluation remained closed. The run adds no numbered Eye fact or conflict handoff. [Pilot, packet witnesses, and timings](../results/edgetouchlimit_1643_20261122/PILOT.json)

## Resources and replay

The conservative start was **2026-11-22 23:12:04 UTC**. The pilot checkpoint landed at **255.0 measured awake seconds** after start and the worker used **9.35 CPU seconds**. Precheck and pilot together took **9.42 awake seconds**. The one worker exited normally and was reaped. Both stage starts had **127.03 GiB** free. [Start](../results/edgetouchlimit_1643_20261122/START.json) · [Worker closeout](../results/edgetouchlimit_1643_20261122/RUN.json)

The compact receipts retain inputs by seed and hash, synthetic pilot touch witnesses, and the explicit wider physical control. The four pre-existing public book bodies under `generated/eg1279/books/` remain the named inputs required for regeneration. The task scratch directory was empty at closeout and removed. Scratch never reached the 1 GiB cleanup threshold. To regenerate and independently check the pilot, run this from the repository root.

```sh
PYTHONPATH=scripts ~/eyeloop/venv/bin/python -B - <<'PY'
from etl1643_run import OUT, canonical, panel, read
saved = read(OUT / "PILOT.json")
replayed = panel("PILOT", lambda: None)
assert canonical(replayed) == canonical({k: saved[k] for k in replayed})
print("Pilot receipts and witnesses match")
PY
```

NEXT: Test width-four feasibility with shared card locations and phase continuity along untouched edges on fresh synthetic forks.
