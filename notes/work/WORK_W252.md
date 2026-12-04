# W252 — Decide the first independent-phase branch of the three-class deal (Codex worker, GPT-6.2 Sol, 2026-12-04T04:56:58Z–2026-12-04T05:50:30Z UTC)

## Result

I tested the one-reset shared-chart model with E1 fixed to phase 0 and the other eight phases free.
Both exact one-class searches reached their caps across the same 6,561 phase vectors.
The physical replay validated all 2,919 learned interval clauses. The searches yielded neither a projected chart nor a closed contradiction.
The E1 phase-0 branch and the full three-class reset law remain unresolved.

## Test as fixed before running

Registered 2026-12-04T04:58:33Z before reading or hashing either derived Eye input and before generating controls. [I2139-3](../IDEAS.md#L44768) proposed the missing-to-doubled recurrence. [W049](WORK_W049.md) tested a supplied chart. [W203](WORK_W203.md) excluded the intact, no-reset projection across all independent phases. [W236](WORK_W236.md) allowed one intact cut per panel, but its joint window-clause run capped at 120 solver CPU seconds after 4,380 charts. Its checked radius-eight proof applies to a common-phase-2 candidate. The W236 mixed search included the W252 branch without deciding it separately. The targeted ledger and research-map search found no completed restricted branch. W252 fixes only E1 to phase 0 and factors the cut-window clauses through an ordered boundary variable.

- **Inputs and framing.** Use the two named derived files, the cited W236/W203 model and reconstruction code, and the W049 synthetic trace generator. Use E1,W1,E2,W2,E3,W3,E4,W4,E5. Drop raw trigram zero, then start at zero-based body cell 24 + phase. Keep every complete triplet through the tail. Fix E1 phase 0 and leave each other phase independently in {0,1,2}, giving 6,561 phase vectors. Use one shared membership bit per glyph with glyph 64 in the projected class. For each selected phase admit no cut or a cut at any interior triplet boundary. Each side must have at least one triplet. Keep all triplets and allow a fresh entering state at the sole cut.
- **Projection.** For a segment, take the prefix sums of class count minus one, including both endpoints. Their range must be at most one. A window of length L whose glyph-occurrence count in the class is at least L+2 or at most L−2 forces an interior cut. The chart variables are shared across phases and panels. A phase selector gates each tape. Encode the cut by a monotone Boolean sequence indicating whether the selected boundary is at or before a given index. Preload the full support implications for windows of length two and three, plus every all-in-class triple prohibition. On each candidate chart find the permitted cut intervals in all admissible phases via W236's nonzero-step scan. If some panel has no viable phase, for its failed phases and other failed phases add signed membership support implying the endpoints of both disjoint required cut intervals and short direct conflict clauses from their unions. Choose up to three disjoint pairs per failed phase by support size and deterministic order. Add at least one new clause on every rejected candidate. Keep all phase selectors live. Accumulate at most 1,200 solver CPU seconds in the lazy encoding and spend the remaining portion of 1,800 solver CPU seconds on the same branch with the exact linked-carry encoding plus the same short-window constraints on its existing cut selectors. Stop on a verified projection witness or proof. Use one solver per arm and a proof-producing Glucose42 kernel, with bounded search quanta.
- **Independent verification.** Build search tapes from the JSON value arrays. Reconstruct the physical triangles from the rendered rows, independently compare coordinates, glyph values and digits with the CSV and JSON, and rebuild the triplet boundaries from raw indices. Check a witness by direct integer prefix sums on the independent tapes. For a negative, regenerate the permanent CNF from those tapes, independently count the weighted occurrences behind every learned interval clause, check the emptiness of the common interior cut set for every direct pair, and replay reverse unit propagation to the empty clause. An incomplete proof check, cap, or projection-only witness leaves the full family unresolved. A checked projection contradiction closes E1 phase 0 only.
- **Conditional full law.** On a projection witness, give the common three-class linked-carry model up to 600 solver CPU seconds. Require nonempty classes, one-hot entering and outgoing missing states, and one shared optional cut across the classes in each panel. Use the projected phase vector first for up to 120 CPU seconds and spend the remaining budget with all 6,561 phase vectors available. Keep the chart and cuts free in both. Check any witness by replaying the literal physical triplets while carrying the named missing class, and independently compare the three prefix-band intervals with the one-hot condition. A verified full witness establishes feasibility. For a statistical SIGNAL, additionally require an inclusive tail ≤ .05 over 39 seeded independently panel-relabelled controls with the same E1 branch and 8 CPU seconds per full-model control. Preserve the pre-trim cells, suffix equality pattern and no adjacent repeats. Count unresolved controls as survivors. A full witness alone establishes exact model compatibility. This work concerns anonymous structural chart feasibility and has no plaintext recovery objective.
- **Qualification.** Exhaust all full tapes of up to three triplets on two glyphs over anchored assignments, and all ordered pairs of short three-glyph panel words with E1 fixed and a second phase selector. Compare cut options and joint decisions with a literal entering-state enumeration. Check the full model against integer band/one-hot feasibility on all count-profile words through length four and their cuts, and at every cut on the paired controls. Generate 12 fresh paired no-reset/reset packets from seeds 252000–252011 with W049's body lengths and 28/28/27 classes, E1 phase 0 and six common versus six independent phase settings. Plant all three class states with legal labels and no adjacent repeats. Add two corruption arms at the supplied chart and generating phases. The first corrupts an E1 triplet to three glyphs of the anchored class. The second keeps each altered triplet legal in isolation but creates three consecutive positive projection steps in E1, forcing two distinct cuts. Test both arms at the supplied chart; a different chart is allowed to fit. Confirm no-reset and reset cases by independently rechecking every cut and the generated cut in each panel. Abort the Eye run on a qualification mismatch. These are finite solver controls with no population inference.

### Follow-up 1 — Explicit state and cut selectors

Registered 2026-12-04T05:02:04Z before Eye access. If the lazy arm caps or its proof cannot be checked, use the remaining 1,800-second projection allowance for the exact linked-carry model. Reuse the already qualified window facts by translating their cut implications to its explicit cut selectors. Reverify every translated record at the physical coordinates and leave all 6,561 phase vectors live. A verified closure of either projection formula carries the same branch conclusion. Give each proof at most 900 wall seconds for independent RUP checking, subject to the overall item limit. The fully matched null menu, if reached, uses seeds 252900–252938.

The first tiny run stopped before generating any packet because the interval wrapper passed a tape object where the window counter expected its triplets. The corrected wrapper reruns qualification from the start. No scientific rule or budget changed.

### Follow-up 2 — End-to-end proof and phase-scope controls

Registered 2026-12-04T05:05:03Z before executing these controls, while the initial Eye search was running. Exercise a closed lazy proof on an anchored synthetic tape whose adjacent glyphs are distinct. Use three positive projection steps separated by three neutral steps on each side so every preloaded two- and three-triplet window is individually legal. The two longer intervals require disjoint cuts at the supplied phase. Verify that every anchored chart fails in a three-glyph exhaustive enumeration, that the lazy solver adds a clause, and that the emitted proof or independently checked root unit contradiction closes. Also verify the transferred linked-carry formula on the same tape and on a matched positive with the last positive step removed. Test the original tape at all three phases as a scope control. Separately compare the transferred window encoding with an independent explicit-state brute-force oracle on anchored small charts and cuts. These controls qualify proof closure and scope on synthetic inputs.

### Follow-up 3 — Unaided synthetic sensitivity

Registered 2026-12-04T05:07:40Z before running this companion control. The supplied-chart tests qualify correctness but bypass the hard part of W252. Regenerate the same 12 paired packets and both corrupted versions in seed order. Remove all chart and generating-phase assumptions. Give each of the 48 packets up to 12 CPU seconds in the same interval encoding with E1 fixed to 0 and the other eight phase selectors free. Run one companion process alongside the Eye solver. Independently replay the literal entering states and prefix bands of any resulting witness. A synthetic cap is UNKNOWN, and corrupted packets may still fit some other chart. Report finite witness counts by arm, plus recovery of the planted projected membership and phase vector when a witness exists. This diagnostic uses no additional Eye search or population claim.

### Follow-up 4 — Which supplied component helps the exact carry search?

Registered 2026-12-04T05:11:46Z before executing this arm. On each of the 24 intact W252 plant packets, hold the linked-carry encoding and short-window clauses fixed, and compare four equal-budget queries: phases and cuts both free, generating phases supplied, generating cut indices supplied, and both supplied. Cut indices are fixed within whichever phase the model selects. A supplied no-cut value disables all interior cuts. Keep the entire 83-glyph chart free in every arm. Use 8 solver CPU seconds per query, one solver process after the unaided companion finishes, and the same literal independent replay. Verify generation supplies a known satisfying assignment in each arm. Report witness and cap counts by paired plant type and arm, without treating any cap as evidence about Eye feasibility. This tests whether removing phase or cut selection helps exact feasibility within the same budget.

### Follow-up 5 — Partial phase and cut disclosure on the synthetic branch

Registered 2026-12-04T05:31:25Z after the lazy Eye arm capped and before this synthetic test. The first six packets in the disclosure comparison had witnesses only when both the generating phases and cut positions were supplied. The endpoints alone leave the useful split size unclear. Use the same exact carry formula on the continuous/reset pairs at the fixed six seeds 252000–252002 and 252006–252008. Give the solver all but one, two, or four generating phase selectors while keeping the cut vector supplied, and separately give it all but one, two, or four cut indices while keeping the phase vector supplied. Withhold nested natural-order panel sets starting at W1 and ending at W1, E2, or E3. E1 stays at phase 0. Keep the chart free, check that the planted chart satisfies each disclosed setup, and grade only independently replayed witnesses returned within 8 solver CPU seconds. Use smaller conflict-only native quanta to reduce the overrun seen in the sensitivity controls. Evaluate 72 queries in one process after the baseline disclosure comparison finishes. Use this finite contrast to assess which dimension is a better partition for a later certified search.

## What was run

- The job uses Python 3.12.15 and PySAT 1.9.dev17 from `~/eyeloop/venv`. Run each script with `~/eyeloop/venv/bin/python -B` and set `TMPDIR=$PWD/generated/work_W252`. The W252 scripts are [qualification](../../scripts/work/W252/qualification.py), [interval model](../../scripts/work/W252/interval_branch.py), [Eye search and physical replay](../../scripts/work/W252/screen_branch.py), [proof and translation controls](../../scripts/work/W252/proof_audit.py), [unaided sensitivity controls](../../scripts/work/W252/sensitivity.py), the [phase/cut disclosure comparison](../../scripts/work/W252/diagnose.py), and the [partial disclosure test](../../scripts/work/W252/frontier.py). The Eye driver's stages are `eye` and `replay`.
- The Eye search was launched with the original driver filename `run.py`. The proof fixture initially imported the older W236 module with the same name. The driver was renamed to `screen_branch.py` without changing the running code. The W252 qualifier was likewise renamed from `qualify.py` to `qualification.py` to avoid a W236 import collision before launching the unaided companion. The first import attempts ended before testing a fixture.
- For triplet class count \(c_j\), the missing indicator obeys \(b_{j+1}=b_j+1-c_j\). The sum of \(c_j-1\) over any intact window is the difference of two binary indicators. It follows that every supported window with absolute sum at least two must contain the cut strictly between its triplets. For a window with triplet indices \([l,r)\), this requires a boundary in \(l+1,\ldots,r-1\). Two disjoint sets of such boundaries refute the chart at that phase. Dropping zero steps preserves the sequence of signs. Apart from an illegal +2 step, each pair of equal adjacent nonzero signs forces exactly one such interval, and one cut is enough precisely when there is at most one such pair.
- The independent reader verified all 1,036 physical trigrams, 1,027 body labels and the 25 selected tape origins. The branch has 6,561 phase vectors and 98,873,962,098,912,000 phase-and-cut vectors, counting no cut for every phase and panel. [Framing and input hashes](../../results/work/W252/framing.json)

## Results

### Eye branch

| Exact projection encoding | Variables | Initial clauses loaded | Conflict count | CPU seconds | Decision |
| --- | ---: | ---: | ---: | ---: | --- |
| Ordered boundaries and lazy interval clauses | 827 | 171,097 | 6,521,785 | 1,200.711 | UNKNOWN |
| Linked carry and explicit cuts | 3,732 | 176,477 | 2,020,115 | 600.015 | UNKNOWN |

The lazy solver examined and rejected 33 candidate charts. It learned 2,919 clauses from 1,427 recorded pairs of disjoint required cut intervals. Independent reconstruction of the physical triplets reproduced the initial and final formula digests and each signed reason. The second exact encoding used the remaining nominal 599.289 CPU seconds and added 2,189 clauses by translating those same pairs to its explicit cut variables. Both searches left every phase selector outside E1 and every optional cut available. The combined projection took 2,125.588 wall seconds. Delayed native deadline checks brought the measured CPU total to 1,800.726 seconds. [Lazy projection](../../results/work/W252/projection_lazy.json), [linked carry](../../results/work/W252/projection_carry.json)

There was no projection witness or proof closure. The full-law search and its relabelled null menu needed a projected witness to start. There was no selected plaintext or chart to read. [Combined Eye result](../../results/work/W252/eye.json)

The standalone `screen_branch.py replay` command verified all 1,427 recorded pairs again from the sealed reason archive and reproduced both stored formula digests.

### Qualification completed

- Exhaustive checks agreed on 3,424 short-window support assignments, 1,170 binary tape/chart checks, 28 disjoint-pair clause replays, 10,200 projected chart/phase queries, 850 joint projected queries, 5,100 full-class chart/phase queries and 43,211 full-profile split options. The supplied-chart tests matched the literal feasibility of all 48 arms. All 12 paired no-reset packets admit no cut in all panels. At the generating phases, all 108 full-class reset panels and 65 of their 108 anchor projections require a cut. Both plants preserve the same raw left portion through the cut and have identical unordered class multiplicities in all 3,192 complete triplets. Both 12-packet corruption arms are rejected at the supplied chart and generating phases in both models. [Qualification](../../results/work/W252/qualification.json)
- The phase-scope negative excludes all four anchored three-glyph charts at phase 0 and admits one chart at each of phases 1 and 2. Its short-window base was satisfiable. One longer disjoint-window record added four clauses and the independent checker verified two RUP additions to the empty clause. The matched positive replayed at phase 0. The independent explicit-cut audit verified 319 transferred records and agreed on 35,900 anchored chart/phase/cut checks on 120 two-panel fixtures. [Proof controls](../../results/work/W252/proof_audit.json)

### Unaided projection controls

| Fixed arm | Packets | Witnesses within 12 CPU seconds | UNKNOWN |
| --- | ---: | ---: | ---: |
| Continuous | 12 | 4 | 8 |
| One genuine reset in each panel | 12 | 2 | 10 |
| One all-in-class triplet at the supplied chart | 12 | 0 | 12 |
| Three consecutive positive steps at the supplied chart | 12 | 0 | 12 |

Every selected witness replayed at all nine planted phases. Five matched all 83 projected chart bits and one matched 82. The six witness queries took 0.840–5.581 CPU seconds each. The 42 capped calls returned after 12.056–25.113 CPU seconds due to delayed native budget checks. The group took 735.075 measured query CPU seconds and 811.724 total CPU seconds including formula builds. An independent weighted recount checked all 1,799 learned interval pairs. These are witness and cap counts on the 48 declared packets. [Unaided control results](../../results/work/W252/sensitivity.json)

### Exact carry controls with phases or cuts supplied

| Supplied components, chart free | Continuous witnesses within 8 CPU seconds | Reset witnesses within 8 CPU seconds |
| --- | ---: | ---: |
| Neither component | 0/12 | 0/12 |
| Generating phases | 0/12 | 0/12 |
| Generating cut indices | 0/12 | 0/12 |
| Phases and cuts | 11/12 | 12/12 |

All other queries were UNKNOWN. All 23 replayed witnesses took 0.277–6.088 CPU seconds each and 21 matched all 83 projected chart bits. The 73 capped calls returned after 8.000–21.765 CPU seconds. The 96 queries used 827.499 measured query CPU seconds and 880.170 total CPU seconds. Supplying both coordinates helped on this cohort, while either component alone left every case unresolved. [Disclosed component controls](../../results/work/W252/disclosed_components.json)

### Exact carry controls with one component partly withheld

| Withheld component | Panels withheld | Continuous witnesses within 8 CPU seconds | Reset witnesses within 8 CPU seconds |
| --- | ---: | ---: | ---: |
| Phase | 1 | 4/6 | 6/6 |
| Phase | 2 | 4/6 | 6/6 |
| Phase | 4 | 2/6 | 2/6 |
| Cut | 1 | 5/6 | 6/6 |
| Cut | 2 | 5/6 | 5/6 |
| Cut | 4 | 3/6 | 4/6 |

The 72 queries produced 52 independently replayed witnesses within budget in 0.267–7.532 CPU seconds. The 20 UNKNOWN calls returned after 8.063–17.570 CPU seconds, including four late witnesses kept out of the table. The smaller conflict quanta still returned late on these cases. The queries used 376.280 measured CPU seconds and 416.505 total CPU seconds. Supplying most of both components often restores feasibility within budget. The six-pair comparison leaves the better split axis uncertain. [Partial disclosure controls](../../results/work/W252/disclosure_frontier.json)

## Limits

The Eye result is UNKNOWN for the branch with the declared ordering, trim, anchor and optional intact cut in each panel. E1 phases 1 and 2 sit outside this branch. Correct interval clauses prune the chart search, and a scoped refutation requires an actual proof closure. A projected chart alone would still require the one-hot full-law test with shared cuts.

The control counts describe the fixed generators and the stated degree of supplied information. Corruption rejects the generating chart, and an alternative chart remains possible when the unaided search caps. All witness counts use the registered CPU limits, including when native deadline checks returned late. The item stops after the branch allowance and the independently replayed synthetic diagnostics. Further Eye search requires a new budget.

## Next

- Partition the E1 phase-0 branch by W1 phase and by whether W1 uses no cut, an interior cut at or before the midpoint, or a later interior cut. Reuse the checked interval clauses and merge only independently verified subquery closures. A budget of 8 CPU minutes per subquery plus replay would take about 90 minutes.

WORK_SUMMARY id=W252 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=54
