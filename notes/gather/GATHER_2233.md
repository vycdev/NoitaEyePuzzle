# Step 2233 — the export's gate, its statistical pipeline, and its practice corpus

Sources **70 new** in 78 table rows (eight rows are re-reads without second credit: S2233-21, -22, -23,
-31, -62, -63, -67, -68) · information items **41 numbered** (plus the first sitting's three † extras: 44 distinct,
nineteen beyond the 25 guide, each reason stated) · ideas **12** · 15 practice instances tabulated ·
3 papers read · step 2231's sitting confirmed already committed. A third and closing sitting (2026-12-01
22:53:15–22:58:13Z, stamps in the span section) added six bodies the earlier sittings had only listed — the
July 2026 geometry-construction session, four journal entries on K estimation, permutation structure and
cipher variants, and the pipeline's own executed scan record — for S2233-73..78, F2233-36..41 and
I2233-10..12. The continuation of 2026-12-01
21:46–22:49Z added 32 new sources plus four re-read locators (S2233-62, -63, -67, -68, no second
credit), F2233-26..35 and I2233-8..9; nothing from the first sitting was re-read for credit. A final
closeout sitting (22:50:53Z onward) verified the committed records, found no permitted unread body left in
the named order, and added **0** sources and **0** items.

Five-line summary.

1. The community export's own acceptance rule (`solution_spec.txt`) is a **round-trip gate**: an accepted
   solution must use only the ciphertext and first principles, expose the deck and its permutations, and
   pass four self-contained verification scripts in which script 1 generates **nine messages of random
   characters**, script 3 decrypts without ever seeing them, and script 4 compares the two.
2. Read plainly, that gate tests re-encryption and equivalence, not readability: a key with two free
   83-permutations per symbol passes it while saying nothing, and nine random-character messages mean no
   language test is applied at all. The two 2025-06-22 "verifiable" reports fail the gate on its own terms
   (neither ships a re-encryption) and each fails a checkable internal test.
3. The statistical pipeline is a real, documented machine — 84 journal entries and up to 417 scored metrics, 380
   hypothesis bundles, an L2-on-sorted-frequencies pre-filter at 0.0015, 34,359,738,336 seeds in Tier 1
   with zero survivors — and it carries its own corrections: prose that inverted its own evidence file, a
   spectral gap wrong by 40×, and a "high-entropy plaintext" conclusion that presupposes a model the same
   corpus rejects.
4. The practice corpus is the part with results: 15 instances, ciphertext alphabets from 5 to 84 symbols,
   five solved end-to-end and one solved at one, two and three top-card swaps with **2,439/2,439 exact
   re-encrypted letters**. Every solved instance had a crib, a small alphabet, a given mechanism or parallel
   ciphertexts, and none had 83 symbols with no anchor.
5. Nothing readable appeared; no glyph was counted, nothing was fitted, no family was narrowed. The
   continuation's load-bearing finding is a retraction inside the Lotron bundle: its mid-row
   re-sync "keystone" (real 30 against a 5.33 null) excludes only high-diffusion coders, because
   low-diffusion decks reproduce 28.2/26.9/25.2/23.4 within ~1σ, and one 137-symbol crib pins ~59/83 deck
   cells; the 36–37% anchor ceiling is an in-sample overfit (held-out 17.7–25.9%), and the 812-anchor
   target is 41% self-contradictory at isomorph positions. The community's strongest blind result still
   puts the ciphertext-only frontier at **exactly one swap**, the same place our gauge work put it.

## Stage 0 — bookkeeping and recovery

Clock read at 2026-12-01T21:06:54Z. `git status --porcelain` showed only `generated/oa1347/` (another
step's ignored directory, left alone) and `git log --oneline -1 origin/main` returned `e7f33340b`, the same
commit as local `HEAD`. Step 2231's second sitting is **already committed** — `e3a475110` ("the unmined
community threads, the export's own 2026-07 sessions, and a ten-claim check") plus its correction
`eafe9810b` — and its note already carries the honest span ("a **measured reading span of about 16
minutes**", `notes/gather/GATHER_2231.md` line 501). No stamp of 21:16–22:05, 22:08 or "20:48Z–22:20Z"
survives anywhere: the grep for `21:16|22:05|22:08|20:48|22:20|C-6` over the note and its receipts returns
nothing. **Nothing was committed in stage 0 and nothing needed correcting**; the clock correction the
prompt asked for had already been applied at the 2231 closeout. The two `git stash` entries named "before
step 2233" are the loop harness's own autostashes of already-committed work and were not touched.

Then, for this step: `generated/gather2233/` was created for the fetch, `results/gather_2233_20261201/`
for the receipts. The corpus was re-fetched because 2231 deleted its copy: `corpus/manifest.md` at commit
`6dfd9022` (18,172 B, SHA-256 `10584e2b…6219d4`, **the same pin 2231 recorded**) and the codeload tarball
(81,127,426 B, SHA-256 `5d8ac4e7…fbd30`). 2231's tarball was 81,128,624 B with a different SHA-256, so
codeload's bytes are not reproducible across fetches even at a fixed commit; the manifest pin is, and it
matched. The tarball yielded `corpus/files/` (**174** files, not 169 — 37 of them `*_message.txt`),
`checkpoints/`, `docs/` and the 15 root scripts.

## Stage 1 — what the gate checks, and what the pipeline measures

### 1a. The gate (`solution_spec.txt`, 4,237 B; the two copies are byte-identical)

The document is a **specification of acceptable proof**, written for this puzzle, and it splits solutions
into two kinds with opposite standing:

> "Algorithmic solutions are what we want. Content solutions should be automatically flagged as unreliable
> and with high probability made up (suffering from hallucination solutions)."

An algorithmic solution (AS) "takes only the CT and applied first principles (mathematics, logic,
statistics, known deterministic techniques) to derive the PT from the CT", must be "as generalized as
possible and applicable not purely on the eye CT but any deck cipher that uses the same starting deck order
and deck permutations but a different PT", must "expose/derive sufficient information about the deck and
permutations to reproduce the cipher process for any arbitrary PT", and must "run fully locally, can not
have any information about the PT available and must be fully step by step elaborated". A content solution
is "any solution that attempts to solve by using existing in game content, finnish poems, archaic
languages, LLM inference or other unreliable/not empirical", and "will not be accepted as proof". The
burden is explicit: "Justifications are not proof. Explanations are not proof."

The acceptance test is exactly four scripts:

> "The first verification script generates a collection of 9 random PT messages consisting of random
> characters. The second verification script takes the PT messages of the first script and applies the
> cipher to it … The third verification script that takes the CT messages of the second script and applies
> the provided solution to decipher them back into the initial PT messages. The fourth verification script
> that takes the PT messages of the first script and the PT output of the third script and compares them to
> prove that they are the same. PT generated by first verification script somehow being read in third
> verification script is an automatic fail of proof of solution."

Plus code rules (each script one file, imports listed, "readable by a novice", obfuscation "an automatic
fail").

Two consequences follow and are why this document matters to us.

- **The gate does not test readability.** Its messages are "random characters"; its only assertion is
  `decrypt ∘ encrypt = identity`. A two-alphabet autokey of the kind the community's own 2025-06-22 report
  proposes — two arbitrary 83-permutations per symbol plus a primer — inverts perfectly and says nothing.
  Passing is necessary, never sufficient, and never evidence about the eyes' text.
- **The gate assumes the model it judges.** "Any deck cipher that uses the same starting deck order and
  deck permutations" already fixes a shared-deck permutation cipher; a solution outside that class cannot
  even be expressed to the gate. It is also the frame our own project works in. One further fact belongs
  here: the export's own last audit (2026-10-02) weakens its closure language — "The previous experiments
  justify stopping blind annealing; they do not establish that every ciphertext-only inference route is
  exhausted" — and narrows the affine exclusion to "GAK with perfect isomorphs", noting "some isomorphs
  could be overextended". The corpus's own verdict is therefore narrower than the sentence people quote.

### 1b. The GPU pipeline (`eyestat_workflow_discord.md` 7,466 B; `…filter_methodology…` 16,837 B)

Order and sizes: ciphertext `9 messages, 1036 total symbols, N = 83 distinct runes`; a grid of "19 modes
across 7 families" (8 GAK modes, KAK, CFB, OFB, Vigenère ×3, Pontifex, Mirdek, Card Chameleon) × 10 PRNG
families × 2 cut conventions = **380 bundles**; per seed a Park-Miller Lehmer LCG, "84 permutations of
{0..82} via Fisher-Yates", GAK decryption with ciphertext feedback (`active = active ∘ σ[c_i]`), an 83-bin
histogram, a shape filter, a Hungarian assignment and a dictionary scan with `hits ≥ 13`.

The filter is

    chi²(d, ℓ) = Σᵢ (sorted_f_d[i] − expected_sorted_ℓ[i])²     PASS if min_ℓ < 0.0015

i.e. "squared L2 on sorted frequencies", permutation-invariant by construction ("swap any two runes … and
you get an identical chi²"), the sort doing the work the Hungarian step would otherwise do. Calibration on
50 seeds: noise 0.00552–0.00792 (median 0.00677), signal 0.00011–0.00051, threshold "in the 10× gap",
3.67× from noise. In the real run the realized floor was **0.00416**, so the "realized margin is 2.77×" —
the author correcting his own calibration. Tier 1, as published:

| item | value |
| --- | ---: |
| sweeps completed | 16 (8 GAK modes × Park-Miller V0/V1, 8-cuts) |
| seeds tested | 34,359,738,336 (16 × 2,147,483,646) |
| filter survivors | 0 ("every params file decompresses to 0 bytes") |
| hits ≥ 13 | 0 |
| wall time / rate | 34.4 h at 277,822 seeds/s |
| information gain | log₂(380/364) ≈ 0.062 bits |

And the limitation in the author's words: if the plaintext uses "uneven homophone slot usage … or short
cryptic phrases", "the actual signal chi² could sit in the 0.001 – 0.005 territory and be rejected by the
current 0.0015 threshold". A filter that rejects everything is evidence about the threshold, not about the
cipher. Our record already holds the later regrade (Null-H3x FR60: "a threshold admitting a correct flat
plant also admitted 461/500 wrong keys", F2140-2), so this Tier 1 result is not counted as negative
coverage here.

### 1c. The journal (`journal_analysis.zip`, 30,078,133 B; documentation only)

242 files, 183 MB uncompressed: 84 dated entries, `INDEX.md` (14,701 B), `STATE.md` (32,844 B),
`RULED_OUT.md` (37,749 B) and per-entry evidence dumps. Only the `.md` files were extracted (804 KB).
Skeleton per entry: Objective / Method / Results / Assessment / Implications, `Mode: CONFIRMATORY` or
`EXPLORATORY`, a `Depends on:` line; every test is run against a synthetic bank too. The generator's own
`SYNTHETIC_DATASETS.txt` documents the bank's architecture: "2 mult types x 90 text styles x 485 keys x 5
snippets" = 43,650 generated datasets, with the 485 keys generated once and reused, so "statistical
differences between datasets are attributable to the text or mult type, not key variation". Entries
compare subsets of it: 331 style directories early, 2,965 datasets / 10,713 rows by 075–082, 8,971 pairs in
081/090.

What it establishes, in its own words (`STATE.md`): DECK_SIZE 83, lengths
`99, 103, 118, 102, 137, 124, 119, 120, 114` (sum 1,036 — matching the export's `trigrams.json`), no
consecutive doubles, distinct first values `[50,80,36,76,63,34,27,77,33]`, per-message distinct symbol
counts 57 (East 1, West 1) to 68 (West 4), a shared-prefix ultrametric with 5 divergence points, global
IoC **0.01284** against the uniform expectation 0.01205 (1.066×; per message 0.0105–0.0126), chi² 150.36
at 82 dof, 106 repeated digrams and 56 trigrams, positional entropy 2.574 bits (3rd percentile
synthetic), 850 nonzero transition-matrix cells of 6,889 (0.15 counts per cell, "rank(T) = 83 … the rank
test cannot discriminate K at this sample size", spectral gap 0.641), `K ≥ 19` by König's theorem, K
estimates 19–38, and a 3.315-bit conditional entropy implying "a biased-downward K ≈ 10".

The community leads are tested one by one and separated. The **FLO 4-4-4-13** pattern is "exactly
confirmed": mismatch 25–28, match 29–32, mismatch 33–36, match 37–49, then 5 mismatches and three single
matches at 55, 86, 97 — 20 match positions, 27.0% post-prefix. Pair (0,1) has "17 CONFIRMED sync
positions" from runs 29–32 (`p < 2e-8`) and 37–49 (`p < 10⁻²⁵`); pair (6,8) has 9 from three runs of 3;
(7,8) 6 matches with max run 1. The E1/W1 composition `σ₁∘σ₀⁻¹` has 57 of 83 entries known, "22 known
fixed points … plus 1 non-trivial entry (50 → 80)", and is "overwhelmingly close to identity". Position-0
permutations have 25/83 entries known for Group A, 21 for the pair-4 group, 10 and 6 for the others. The
Caboose and alignment-offset leads are "NOT SUPPORTED" / "NOT CONFIRMED" with the null rate stated: "35 of
36 pairs have at least one offset exceeding 3x null, but this is expected given 41 offsets per pair and 36
pairs tested". Multiple deck states are excluded at `log10 P = −92.1157` (Group A prefix) and −47.9770
(Group B), the full prefix tree at −197.6650, z = −2.72 at the 0.0th percentile of the synthetic bank.

The two negative programmes are quantitatively closed.

- **Cribs.** 6,637 candidate patterns from alchemy, Emerald Tablet, game lore, wall messages, periodic and
  math sources; "476 of 6637 patterns pass at some position. Overall pass rate: 7.17%", with per-source
  rates Emerald Tablet 0/23, periodic 0/180, alchemy 0.130, wall 0.118, math 0.075, game lore 0.047 —
  against an all-distinct-L=5 null of 0.135. The best sources pass at 0.87–0.96× the null. Separately, 66.7%
  of positions admit an all-distinct L=5 pattern and only 8.9% of Bell(5) patterns pass on average, so the
  same journal can call L = 5 "reliable" (false positive against a random *key* 1.3e-3) and "weakly
  constrained" (two thirds of *positions* admit it); the two numbers measure different things and a crib
  gate multiplies them.
- **Attacks.** Of 22 items in sections T4–T7: "18 INFEASIBLE", one negative result (the K = 19 substitution
  "does NOT produce recognizable plaintext in English, Finnish, or Latin"), one validated-but-intractable
  (MCMC), one "PARTIALLY FEASIBLE" (MITM: "cheap but needs complete perms"). XL/ANF are infeasible by
  degree count (82^1036 > 10^1984). Crib walking "recovers the color sequence, not the plaintext sequence".
  `RULED_OUT.md` is an append-only document of 38 sections: 27 key types by IoC incompatibility (`swap_top` 0.0907
  … `block_move_p5c` 0.0129 against the real 0.01284), Beaufort, simple substitution, progressive,
  post-processing for no-doubles, CTAK from identity, running-key, non-determinism, XGAK multi-read,
  few-round swap-or-not, the single-document hypothesis, all 6,806 affine maps over F83, all algebraic
  families, Emerald Tablet and periodic cribs, and one test declared **permanently invalid** (Maurer:
  "K = n_blocks − Q < 0 … Do not re-attempt").

Its two corrections are the most useful thing in it, because they are checkable. **Entry 101** shows 023's
prose "directly inverts the computational result" — the evidence file says `CT sequences identical: False`
on all five repetitions — and repairs the theory: the derangement is "practically (not provably)
undetectable". **Entry 100** replaces 052's adjacent-K "NO (need 5x more)" with 181 and 187 positions
("ALL K pairs distinguishable with 1036 positions") and its spectral gap 2.4e-07 with **9.80e-06**, tracing
the error to "the Assessment paragraph in the evidence file itself". The correction did not propagate:
entry 094 still reasons from "spectral gap 2.4e-7".

The headline negative is the information budget, and its numbers move. With
`H(key) = log₂(C(82,K)) + K·log₂(82!)` and an edge bound `850·log₂(K)`, the journal reports a positive
deficit at all 80 (K, language) pairs and a unicity distance of 1,739 positions at K = 30 English (the data
hold 1,036) — "an information-theoretic impossibility, not merely computational difficulty". But the K = 30
deficit is quoted as **3,229** bits (combined sources, entry 052), **4,500** (English 1.3 bits/char, entry
049) and **7,938** (entries 050 and `STATE.md`) with a minimum of **885** at K = 19; and the K = 30 key
entropy is **12,408** bits (414 per permutation) in 049's table but **12,109** (403.6) in 050 and `STATE.md`,
while log₂(83!) = **413.899** → 12,417 and log₂(82!) = 407.524. The 403.6 figure is reproducible from
neither. Each number can be defended as a different quantity; the word "impossible" is stated once, as
though one did the work.

### 1d. The checkpoints (`checkpoints/*.json`, 13 files, 456 KB)

Documentation of what was measured, not something to recompute. `base_scan_affine.json`: family `affine`,
**6,806 candidates** (83 values of a × 82 of b), 43.57 s, best 144.18 at `a=26,b=12`, **82 distinct slots**.
`base_scan_geometry.json`: `base5_geometry_affine_conjugates`, 384 traversals, **2,613,504 candidates**,
509.78 s, best 159.70 with `aligned_equalities: 266`. Five files record completed **100,000,000-seed**
ranges (best 166.45–169.41) and three record epoch-second ranges (15,814 date seeds per family).
`construction_fingerprints.json` pins the real fingerprint at seed 20260711: `doubles: 0`, `used: 83`,
`ioc_x83: 1.06604`, `aligned_equal: 338`, `shared_run_count: 41`, `shared_run_chars: 266`,
`max_shared_run: 24` — the 266 our own record already carries.

`research_audit_2026-10-02.json` is the export's last structural result: from equal shared-prefix outputs,
**31 of 83 base slots are excluded**, leaving 52 survivors if a zero initial slot is allowed and 45 if it is
forbidden; 100 synthetic trials excluded the true value **0** times in each convention. Its pivot control is
explicit about scope — 20/20 identity-deck decodes, 20/20 arbitrary-deck with the correct pivot, **0/20**
with a fixed-zero pivot, under "Known conjugated base supplied; not a key recovery experiment."
`gak_real.json` records the best-scoring base as an explicit permutation of 0..82 with `score: 185.4328`
against a null of 147.1578 — the object a future fit must beat.

The handoff itself (`Cluster plan — 2026-10-14.md`, 12,070 B) is the export's last word, and it is candid.
Its coverage table repeats the numbers above and marks them all "null-like"; it estimates that "local
recovery needs a start within about 6–8 transpositions of the true `B`. Random starts are about 45
transpositions away. The fraction of S83 inside that basin is roughly 1e-100"; it lays down five ground
rules that are the practical ancestor of the gate (planted test before each real run, matched null, freeze
the criterion, rescore on the CPU reference, resumable checkpoints); it names the known-plaintext solver as
"the route most likely to produce a solve" and the crib-length curve as "the key deliverable"; and its
§Results is literally empty — "Results (fill in on the cluster)". The working guide says the same in one
sentence — "Blind compute is not the blocker: the base-permutation basin is too narrow and the 1,036-symbol
corpus is under-determined" — and lists "known-plaintext practice-cipher calibration" among the four kinds
of contribution it wants. The practice corpus is therefore not a side room: it is the calibration set the
export's own plan designated, and the plan was never run.

## Stage 2 — the practice corpus

| # | instance (date) | CT alphabet | hidden structure / move rule | supplied text | documented outcome | source-verified? | covered |
| --: | --- | --- | --- | --- | --- | --- | --- |
| 1 | sdlwdr, *A practice cipher* (2025-03-24) | 83 (ASCII+32; 29,626 B) | two 41-cycles; Wadsworth-style 42/82 deltas summed mod 42; `J` toggles parity | none | solved 2025-04-04 by simplesmiler; PT = Kalevala Rune XLII | author: "nicely done"; PT by frequency | S2231-8 |
| 2 | sdlwdr, *Another practice cipher* (2025-03-24) | 83 (ASCII+32) | 42-periodic drift; one `J` in msg 10 flips direction | none | "more or less solved/solvable given meta-knowledge" | no; no PT published | S2231-9 |
| 3 | sdlwdr, *A somewhat different* (2025-03-27) | 83 (values 0–82) | unknown; 2 messages | none | none; no reply | — | S2231-10 |
| 4 | Lymm, *Yet Another* (2025-03-20) | 84 → 83/84 used | action on 84 pairs of the order-168 group; no PT element fixes a pair | none | "currently unsolved, with no known way to attack it even when the mechanism is known" | mechanism given; no PT | S2231-10 |
| 5 | Silent Ninja (2025-03-24) | 83, one message | "unconventional"; no isomorphs | none | none | — | S2231-10 |
| 6 | sdlwdr, *Practice cipher #4* (2025-07-25) | deck-based, 3 portions | "effective group is cyclic"; alphabet order "standard" | 3 portions share most PT and the initial order | none in thread | one solver claim, unconfirmed | — |
| 7 | sdlwdr, *Practice Cipher #5* (2025-12-04) + 5b | 83; unique shuffle per CT char | recursive index-sized cut/shuffle; 9 sections | "plaintext contains a lot of repetition" | none; hints 2026-01-17 | author calls v1 "probably impossible" | S2231-19 (sibling) |
| 8 | Crabmaster, *New Year's* (2025-12-31) | word-spaced letters | "Lymm's favorite method" | none | none; 1 message | — | — |
| 9 | simplesmiler, *A solvable GAK* (2026-03-25) | 6 (die faces) | 24 die orientations; 3 CTs of one PT from different states; PT = Morse (3 symbols + space) | 3 parallel ciphertexts | solved by Lymm and by Surfinite's Claude; PT "CUBE IS A GREAT TOY MODEL OF NON COMMUTATIVITY" | twice; "8-10 failed approaches" | S2231-12 |
| 10 | Lymm, *Another solvable GAK* #1 (2026-04-28) | 5 (0–4) | cyclic C5 walk; direction bits XOR alternating mask; 7-bit ASCII | crib `-ation` | solved by Torben 2026-06-18; PT "Permutation Representation Destination" | self-reported; crib supplied | S2231-12 |
| 11 | Lymm, same thread #2 (2026-05-01) | 12 (A–L) | group order 96, \|H\| = 8; ASCII mod 64 → two octal digits → 8 PT symbols | crib `number system` | solved 2026-07-03 by Claude, corrected by Lymm; 349 chars | "round trip closed"; crib fit | S2231-12 |
| 12 | Lymm, *This one might just be unsolvable* (2025-05-28) | 83 (ASCII+33) | unknown; 7 messages | none | none | — | S2231-10 |
| 13 | Torben/Lymm deck-swap (2026-07-03) | 83 (ASCII+33) | base `B[i] = 3(i+26) mod 83`; ns = 1, 2, 3 top-card swaps per letter | full PT, 8 messages, 2,439 letters, 24 letters used | ns = 1/2 by propagation, ns = 3 by local search | **yes**: `2439/2439` exact re-encryption, independent implementation | S2135-5, S2231-13 |
| 14 | Surfinite's `gak_puzzle.zip` (2026-04) | 6 | the die model of #9 with its failed detours | same 3 CTs | code only; 14 scripts, no README | no; docstrings only | — |
| 15 | simplesmiler, *Challenge: Swap and Rotate* (2025-01-27) | `A..Z0..9` mixed by a keyphrase → 2n−1 | mechanism **given**: swap positions 0 and i, rotate right by n, repeat | keyphrase-free attack | solved within a day; PT = Asimov's Three Laws, three variants each | solved by the community, not by the setter | S2231-19 |

Headline: **five solved end-to-end (#1, #9, #10, #11, #15), one verified exactly at three levels (#13), two
claimed but unverified (#2, #6), six with no solution at all (#3, #4, #5, #7, #8, #12)**. Four of the solved
had a crib or parallel ciphertexts; the one with no anchor (#1) reduced to a 41-letter Wadsworth through a
two-cycle structure; #15 had its mechanism handed over. Only #13 documents byte-for-byte re-encryption by a
second implementation. **No solved instance resembles the eyes' actual conditions: 83 symbols, no anchor,
one message per key.** #15 also produced the corpus's clearest warning for isomorph work — "due to the
nature of gaps, apparent isomorphs stretch to the left far longer than actual plaintext repeats. The same
thing could conceivably be true for the eye cipher" — the same lesson Lymm #2 paid for with 3.1M rejected
keys.

One adjacent thread is not tabulated: *numbers's nice ciphers for cute children* (39 messages, 2025-09-20) is a
digit-alphabet practice cipher with an "alphabet source" twist, three ciphertexts and no published plaintext;
it is not a deck/GAK instance, so it stays outside the 15-row table. Four details from the payloads are worth
keeping.

- **A 900-variant design catalogue sits next to the instances.** Naugam's *Universal Deck Cipher* (29
  messages, 2025-07-06/07) parameterises "2 × 2 × 15 × 3 × 5 = **900 distinct cipher variants**"
  (homophonic mapping, index origin, change-pivot rule, pivot action, post-rotation) and evaluates them on
  "20 statistical tests — 10 each for English and Finnish". Two of its dated observations bear on our work:
  the plain swap-then-rotate-1 family "only has CT repeats at distance k when the PT index is 83−k", which
  the eyes do not show, and its relaxation to "all cards exist" yields "13 possible (ROT A1 A2 A3)
  solutions" for messages 4–6 — an enumeration, not a verification. Its composite score multiplies the
  chance of the gap and IoC constraints by "the chance of a funny-looking obstacle", which is the closest
  thing in the corpus to our use of the obstacle as a likelihood. The *eye-mimic cipher* thread (5 messages,
  2025-01-03) is the same kind of artefact — a "plaintext alphabet stylus" design discussion with no payload
  and no solution — so neither it nor the 900-variant family is counted as a practice instance. The older
  `challenge-*` room (2020–2021) is not tabulated either: five of its seven files in `corpus/threads/` are
  112–134 B headers with no body, and the two that survive (7,585 B each) are 2020-era puzzles that predate
  the GAK work and have no payload in `corpus/files/`.

- **The public base is shared.** `test_cipher.py` builds `base_permutation = compose(rotations[26],
  decimations[3])` with `compose(p1,p2) = p2[p1]`, i.e. `3(i+26) mod 83`; the export's own
  `solve_practice.py` hard-codes `B = ((i + 26) * 3) % M` and feeds it to `gak_attack.decode` to check the
  same 1-swap file. The generator prints **eight** messages (numbered 1,2,3,4,5,6,8,9 — 7 absent) of a
  deliberately repetitive English text about numeral systems; the vendored corpus that the solver note uses
  has eight messages and 2,439 letters.
- **The known-plaintext method is written down** (`method.txt`, 7,189 B). Candidate spaces per letter are
  83 (s = 1), **6,725** (s = 2), **541,406** (s = 3); the "hidden substitution layer" `q_t = perm_{p_t}[0]`
  has to be solved first ("Never polish far swaps under an unsettled substitution. That is the classic
  failure (~2,000+/2,400 mismatch plateaus that look like progress and are not)"); anchors are free because
  every message starts from the identity deck; prefix scoring on "the first ~90 characters" is "~8×
  cheaper" and took the three-level run "from ~2m40s to ~6.6 s". Two caveats are exactly our gate's
  language: "Far-swap non-uniqueness for rare letters … Report it as a class, not a unique answer", and
  "Absent letters are unrecoverable". Scope note: "solvable for s=1 … and measurably out of reach for s≥2
  with this corpus size".
- **The 2-swap write-up is a theorem plus a negative measurement** — see F2233-24.
- **Practice payloads span 114 to 7,637 symbols, and the short ones all supplied structure.** Counting the
  bodies: the die puzzle 139 ciphertext symbols, Lymm GAK #1 266 digits, the v3 pair about 114, Silent
  Ninja's single message 127, Lymm #2 698 letters, the swap practice 2,439, #5 and #5b 2,228 each (83
  symbols at counts 11–40, a flatter alphabet than the eyes), sdlwdr v1 7,637 over 83 values. The eyes have
  1,036. The three instances *below* that length all handed over something the eyes do not: three parallel
  ciphertexts of one plaintext, a five-symbol alphabet, or a two-message pair. That is the concrete form of
  the export's "1,036 symbols is under-determined" and of why no solved instance transfers.
- **`gak_puzzle.zip` is pure code**: 14 scripts, 93,976 B, no README. Its declared checks exist only as
  docstrings and identifiers — `verify_triples.py` "are the (CT1, CT2, CT3) triples really deterministic?",
  `die_gak.py` "A die orientation = (top, front, right) … The rotation group has 24 elements. Each PT letter
  is one rotation. State evolves by LEFT multiplication", `decode_base3.py` "skip first char (indicator),
  take remaining 138 chars in groups of 3, decode as ternary → 46 letters", `solve3.py` "6 CT symbols
  (1-6) … Abstract PT has 6 symbols (A-F), spaces preserved. Word lengths: 15, 6, 2, 14, 10, 17, 8, 67".
  The chain `solve.py → solve6.py → solve_gak.py → die_gak*.py → decode_base3.py → decode_multi.py` is the
  recorded path of nine failed approaches before Morse.

## Stage 3 — the three papers

**(a) `agl-gak-impossibility.pdf`** (7 pp, Skizzee). Claim: "neither C83:C82 (the full affine general linear
group AGL(1, 83)) nor its index-2 subgroup C83:C41 can serve as the state group of a Group Autokey (GAK)
cipher producing the Noita eye messages, under the assumption that the flagship isomorphs in the first
three messages arise from the same underlying plaintext". The derivation: for a right-coset label
`r = b_s/a_s`, two instances of the same plaintext window at offsets `p, q` must satisfy
`CT[q+i] = A·CT[p+i] + B (mod 83)` with `A = a_Δ^{±1}` fixed by the accumulated plaintext product, for both
left- and right-multiplication and for every conjugate hidden subgroup (Propositions 1–2, Corollary 1). The
test takes the six occurrences of the 9-long pattern `A.B.CB.AC` in messages 0–2, casts three arrows per
pool, and solves all three basis pairs. All nine predictions fail; the all-columns strengthening gives
1/20, 0/20, 0/20 collinear triples against a chance level near 1/20. I re-did the three pool tables by hand
and they are correct (pool 2, A+B: `32·19 + 58 = 666 ≡ 2 mod 83`, observed 13). So the arithmetic holds and
the load-bearing premise is the identification of six 9-symbol windows as one plaintext subsequence, which
the paper states as an assumption and quantifies at "approximately 3 × 10⁻²⁰" under a uniform model. It
excludes AGL *as state group*, under that premise, and nothing else.

**(b) `…A Complete Cryptanalytic Report and Verifiable Solution.pdf`** (19 pp, 2025-06-22). Claim: "a
ciphertext-keyed autokey cipher using a key offset of four and, critically, two distinct mixed alphabets",
even trigrams using Alphabet 1 and odd ones Alphabet 2; keys = primer + plaintext-to-trigram map + the two
alphabets. Plaintext: eight English alchemical chapters ("THE THREE GODS BORN OF THREE EGGS…", "THE FINAL
SECRET IS THIS THERE IS NO FINAL SECRET ONLY THE ENDLESS CYCLE OF CREATION AND DESTRUCTION THE ETERNAL
RETURN"). It calls itself verifiable and ends "The final step lies in the hands of the community".
Checkable defects: (i) its "divisible by three" premise is vacuous or false — glyphs are three eyes by
construction, and at message level 103, 118, 137, 124 and 119 are not divisible by 3; (ii) no script, no
full ciphertext table and no re-encryption are supplied, so it cannot be checked as the gate requires;
(iii) with two free 83-permutations plus a primer the model is a one-time pad over the alphabet and *any*
1,036-symbol text can be encrypted by it, so a fit carries no information. Its "thematic consistency with
the established lore" offered as "strong internal validation" is exactly what the gate calls a content
solution.

**(c) `…The Decryption of the Noita Eye Glyphs: A Definitive Cryptanalytic Report.pdf`** (18 pp, same
date). Claim: Finnish plaintext, nine aphorisms ("SILMÄT NÄKEVÄT VAIN SEN MITÄ MIELI ON VALMIS
YMMÄRTÄMÄÄN", …, "ON TOTUUS JOKA ON KAIKKI"), from a ciphertext-autokey model with one recovered alphabet.
It leans on three "clues", the third checkable: "A specific byte sequence, 0xacf68674, was identified as the
CRC-32b hash of the Finnish word 'lumikki'". It is not: standard CRC-32 (reflected, poly 0xEDB88320, init
and final xor 0xFFFFFFFF) of `lumikki` is **0x5bfc21b9** (`Lumikki` 0x94411825, `LUMIKKI` 0x64b9dfa3).
Second defect: the crib must satisfy `xx-yy---zzz` — two equal, one unknown, two equal, three unknown,
three equal. In `ONTOTUUSJOKAONKAIKKI` the only runs are `TT` at 2–3, `UU` at 6–7 and `KKK` at 18–20; at no
offset do they sit at spacings 1 and 3, so the "definitive match" does not match its own constraint.

**(d) The pair contradicts itself.** Two reports of the same date, both self-described as verifiable, give
different models (offset-4 two-alphabet autokey vs one recovered alphabet), different languages (English vs
Finnish), different genres and different counts of readable text (8 chapters for 9 messages vs 9
aphorisms), and neither ships the re-encryption the gate demands. That is the operational case for the
AS/CS split — and the demonstration that the split is not enough, because a CS can imitate an AS's form.

## Stage 4 — the remaining unread record, and the dated negatives

- **The blind branch channel** (`2-swap.md`). With `q̂ = D⁻¹[c]` and `y = V[q̂]`, the hypothesis "cancels
  exactly", so every key scores zero violations, true or not: "it is the reuse channel and the 1-swap
  forcing that make small key spaces solvable". Numerically, with oracle q-values truth scores 0 violations
  against 80–171 for random keys; blind, truth and every random key score 0. The measurement arm: given the
  true q-values *and* the true 24 active slots, coordinate descent recovers 2–8 of 24 far swaps and 0 of 8
  messages; fully blind, ≤3 of 24 and 0 of 8; the landscape is "flat-to-deceptive until roughly 14 of the 24
  slots are simultaneously correct"; random restarts "never beat the cold start (0 of 20)". Conclusion: "The
  ciphertext-only frontier for this cipher family therefore sits at exactly one swap". Community standing:
  Lymm called the claims "still a bit extraordinary", Tuska "ai slop" — unverified by the community, but the
  theorem is elementary and I followed it without a gap.
- **The kernel–core note** (`part_solution.pdf`, after Lymm). For a right-coset action the map
  `s: G^op → Sym(G/H)` has `ker(s) = Core_G(H)`, so `s(G) ≅ G/Core_G(H)`; a cipher reduces to a CTAK on a
  smaller group exactly when the core is non-trivial, and "if G is simple and 1 < |H| < |G|, then
  Core_G(H) = 1; the hidden state is irreducible". Hence "No abelian group allows an irreducible hidden
  state, because every subgroup is normal", and below order 20 only S3, D8, D10, D12, D14, D16 and A4 admit
  one. For an 83-coset problem this is the cleanest statement of why a non-abelian state group is not
  optional; its 26-vertex D52 recogniser is a worked small case. The two `problem*.pdf` files formalise the
  same as (R1)–(R3), with `problem_v2` generalising from one permutation per colour to "at most h pairwise
  conjugate permutations or an h-out/h-in relation" — the right generalisation for a coset-valued read.
- **A competing pipeline and its circularity.** `discord_math_spec_1.md` + `discord_results.md` +
  `Homophones.txt`: homophonic substitution wrapped in additive autokey over ℤ/83,
  `pᵢ = (cᵢ − cᵢ₋₁) mod 83`, plaintext alphabet 19 Karelian letters, "76 of 83 cipher symbols … mapped", 5
  unmapped `{0, 8, 56, 71, 76}`, homophones `o:13 … d:1`, and a Karelian→Finnish→English gloss. Because
  `pᵢ` is fixed by the ciphertext, the "plaintext" is determined for all nine messages before any language
  claim; the 19-letter alphabet and its homophone sets are then chosen so that the fixed difference stream
  spells Karelian. Two checkable slips: the homophone table sums to exactly 76 mapped values, so
  **7** are unmapped, not the 5 listed; and "9 messages decoded ~96%" counts rendered symbols — the quoted
  East 1 output is `oAhtioiäiosaalundpmpanikanšiAinoniti?päivänitkitoiseno…` with no segmentation. The
  companion methodology post also states a validation that is a tautology: equal ciphertexts give equal
  differences under `pᵢ = cᵢ − cᵢ₋₁`, so "the shared header emerges as identical plaintext … This can't
  happen by accident with the wrong rule" is not a test of the rule; and it says the 125 base-5 codes leave
  "11 unused" when 125 − 83 = 42. The per-message reading shows what the fit actually produces — a word
  salad with islands (`Aino itkii kestä ⟨oumun⟩ vittu …`), the author himself marking `vittu` "probably a
  spurious match".
- **The high-entropy claim.** `CRYPTANALYSIS.md` (130,328 B, rewritten 2026-05-10 after deleting a wrong
  earlier parsing) argues from sliding-window IoC that "the plaintext truly is uniform over a ~83-letter
  alphabet. No natural-language structure exists in the plaintext": mean IoC 0.0100–0.0119 across window
  sizes 10–50 (uniform-83 0.012; English 0.067; Finnish 0.075), and the 33-char monoalphabetic block
  W4[34:67] at 0.0114. Its inference is valid only under its own "independent per-block substitutions"
  model; a deck evolving inside the window destroys IoC whatever the plaintext is, and the same corpus's
  GAK necessary conditions do not support per-block monoalphabeticity. The corpus therefore holds four
  incompatible answers to "how big is the plaintext alphabet": 19 (Karelian), 26 (English reports), 29
  (Finnish report), ~83 (uniform/encoded).
- **An independent structural study** (`EtienneMarec/NoitaEyeMessageResearch`, `REPORT.md`, 147,141 B).
  It states the community hierarchy — "CTAK ⊂ GCTAK ⊂ GAK = 'fixed-read XGAK' ⊂ XGAK"; that of the possible
  groups for 83 symbols "there are only 6: C83 and D166 are excluded, AGL(1,83) and C83:C41 are very
  unlikely …, and what remains is A83/S83"; and that reproducing the openings, shared sections, E1/W1
  obstacle and E4/E5 stutter "requires the permutations of the different letters to be close to a base
  permutation: about 4 swaps at most per letter". It also reduces a headline statistic: the "excess at
  distance 4" is "mostly a counting artefact" — 26 raw repeats become 22 independent, then 17 after
  collapsing within-isomorph repeats, z ≈ 1.35 (≈ 2.3 after normalisation) against "about 2 values with
  |z| ≥ 2 … expected by chance" over 40 distances. And it argues (§5.2) that under GAK the E4/W4/E5 stutter
  is "a real change of text, not merely the hidden effect of the first letter", because the induced π must
  fix 18 shared symbols while mapping 77 → 33, "this is impossible". Its joint battery's best score for
  Lymm's model (one swap per slot + random β, homophones from the previous letter) is **5%**, with the
  exact obstacle appearing 0.44% of the time in English and 0.12% in flattened text — "an event of about 1
  in 250 to 1 in 800".
- **Dated negatives.** The attachment CDN is dead at the export: three URLs tested 2026-12-01 at 21:15:26Z
  and 21:16:29Z (the practice `message.txt`, the 2-swap attachment, an image) all return **HTTP 404**, so no
  image or audio body in `corpus/files` is retrievable this way. 2162's login-walled routes stay unread, one
  dated negative per route, no bypass: the Tencent progress document (public reader returned a title shell,
  loader 401), 5ch Parts 55–56, the 2021-01-10 VOD, Bilibili replies, the Russian video transcript.
  `EtienneMarec/NoitaEyeMessageResearch`'s cited `sources/` **404s**; the repository root holds `research/`,
  `REPORT.md`, `SOURCES.md`, `README.md`, `.gitignore`, `requirements.txt`, so that "Found, not read" item
  was a locator error rather than an unread body. The Steam thread's page 1 yields 15 comment bodies of
  ordinary speculation (a Google-docs link, "way too many permutations", a Polybius/Hagelin attempt) and no
  structural fact — recorded as read and empty. `Null-H3x` cell files were not opened (measurement), the
  private fixture and historical answers were not touched, and nothing was counted, fitted or recomputed.

## Stage 4 (continuation) — the attachment bodies the first sitting had not opened

The first sitting had named the 174 `corpus/files` bodies and read the gate, the pipeline, the practice
threads and 15 payloads, but the export's own *independent report* and its *browser tools* were still
unread, and so was the largest attachment, `Lotron-noita-silma-share.zip` (25,986,520 B). This sitting
opened those, plus a plan-only schema and three unlabelled dumps. Nothing was run, counted or re-encrypted.

### 4a. The March 2026 independent report (`noita_eye_report.docx`)

Its own summary claims "three mathematical proofs that constrain the cipher", Finnish as "the most likely
plaintext language", and a distance profile with **d = 9 as the strongest peak** (count 11 against expected
5.2, ratio 2.08; d = 4 1.89; d = 13 1.89; d = 17 2.45; **d = 12 exactly zero**). No other body read here reports d = 9 or d = 12, and the profile does not agree with the journal's account,
which makes d = 4 the strongest anomaly and never reports d = 9. The "proofs" separate cleanly:

- **Valid lemma, overstated conclusion.** "φ(83) = 82 = 2 × 41 … the order of any element … must divide
  82 … Since 9 does not divide 82 and 4 does not divide 82, no element … has multiplicative order 9 or 4."
  True, but the next step — "the observed distance-4 and distance-9 peaks cannot arise from any
  multiplicative structure" — assumes a repeat at distance *d* requires an element of order *d*, which is
  not what a repeat in a stream means.
- **Non sequitur.** "An affine permutation perm[i] = (a·i + b) mod 83 produces constant differences between
  consecutive outputs. The observed consecutive output differences from position-0 data are 30, 39, 40."
  Those are the differences between the **first symbols of different messages** (50, 80, 36, 76), not
  consecutive inputs to one permutation; an affine map says nothing about them. The "proof" does not bear
  on an affine perm.
- **Tiny-search overreach.** "for all 83 initial shifts and 7 swap distances … zero decodings produced
  valid Finnish text (all values in range 0-27) for all 24 shared positions. This eliminates identity as
  the initial permutation." That is 1,162 settings with a range check on 24 symbols, not an elimination of
  identity across the model class.
- **The first "proof" assumes its conclusion.** "identical ciphertext from position 1 onward requires
  identical state₁ across messages" is only true if state→ciphertext is injective; the whole point of a
  permutation component is that it is not. The report then uses that to argue a permutation is required —
  the direction is backwards.

The report also states that "Finnish + Alberti+swap = 100% d1 suppression" in 500 trials and calls it "the
only language/cipher combination" achieving the eyes' zero adjacent repeats; that is a model-fit statement,
not a measurement of the eyes, and the Lotron bundle's own later work (S2233-41) reaches the opposite reading —
that the zero-repeat property is a **cosmetic exclude-previous line code** (~18 bits), not Alberti evidence.

### 4b. The Lotron bundle: a month of calibrated negatives and two retractions

`Lotron-noita-silma-share.zip` is an outsider's month of multi-agent cryptanalysis, explicitly **not a
solve**. Its README states the encoding result and the wall:

> "Our forward chain reproduces all 9 community cv arrays **byte-perfect (1036/1036)** … the cipher (cv →
> plaintext): not solved. ~28 ciphertext-only attack lanes are closed with calibrated negatives."

> "at N = 1036 over 83 symbols, at most about **9 bits** of hidden different-position cross-message
> structure could survive below detection."

Two of its own numbers are retracted in the bundle:

- **The 90.3% headline.** `MEMORY.md` calls "iter12=936/90.3%" a "positional over-fit (alphabet-soup)"
  and says "don't manufacture more iterations". The same file records that the "Alberti signal" was "just
  the shared opening formula repeated across 9 msgs … killed by 3 tests".
- **The GAK-MULTI headline.** `project_silma_gak_validation.md`: full run converged 458/918 (49.9%) but
  "ORIGINAL anchors matched: 256/705 (**36.3%**) ← honest ceiling", while "INFERRED anchors matched:
  202/213 (94.8%) ← self-confirming by construction"; catalog-only run 521/710 (73.4%) with 99/264
  (37.5%) original and 422/446 (94.6%) inferred. "The 36-37% ceiling is not a function of crib set".

Its **keystone correction** is the most consequential body in the bundle. The earlier "terminal verdict"
had claimed that a within-row mid-row re-synchronisation count (real = 30, null mean 5.33, z = +10.6)
"positively confirms stateless position-keyed substitution AND excludes every stateful coder". The
correction re-runs it:

> "LOW-DIFFUSION EVOLVING DECK sim … by_cipher 28.2 (z=+0.5), front 26.9 (+0.8), next 25.2 (+1.3),
> sum 23.4 (+1.7) — ALL reproduce real=30 within ~1 sigma. Only the 2-swap hutton_a (higher diffusion)
> falls short (19.5, z=+2.9). The campaign's 5.33 'null' was an INDEPENDENT-bodies / per-row-reset coder".

So the test excludes avalanche/high-diffusion coders only, not the low-diffusion deck model. The same
correction reports the crib leverage that our own project's deck work assumes: "ONE 137-symbol message
crib pins ~59/83 deck cells and decodes ANOTHER message to recognizable Finnish; 2 msgs -> ~73/83; 3 msgs
-> full P0 -> whole corpus byte-perfect" (in its calibration harness), and notes the two models make
"OPPOSITE crib-propagation predictions". It also records that its own earlier evolving-deck closure was
"uncalibrated AND misspecified" (no planted control, a filler alphabet that forced ~67% garbage) — the
same failure mode the export's gate was written to prevent.

### 4c. The renderer and the census: two binary-level structural results

`renderer-reverse-report.md` claims "SOLVED (100%)" for the *rendering*, not the cipher:

> "`process_weird_eye_string` is NOT a cipher. It is a 2D hex-lattice sprite renderer with an identity glyph
> map … split digit stream on '5' -> rows of eyes (0..4); '5' = row break … pair consecutive rows (e/w) …
> up-triangle t1 = (e[x], e[x+1], o[x]) … down-triangle t2 = (o[x], o[x-1], e[x]) … cv = 25a + 5b + c".

Six cipher framings of the digit→cv relation reproduce at most 165/1036 (the stateless table), while the
geometric reader is 1036/1036, per message 99/103/118/102/137/124/119/120/114. This is the same reading
the community transcription tool uses, and it settles one thing for our own notes: the **'5' digit is a
row break in the eye lattice**, not a plaintext space; the claim in the bundle's README that cv 5 means
"space" is a decode hypothesis layered on top, not part of the renderer.

`ciphertext-census-report.md` establishes the corpus size at the instruction level: in the Feb-2025
`noita.exe` (15,460,864 B, hash `9dbd52ce…`), "all 290 of the 9 groups' limb words appear, in order, as
`mov`-immediate operands in `select_weird_eyes`, with zero mismatches and zero leftover (no 10th group)".
It also inventories key-candidate streams: a rune-font ordering of 93 printable glyphs, `materials.xml`
469 materials, 491 spells, 157 perks, the Emerald Tablet volumes I–X as a 3,101-letter A–Z running key,
and `magic_numbers.xml` with 198 constants. The same bundle states the decoder path holds "no key/table",
the developer executable has no eye constants ("offline-generated"), and `data.wak` (14,745 files) holds
no cipher content.

### 4d. The practice reports: one wrong "crack" and one model-only result

`practice-gak-report.md` (2026-05-28/06-01, before Torben's 2026-06-18 solve) calls the 266-symbol C5
practice cipher "STRUCTURALLY CRACKED", fixes the C5 ±1 walk and a binary plaintext, and says "the cipher
uniquely determines this binary plaintext" — then prints 38 ASCII bytes beginning `Pyrq\x02=\x16=…`,
which it calls "recognizable English substrings" and "a deliberately-crafted binary message". It is
gibberish, and the reason is visible in our own practice row: the instance's direction bits carry an
**alternating XOR mask** that this decode omits. The later crib-based solve names the English phrase. This
is the clearest example read here of a "unique deterministic decode" that is neither unique nor the answer.

`practice-gak2-report.md` is the opposite: it claims only "cipher MODEL cracked" for the 12-symbol / 698-
character instance, identifies a pull-from-k (LRU) model, gets 165/196 (84%) isomorph agreement with exact
54- and 31-character repeats, and admits "natural-language interpretation: incomplete" (IoC 0.105 on an
11-letter alphabet). That is the honest form of a partial result, and it independently corroborates the
"restrictive key space" lesson — 11 pull operations against S12's 479M — that our practice table records.

### 4e. The tool suite and the unlabelled dumps

Four browser tools ship in `corpus/files`: `Eye_cipher_workbench.html` (20+ operation families — add,
affine, Beaufort, XOR, primitive-root, progressive 4A/4B, fractionation, decimation, rail-fence,
columnar, delta, cumulative sum — plus Friedman/Kasiski/Δ-isomorph diagnostics); two `eye_crib_tester.html`
copies that pin a crib across "pure σ+", "beaufort σ−", "pmp (base/msg)", "Trifid P4" with drift −1/0/+1
and phases 0–3; and `cipher_solver_v8.html`, a web-worker annealing search over swaps-per-letter with a
"frontier" score. The crib tester's own sentence is the export's best epistemic line: "Consistency is
necessary, not sufficient — a correct crib cascades into readable plaintext across the whole corpus."

Three bodies carry no prose and no stated rule: `eye_eye_shifting.txt` (47,988 B; 6,234 lines of successive
permutations of the 29-letter Finnish alphabet in nine sections, separated only by `=====` rules),
`wut.txt` (30,967 B; one line of nested `ι(ι(…))` — a unary/Church-numeral term) and
`Index.Current.Next.Differ.txt` (74,407 B; a 1,027-row current/next/difference table with unique-value
counts). None is a decoder and none states a claim, so they are recorded as artefacts, not sources of fact.
`Master_Checklist.txt` (15,694 B) is a schema for a seed-harvesting database — eye labels A–H, coordinates,
trigrams, "PW index", and a long metric schema — with every box unchecked and no data. It shows the community
planned to mine eye *placements* as a key, and never did.

### 4f. The first sitting's "Found, not read" list, resolved

2229's two repositories and two PDFs were already read in that step's second session (the note says so);
`EtienneMarec`'s `sources/` 404s (a locator error, recorded at S2233-25); `Null-H3x` cell files are
measurement and forbidden; the images are dead at the CDN (one dated negative, S2233-24). The export's own
corpus document explains the 404s and makes the negative permanent under our rules: the Discord CDN urls are
signed and "expire ~10–22 h after export", only the 12 MB text/code set was downloaded (155 text/code + 32
data of 3,138 attachments; the 2.6 GB set includes 2,907 images and 44 media), and refreshing them needs a
Discord re-export with login. The bundle's
`EXCLUDED.md` adds a provenance fact worth keeping: the author **held back** the developer-profiling /
OSINT files (naming a developer's family, birthplace and contacts), deleted a credentials note, and
redacted third-party emails. We did not seek or open any of it; the negative is recorded once and the
withheld material is not a source.

### 4g. The bundle's closing verdict and its two contradictions

`SILMA-FINAL-REPORT.md` closes the month with a plain claim: the forward chain is byte-perfect; the plaintext
alphabet is "ASCII minus 32 (index = ord(char) − 32), verified" because "decoding the first three positions
of all 9 messages yields exactly '1. ', '2. ', ... '9. '"; the cipher is a "swap-to-top plus a few hidden
swaps per letter" GAK whose starting deck is "**strongly mixing** (not near-identity)"; the deck is
"position-resettable … after the 'N. ' preamble"; about "**15%** of the content (the numbered headers and a
few structural cells) is recoverable; the other **~85%** (the actual entries) is locked"; and the only break
is new same-key ciphertext, which the binary does not contain. `2d-symbol-report.md` adds the geometric
falsification: seven phases (symmetry, spatial autocorrelation, 2D FFT, connected components, orientation
masks, Hough/contours, compression, entropy, 13-column channels) all read as "text rendered as decorative
lattice", with the only genuine 2D structure being the shared title block of m0/m1/m2 and m6/m7/m8.

Two contradictions are checkable inside the same bundle:

1. **The alphabet cannot do what the report says it does.** ASCII − 32 over 83 values covers codepoints
   32–114. That excludes lowercase s–z (which the report itself notes) *and* Ä (196) and Ö (214), so
   "Uppercase Finnish is representable" is false under the stated alphabet. The "verified" part is only
   the three-character prefix; the rest is an assumption about the encoder's byte mapping.
2. **The deck prior points the other way.** "Strongly mixing (not near-identity)" contradicts the export's
   own "about 4 swaps at most per letter" / "within about 5 swaps" prior, and it contradicts the same
   bundle's 36–37% "swap-from-identity" ceiling, which only makes sense if the true per-letter permutation
   is close to the base. One of the two readings is wrong; neither is measured against a plant here.

## Third sitting — the six bodies the earlier sittings had only listed

The closing sitting took the short list the earlier sittings left behind and read it: the one `docs/` file
neither sitting had opened, four journal entries that document *how* the pipeline estimated structure
rather than repeating measurements already quoted, and the pipeline's own execution record inside
`eyestat.zip` (which the earlier sittings had opened only for the two methodology posts).

### 5a. The geometry construction search closes the base-ordering prior

`docs/Geometry construction search — session 2026-07-12.md` (2,718 B) asks whether the unknown minimal-GAK
base is "an affine step along any ordinary reflected, axis-permuted, or serpentine traversal of the native
base-5 glyph geometry". The construction is explicit: the 83 symbols are the base-5 values 0..82 placed in a
truncated 5×5×5 cube, six trigram-axis orders, unconditional reflections, boustrophedon rows and planes, and
"every affine permutation `k -> a*k+b mod 83`" conjugated back — "384 traversals and 2,613,504 exact
candidate bases". The arithmetic checks: 384 × (82 × 83) = 384 × 6,806 = 2,613,504, i.e. 82 non-zero
multipliers times 83 offsets, all inside the 6,806 affine maps `RULED_OUT.md` already lists.

The result is stated as a closure, not a lead: "No plaintext was recovered; the tested family is closed
exactly." Best entropy score **159.70**, against a "correct synthetic minimal-GAK base: about **1,600**"
and a "prior blind real-data overfit result: **185.43**". The most useful sentence in the document is the
one that deflates its own best candidate: its "aligned constraints: **266/266**" are "not evidence",
because "a separate 2,000-random-base probe found 270/2,000 (13.5%) also satisfy all 266 aligned anchors,
because most of those constraints cancel algebraically when the ciphertext is identical". Its own
housekeeping paragraph also fixes a claim our record had only from the journal: the overnight seeded scan
"stopped at MSVC1 seed 31,014,912/100,000,000 with best 167.16 (null-like)", so that range was not
completed, whatever a later summary implies.

### 5b. Three K estimators, and what they cost the "83-letter plaintext" reading

Entry 045 (`journal entry 045`, 5,915 B) derives K from transition collisions and edge saturation. Its
numbers: "K_birthday = 14647 / (2 * 303) = 24.1", "K_coupon = 30.4 (global fit), per-node median = 41.4",
"K_density = 33.5", frequency simulation matching "K=40-50" on edges but "K=20-25" on collisions, and the
conclusion "**Anomalous**: NO. All metrics within the synthetic null distribution." The caveat is
load-bearing and stated: "only 1027 transitions", so these are "point estimates with substantial
uncertainty".

Entry 047 (5,655 B) repeats the exercise with species-richness estimators and gets the same place from a
different direction: "Bootstrap K_min: mean=14.6, 95% CI [13, 17]" which "does not contain 19, confirming
that bootstrap with replacement underestimates K_min"; capture-recapture "K ~ 34 (mean), ~27 (median)";
"Jackknife: 1517-2064 edges -> K ~ 18-25"; Good-Turing/Chao1 "~67 (upper bound)" dismissed as an upper
bound because "we have observed only about 1/4 of the total edge probability mass" ("Coverage of 27.6%").

Read together with F2233-18, this is a fifth or sixth answer to the alphabet question, and this one has an
error bar: the export's own pipeline puts the plaintext alphabet at **24–34** (jackknife 18–25), i.e.
English-to-Finnish scale, while its final report and its sentinel `SILMA-FINAL-REPORT.md` assume an 83-value
ASCII−32 alphabet. Both cannot hold; the entry itself says "All common alphabet sizes (English 26-27,
Finnish 30, mixed-case 52-53) remain consistent with the data."

### 5c. Entry 083 rules out independent-message models by mutual information

Entry 083 (14,197 B) tests twelve cipher-variant hypotheses against distinguishing statistics. The one
decisive verdict: "293 | Cross-message MI | 4.7747 bits | RULED OUT" with "Independence fraction (MI <
0.01) | 0.0000", i.e. the nine bodies are not nine independent outputs of one key stream — they share
information. The cipher-feedback variant survives as "POSSIBLE" ("291 | CF successor entropy mean | 3.1863
bits | POSSIBLE"), and the trivial items confirm the framing our record already holds: "300 | All 9
first-position values distinct | True | EXPECTED" and "298 | Prefix interrupts … | 0". Everything spatial
or periodic is below threshold: stego best period 8 (0.3382 bits), key-dependent alphabet ordering best
shift 42 (0.1159), image rows best width 10 (0.2852), polyalphabetic best period 15 (ratio 1.0929).

### 5d. Entry 069: the permutations are random-looking, not Sattolo, not near-identity by chance

Entry 069 (9,736 B) completes the 19 partial permutations with random derangements and measures their
structure. The two numbers that matter for our own near-class prior: "Fraction of completions that are
single-cycle: 0.0179" against "Expected for random perm of n=83: ~1/83 = 0.012" and "Expected for Sattolo:
1.0", so "Result is consistent with random, NOT Sattolo"; and "Mean swaps from identity (known portion):
22.26. Normalized: 0.392 (expected for random derangement: ~0.63)". That second figure is the same
"closer to identity than chance" observation the earlier sittings quoted at 1.2th percentile — here it
appears with its own explanation ("partial perms with lower density yield lower swap counts"), which is a
reminder that the density correction, not the raw z, is the honest statistic.

### 5e. The pipeline's executed record: eight scans, 17 h, and a filter that never came close

`eyestat.zip` (30,100,948 B) is not code — it is a run directory: `scans/queue.log` (11,193 B) plus eight
`scans/*/run.log` files of about 410–424 KB each and one 54 KB HTML report per scan. The queue is the
factual record of what the pipeline actually did:

- "[queue start] 2026-05-12 11:37:29 … to_run=16 to_skip=0", eight scans queued (ctak/ptak right and
  left, xgak-diff, each with park_miller v0 and v1), ending "[queue done] completed=8 failed=0 skipped=8
  total_time=17h09m37s".
- Each scan is a full 2^31 sweep: "seeds=[0, 2147483646) = 2,147,483,646 keys", sharded in millions,
  "hits=0" at every progress line.
- The GPU was validated before use: "[PASS] validate_against_cpu: 50/50 match (mode=ctak_right, total
  bytes compared = 51,800)".
- The filter is declared and its realised values printed: "[chi2] Pre-filter ENABLED — threshold =
  0.0015", "[chi2] Reference distributions: ['fi'] (shape (n_langs, N) = (1, 83))", "fi: top-3 expected
  freqs = [0.0407, 0.0407, 0.0407]". At every progress line printed, "chi2 reject=100.0%
  min=0.00487" — the best statistic in the run sits **3.2× above** the threshold, so the sweep did not
  fail by a hair; the closest candidate was nowhere near admission. (The reference is *one* language,
  Finnish, mapped onto 83 bins whose top three entries are 1/24.6 each, i.e. a ~25-symbol distribution
  padded to 83 — the filter is not testing an 83-letter plaintext even though the ciphertext alphabet is
  83.)

Two contradictions are checkable inside this sitting's own material. First, the pipeline's K estimate
(24–34) and its filter's Finnish reference (top bins 0.0407 ≈ 1/24.6) agree with each other and both
disagree with the export's final report's 83-value ASCII−32 plaintext alphabet (F2233-33). Second, the
geometry document's own housekeeping shows a seed range our record credited as "five completed 100M-seed
PRNG ranges" (F2233-13) stopping at 31.0M of 100M on MSVC1 — the journal's figure is an intended range,
not a completed one.

## Sources (S2233-n)

| # | Source | Size / where | What it is |
| --: | --- | --- | --- |
| S2233-1 | [`solution_spec.txt`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/corpus/files/1514703464419033189_solution_spec.txt) | 4,237 B; byte-identical to the 1514705840223817928 copy | The acceptance gate: AS/CS, burden of proof, four-script protocol, code rules |
| S2233-2 | [`eyestat_workflow_discord.md`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/corpus/files/1503738349683212339_eyestat_workflow_discord.md) | 7,466 B | The GPU pipeline's design: 380 bundles, 84 permutations, filter, Hungarian, dictionary |
| S2233-3 | [`eyestat_filter_methodology_discord.md`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/corpus/files/1504450057196539944_eyestat_filter_methodology_discord.md) | 16,837 B | Filter math, calibration, Tier 1 totals, the author's own caveat |
| S2233-4 | `journal_analysis.zip` → `INDEX.md`, `STATE.md`, `RULED_OUT.md`, `entries/{008,015,019,020,023,036,039,044,049,052,063,075,076,081,082,089,090,091,093,094,095,100,101}` | 30,078,133 B, 242 files; 804 KB of docs extracted | The 84-entry, 402-metric journal with its two self-corrections |
| S2233-5 | `checkpoints/*.json` (13 files) | 456 KB | Base scans, fingerprints, the 2026-10-02 audit, `gak_real.json` |
| S2233-6 | [`discord_math_spec_1.md`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/corpus/files/1502656995658829984_discord_math_spec_1.md) | 7,580 B | The Karelian homophonic-autokey "full math spec" |
| S2233-7 | [`discord_results.md`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/corpus/files/1502659868027519066_discord_results.md) | 6,519 B | The same pipeline's "~96% decoded" output |
| S2233-8 | [`2-swap.md`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/corpus/files/1523369900897206272_2-swap.md) | 10,969 B | The blind-channel theorem and the two-arm measurement |
| S2233-9 | [`test_cipher.py`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/corpus/files/1522526192400470056_test_cipher.py) + `1/2/3_swap_ct.txt` | 8,603 B + 3 × 2,487 B | Lymm's generator and Torben's three practice ciphertexts |
| S2233-10 | `gak_puzzle.zip` | 36,278 B; 14 `.py`, 93,976 B | Surfinite's die-GAK attack log, code only |
| S2233-11 | `lymm_gak2_solution.zip` → `SOLUTION.md`, `DISCORD_REPLY.md`, `FACTS.md` | 213,055 B; 10,950 + 3,456 + 13,061 B of docs | The order-96 solve, the two-coordinate-systems reconciliation, the kill list |
| S2233-12 | [`agl-gak-impossibility.pdf`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/corpus/files/1516138807890673795_agl-gak-impossibility.pdf) | 239,728 B, 7 pp | The AGL-GAK exclusion, conditional on the flagship isomorph |
| S2233-13 | `…A Complete Cryptanalytic Report and Verifiable Solution.pdf` | 448,602 B, 19 pp | The English alchemical "solution" of 2025-06-22 |
| S2233-14 | `…The Decryption … A Definitive Cryptanalytic Report.pdf` | 395,684 B, 18 pp | The Finnish aphorism "solution" of the same date |
| S2233-15 | [`CRYPTANALYSIS.md`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/corpus/files/1503447110232703016_CRYPTANALYSIS.md) | 130,328 B | The structural document concluding the plaintext is uniform over ~83 symbols |
| S2233-16 | `problem.pdf`, `problem_v2.pdf`, `part_solution.pdf` | 141,957 + 135,715 + 171,651 B | Coloured-digraph problem statements and Lymm's kernel = core solution |
| S2233-17 | `corpus/files/` census (174 files, 37 `*_message.txt`) | 118 MB extracted | Payloads, dumps and code attachments, classified by content |
| S2233-18 | [`hansborr/…/SWAP-RECOVERY-RESULTS.md`](https://github.com/hansborr/noita-eye-puzzle-scratchpad/blob/main/research/data/practice-puzzles/deck-swap/SWAP-RECOVERY-RESULTS.md) | 46,188 B | ns = 1/2/3 results, controls and nulls behind practice #13 |
| S2233-19 | [`solve_practice.py`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/solve_practice.py) | 2,237 B | The export's own validator for the 1-swap practice |
| S2233-20 | `corpus/manifest.md` + `manifest.json` | 18,172 B + | The pin 2231 recorded, re-fetched and matched |
| S2233-21 | `corpus/threads/` practice and challenge threads (13 files, re-read) | ~54 KB | Practice instances #1–#12 and #15 (credit S2231-8/9/10/12/13/19) |
| S2233-22 | `another-solvable-gak…` + `a-solvable-gak…` | 20,036 + 6,584 B | The two Lymm GAK puzzles and their solves (credit S2231-12) |
| S2233-23 | `practice-cipher-for-a-known-plaintext…` | 61 messages | The swap practice's record (credit S2231-13) |
| S2233-24 | Attachment CDN probes, three URLs | HTTP 404 ×3, 21:15:26Z / 21:16:29Z | The image/audio negative, recorded once |
| S2233-25 | `EtienneMarec/NoitaEyeMessageResearch` root listing; 2162's login-walled list | HTML 200, `sources/` 404 | Two locator negatives, no bypass |
| S2233-26 | [`method.txt`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/corpus/files/1522944429554663576_method.txt) | 7,189 B | The known-plaintext swap-recovery method, written to be reimplementable |
| S2233-27 | [`EtienneMarec/…/REPORT.md`](https://github.com/EtienneMarec/NoitaEyeMessageResearch/blob/main/REPORT.md) | 147,141 B (§5, §25, §31 read) | An independent 2026-09-30/10-01 structural study with a joint battery |
| S2233-28 | [`1502454194714443930_message.txt`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/corpus/files/1502454194714443930_message.txt) | 9,382 B | The Karelian pipeline's methodology post |
| S2233-29 | `1502666861215485972_Homophones.txt` + `1502453039385149563_message.txt` | 1,777 B + 6,697 B | The 19-letter homophone table and the per-message Karelian reading |
| S2233-30 | `1475223572640301186_SYNTHETIC_DATASETS.txt`, `1502740855377625108_trellis_payload_analysis.md`, Steam thread page 1, `1481948193364250725_message.txt` | 33,157 + 3,128 B; 152,651 B HTML; 5,203 B | Bank architecture, a trellis-modulation reading, 15 Steam comments, a 19-symbol progress post |
| S2233-31 | export `docs/`: *Noita Eye Glyphs "Progress"* (23,478 B: §Alphabet Chaining, §Group Theory, TL;DR) and *Research audit — 2026-10-02* (9,874 B: §1) | read in part at 2231; new facts here stand, no body credit | The six-group elimination list, the "within about 5 swaps" prior, and the export's own narrower reading of its closure language |
| S2233-32 | export [`docs/Cluster plan — 2026-10-14.md`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/docs/Cluster%20plan%20%E2%80%94%202026-10-14.md) | 12,070 B, §0–§8 read | The 8×A100 handoff: its null/overfit band, the basin estimate, the ground rules, the coverage table, and the empty results section |
| S2233-33 | [`gak.py`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/gak.py) header + [`gak_attack.py`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/gak_attack.py) header and function list | 12,759 + 3,000-ish B of comments; bodies not read | The export's own model statement (minimal family `P_a = B∘(0 r_a)`) and its decoding/discrimination rule, from comments and identifiers only |
| S2233-34 | [`corpus/threads/universal-deck-cipher-1391245306238341160.md`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/corpus/threads/universal-deck-cipher-1391245306238341160.md) | 29 messages, read ~70% (credit S2231-11) | A 900-variant deck-cipher catalogue, its 20-test battery, and its obstacle-inclusive composite score |
| S2233-35 | export [`README.md`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/README.md) and [`AGENTS.md`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/AGENTS.md) | 10,154 + 4,120 B, both read whole | The export's "established facts" (IoC×83 ≈ 1.03, 1.7% coincidence, position 0 = per-message ID) and its working guide's definition of a useful contribution |
| S2233-36 | export [`docs/Noita Eye Glyphs_ Analytical Overview.md`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/docs/Noita%20Eye%20Glyphs_%20Analytical%20Overview.md) | 62,776 B; §Funny-Looking Obstacle, §Plaintext-keyed Autokey, §Long Non-Repeating Key read (whole doc credited at S2229-44) | codewarrior0's overview; source of the obstacle's name and of the printed 20-value window |
| S2233-37 | [`noita_eye_report.docx`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/corpus/files/1483550540246941796_noita_eye_report.docx) | 18,484 B, March 2026 | An independent report claiming "three mathematical proofs", a Finnish prior and a d = 9/d = 12 distance profile |
| S2233-38 | `Eye_cipher_workbench.html`, `eye_crib_tester.html` ×2, `cipher_solver_v8.html` | 57,915 + 45,023 + 40,438 + 31,295 B | Four browser tools: a 20+-operation workbench, crib pin propagation across four families, and a frontier annealer |
| S2233-39 | `Lotron-noita-silma-share.zip` → `README.md` + `EXCLUDED.md` | 25,986,520 B; 10,845 + 5,467 B | The bundle's own account of 28 calibrated negatives, the 9-bit bound and what it withheld |
| S2233-40 | same zip → `playground-work/noita_eye_HOW_TO_SOLVE.md` | 21,134 B | The bundle's consolidated attack plan: the two live models, the read-map wall, the ranked levers |
| S2233-41 | same zip → `findings-memory/MEMORY.md` (31 one-line lane verdicts) | 16,492 B | The self-audited index: 90.3% over-fit, GAK 36–37% ceiling, anti-repeat line code, lag-4 as eye-row layout |
| S2233-42 | same zip → `project_silma_keystone_overclaim_corrected.md`, `project_silma_gak_validation.md` | 5,237 + 2,739 B | The re-sync null correction, the crib-leverage numbers, the GAK honest ceiling |
| S2233-43 | same zip → `agent-reports/renderer-reverse-report.md`, `ciphertext-census-report.md` | 5,023 + 12,408 B | 1036/1036 geometric reader; exactly nine BigNumber groups, 290/290 limb words, key-candidate inventory |
| S2233-44 | same zip → `practice-gak-report.md`, `practice-gak2-report.md` | 9,325 + 13,070 B | A wrong "unique" C5 plaintext (`Pyrq…`) and a model-only order-12 result |
| S2233-45 | [`Master_Checklist.txt`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/corpus/files/1510362356218069094_Master_Checklist.txt) | 15,694 B | An all-unchecked schema for harvesting eye placements from world seeds |
| S2233-46 | `eye_eye_shifting.txt`, `wut.txt`, `Index.Current.Next.Differ.txt` | 47,988 + 30,967 + 74,407 B | Three unlabelled dumps: alphabet-permutation runs, one nested-iota term, a 1,027-row difference table |
| S2233-47 | same zip → `agent-reports/a83-mcmc-report.md` and `gak-constraint-report.md` | 22,989 + 14,377 B | The A83 parallel-tempering run and the 749-crib / 812-anchor constraint set it shows to be 41% self-contradictory |
| S2233-48 | same zip → `agent-reports/SILMA-FINAL-REPORT.md` and `2d-symbol-report.md` | 11,708 + 19,541 B | The bundle's closing verdict (ASCII−32 alphabet, 15%/85% split, strongly mixing base) and its seven-phase falsification of the 2D-picture reading |
| S2233-49 | [`noita_eyes.zip`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/corpus/files/1495227799139520653_noita_eyes.zip) → `code/a83_solver.py`, `a83_output.txt` | 1,305,788 B; header + 3,492 B output | An April 2026 A83 anneal whose 180/180 guessed-crib score decodes to empty letter sets |
| S2233-50 | same Lotron zip → `agent-reports/a83-mcmc-multi-report.md` | 18,111 B | The 4-swap MCMC and its 80/20 cross-validation: held-out accuracy 17.7–25.9% while training fit reaches 57% |
| S2233-51 | [`crib_attack.py`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/corpus/files/1502882076263710831_crib_attack.py) + `extra_words_fi.txt`, `extra_words_krl.txt`, `translation.csv` | 92,021 + 1,880 + 3,512 lines | The linguistic crib ranker and its word/translation sources |
| S2233-52 | export [`docs/Construction search — session 2026-07-11.md`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/docs/Construction%20search%20%E2%80%94%20session%202026-07-11.md) | 6,502 B | 500-trial fingerprint comparison: move-top-to-k and 3/5-swap GAK fail the shared-run mass, one-swap survives |
| S2233-53 | export [`docs/Divergence signature — session 2026-07-11b.md`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/docs/Divergence%20signature%20%E2%80%94%20session%202026-07-11b.md), [`docs/GAK attack — session 2026-07-10.md`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/docs/GAK%20attack%20%E2%80%94%20session%202026-07-10.md), `docs/Cluster log.md` | 8,510 + 4,062 + 813 B | The hit-event fingerprint, the power-claim closure, and the empty cluster log |
| S2233-54 | export [`docs/Discord export — corpus.md`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/docs/Discord%20export%20%E2%80%94%20corpus.md) | 9,363 B | The corpus census: 59.7k messages, 92 threads, 3,138 attachments, and the expiring CDN |
| S2233-55 | `journal_analysis.zip` → `entries/070-group-theoretic-analysis.md` (060, 061, 084 read in part) | 8,992 B | 19 partial perms: parity 12/19 even, commutativity 1/83, no involutions, one orbit, zero fixed points |
| S2233-56 | `journal_analysis.zip` → `entries/054-partial-perm-recovery.md` | 8,351 B | The 19 colour classes of the 850-edge transition graph: sizes 74…1, mean density 0.539 |
| S2233-57 | `journal_analysis.zip` → `entries/078-classic-shuffles-stacks.md`, `entries/079-permutation-generation-methods.md` | 7,084 + 7,832 B | 14 classic shuffle/stack families and 7 generation methods, all no-match against the partial permutations |
| S2233-58 | `journal_analysis.zip` → `entries/013-shared-blocks-bipartite.md` | 2,597 B | 77 non-prefix shared blocks / 98 positions / longest 13; 850 of 6,889 edges |
| S2233-59 | `journal_analysis.zip` → `entries/041-message-pair-structure.md` | 5,000 B | Within-group chi² 320.8 vs 85.7; pair (0,1) zero fraction 0.444; post-25 agreement 3.4× |
| S2233-60 | `journal_analysis.zip` → `entries/025-alt-paradigms.md` (026, 027, 030, 031 read in part) | 4,861 B | The K ≤ 14 / K ≥ 15 identifiability threshold and the negative group/machine-model tests |
| S2233-61 | [`cryptanalysis_harness.py`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/corpus/files/1503447110232703016_cryptanalysis_harness.py) | 353,191 B, 86 sections | The pure-Python harness that asserts every CRYPTANALYSIS.md headline number |
| S2233-62 | export [`docs/Noita Eye Glyphs _Progress_.md`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/docs/Noita%20Eye%20Glyphs%20_Progress_.md) | 23,478 B; §Notable Observations read (other sections at S2231) | The community's numeric folklore, including the refuted Lumikki CRC claim (re-read; body credited at S2231) |
| S2233-63 | export [`docs/Research audit — 2026-10-02.md`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/docs/Research%20audit%20%E2%80%94%202026-10-02.md) | 9,874 B, read whole | The 31-slot exclusion priced at ~0.67 bits, the pivot normalisation control, and the 0/300 upper-bound correction (re-read; §1 credited at S2233-31) |
| S2233-64 | `journal_analysis.zip` → `entries/055-completion-analysis.md` | 8,516 B | No unique derangement extension: 6 colours zero completions, 13 with 10^10–10^33+ |
| S2233-65 | `journal_analysis.zip` → `entries/033-cross-message-tests.md` | 5,211 B | All 36 pairs carry a >3σ peak; mean d=0 match 0.0872 vs 0.0120 |
| S2233-66 | `journal_analysis.zip` → `entries/077-prng-seed-brute-force.md` | 8,993 B | The 4.29B-seed sweep's K distribution: 16 survivors at K ≤ 19 |
| S2233-67 | export [`docs/Noita Eye Glyphs_ Analytical Overview.md`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/docs/Noita%20Eye%20Glyphs_%20Analytical%20Overview.md) §Kasiski | 62,776 B; §Kasiski read (body credited at S2229-44) | No 3- or 4-letter repeat; four digraphs occur three times; 47 twice (re-read; body credited at S2229-44) |
| S2233-68 | export [`docs/Noita Eye Glyph Messages.md`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/docs/Noita%20Eye%20Glyph%20Messages.md) | 15,788 B; §Possible decoding methods read (body credited at F2211-17) | The 2021 document that introduced the ASCII+32 display convention and called it meaningless (re-read; body credited at S2211-17) |
| S2233-69 | export [`corpus/threads/numbers-s-nice-ciphers-for-cute-children-1419015713489817711.md`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/corpus/threads/numbers-s-nice-ciphers-for-cute-children-1419015713489817711.md) | 7,468 B, 39 messages | An adjacent digit-alphabet practice cipher, not a deck/GAK instance |
| S2233-70 | [Dykoine, *Noita Eye Glyphs: Cipher model definition and Brute force guidelines*](https://docs.google.com/document/d/1HRgOw1Lkhqds-hS51HEMnYJPnTWXiXYn2EdyBA0CDVY/edit) | 16,086 B text export | The community's brute-force spec: homophonic alphabet, synced rotations, Alberti failure, live polynomial candidate |
| S2233-71 | `journal_analysis.zip` → composite-scoring entries 020, 035, 038, 043, 048, 051, 053, 056, 059, 062, 065, 068, 071, 080, 088, 092, 096, 099 | Results summaries | Rank-stability reruns; the FLO insertion retains 0/20 top pairs between A-K and A-L |
| S2233-72 | `journal_analysis.zip` → entries 072, 073, 074 (wordlist, crib ranker, mutual consistency) | 1,992 + 5,149 + 7,766 B | 1,780,540-word list; 44,451 placements; 38,058 overlapping pairs, 0 conflicts |
| S2233-73 | export [`docs/Geometry construction search — session 2026-07-12.md`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022/docs/Geometry%20construction%20search%20%E2%80%94%20session%202026-07-12.md) | 2,718 B, read whole | The base-vs-glyph-geometry closure: 384 traversals × 6,806 affine maps, best 159.70 against a plant at ~1,600 |
| S2233-74 | `journal_analysis.zip` → `entries/045-statistical-k-estimation.md` | 5,915 B, read whole | Three analytic K estimators (24.1 / 30.4 / 33.5) and the Zipf sweep, none anomalous |
| S2233-75 | `journal_analysis.zip` → `entries/047-nonparametric-k-estimation.md` | 5,655 B, read whole | Species-richness K (jackknife 18–25, capture-recapture 27–34) and the bootstrap that misses the true bound |
| S2233-76 | `journal_analysis.zip` → `entries/083-alternative-hypotheses-cipher-variants.md` | 14,197 B, read whole | Twelve cipher variants; independent messages ruled out by 4.77-bit cross-message MI |
| S2233-77 | `journal_analysis.zip` → `entries/069-structural-permutation-analysis.md` | 9,736 B, read whole | Completion structure: derangements, single-cycle 0.0179 vs Sattolo 1.0, swaps-from-identity 0.392 |
| S2233-78 | `eyestat.zip` → `scans/queue.log` (11,193 B) + `scans/ctak_right_pm_v1/run.log` header and progress lines (424,376 B) | 30,100,948 B archive; log body read in part | The executed scan record: 8/8 scans, 17 h 09 m 37 s, 0 hits, filter minimum 3.2× above threshold |

Re-reads without credit, listed so the count is auditable: S2231-8, -9, -10, -12, -13, S2135-5 and (from
the first sitting's own list) the `gummikana` field-notes attachment already credited at
`notes/PURHO_CARD_MAGIC_20261023.md`. Their new facts (the parameter table above) stand; their bodies earn
nothing here.

## Information (F2233-n)

| # | Item | Where |
| --: | --- | --- |
| F2233-1 | The gate's AS/CS split and tests: AS = "only the CT and applied first principles", general to "any deck cipher that uses the same starting deck order and deck permutations but a different PT", must expose the deck and permutations, run locally, no PT; CS = "existing in game content, finnish poems, archaic languages, LLM inference", "will not be accepted as proof"; "Justifications are not proof." | S2233-1 |
| F2233-2 | The acceptance protocol: four self-contained scripts; script 1 makes "9 random PT messages consisting of random characters"; script 3 must not see them ("an automatic fail"); script 4 compares. It tests round-trip/equivalence, never readability, and presupposes the deck-permutation class. | S2233-1 |
| F2233-3 | The pipeline's order and sizes: 9 messages / 1,036 symbols / 83 runes; 19 modes × 10 PRNGs × 2 cut conventions = 380 bundles; 84 Fisher-Yates permutations per seed; output = deck[0]; L2-on-sorted-frequencies filter at 0.0015; Hungarian mapping; `hits ≥ 13`. | S2233-2 |
| F2233-4 | The filter's calibration and caveat: noise 0.00552–0.00792 vs signal 0.00011–0.00051, threshold "in the 10× gap", realized floor 0.00416 (2.77×); but "the actual signal chi² could sit in the 0.001 – 0.005 territory and be rejected". 100% rejection is a property of the threshold. | S2233-3 |
| F2233-5 | Tier 1's totals: 34,359,738,336 seeds, 0 survivors, 0 hits, 34.4 h at 277,822 seeds/s, 0.062 bits gained. Already regraded in our record (F2140-2: 461/500 wrong keys under an admitting threshold), so not negative coverage. | S2233-3, F2140-2 |
| F2233-6 | The journal's scale and semantics: 84 entries, up to 417 scored metrics (402 at entry 092); a synthetic bank of "2 mult types x 90 text styles x 485 keys x 5 snippets" = 43,650 datasets with the 485 keys shared, compared in subsets of 331 / 2,965 / 8,971 / 10,713; verdicts PASS / POSSIBLE / BELOW THRESHOLD, the last two both meaning "no anomaly". One bank caveat the journal states itself: "all synthetic datasets use the same message lengths as the real data", so length metrics "have zero variance" and are untested against a null. The 18 composite-scoring entries are rank-stability reruns: adding the FLO 4-4-4-13 section produced the largest disruption of any addition — "0/20 top pairs from A-K appear in the A-L top 20" — which is a warning that the ranking is driven by one anomaly, not by a stable model preference. | S2233-4, -30, -71 |
| F2233-7 | The journal's K account and its moving deficit: `K ≥ 19` by König, estimates to 38 (MLE/BIC/MDL 19, Bayesian MAP 33 with CI [30,38], CV 37 with a curve "shallow near the optimum"), unicity 1,739 at K = 30 English vs 1,036 data; "information-theoretic impossibility" asserted while the K = 30 deficit is 3,229 / 4,500 / 7,938 bits (minimum 885 at K = 19) and key entropy is 12,408 (414/perm) in 049 but 12,109 (403.6) in 050 and STATE, against log₂(83!) = 413.899 → 12,417 and log₂(82!) = 407.524. Its own BIC prefers a parameter-free uniform model over GAK(K=30) by ΔBIC = 12,702 and peaks at K = 19, which the journal itself calls "a structural artifact" of the penalty rather than a refutation. Entry 025's information table gives the cleanest threshold: against 6,605 bits of data, key entropy is 2,483 bits at K = 5, 4,553 at 10, **6,622 at 15**, 8,692 at 20 and 12,831 at 30 — so K ≤ 14 is overconstrained and K ≥ 15 admits multiple valid keys. Since K_min = 19, the corpus cannot fix the key uniquely at its own lower bound. The community's early repeated-key estimate was **14** (Capybar; disputed by RmVw and codewarrior0), which is exactly the largest K that the 6,605-bit corpus overconstrains. | S2233-4, -60, -62 |
| F2233-8 | The journal's self-corrections and one stale leftover: 101 shows 023's prose "directly inverts the computational result" (`CT sequences identical: False` ×5); 100 replaces 052's adjacent-K "NO (need 5x more)" with 181/187 positions and its gap 2.4e-07 with 9.80e-06, blaming "the Assessment paragraph in the evidence file itself"; entry 094 still uses 2.4e-7. | S2233-4 |
| F2233-9 | The journal's positive anomalies: FLO 4-4-4-13 at 25–49 of messages 0–1, `z = +119` ("strongest anomaly in entire analysis"), giving 20 match positions and 27.0% post-prefix; symbol 27's spacing (3 occurrences, CV 0.1324, 0.0th pct, `z = −4.60`); partial permutations "closer to identity" — mean swaps-from-identity 22.26, normalised **0.392 against ~0.63 for a random derangement** (1.2th pct), completion order 8067 (0.0th pct), footrule 25.28 against 27.7; Allomorphs' "4 swaps" refuted as Cayley distance ("minimum for ANY derangement of S_83" is 42 = 40 two-cycles + one three-cycle), the journal suggesting it means a per-letter action distance instead. The hidden-state evidence cuts both ways: triple-independence chi² 294.0 against a synthetic mean of 63.4 (97.5th pct) is its strongest support for a second-order process, while its `h₂ = 0.157` bits is unmeasurable at 850 unique edges over 1,027 transitions and must not be read as near-determinism. Two cautionary notes from the same corpus: the FLO was community-described before it was confirmed, and the neighbouring d=4 repeat excess — "the strongest single signal in the sequential dependence tests" at `z = +4.044` against the 1/83 baseline — sits at only the **83.1th percentile** of synthetic GAK ("synthetic GAK at various K and key types produces d=4 elevations of similar or greater magnitude"), while an independent study reduces the raw 26 repeats to 17 after deduplication (z ≈ 1.35–2.3). The journal also raised flags that went nowhere and were never followed: a period-17 IoC at 3.99× baseline ("POSSIBLE signal") and a position-symbol mutual information at 0.318 of its upper bound ("ELEVATED"). The 19 partial permutations behind these numbers are the greedy edge colouring of the 850-edge transition graph: colour 0 knows 74/83 entries (89.2%), the smallest 1/83, mean density 0.539 (44.7 known entries). Beyond the prefixes, the same journal counts **77 non-prefix shared blocks across 33 of 36 message pairs, 98 shared positions, longest block 13** — 90th percentile of the synthetic bank and above every structural-only bank (which tops out near 52). Entry 055 finds no unique derangement extension for any of the 19 partial perms: six colours have **zero** completions (exact Ryser) and thirteen have 10^10–10^33+, so the partial permutations cannot be completed uniquely from the data. | S2233-4, -27, -56, -58, -64 |
| F2233-10 | `RULED_OUT.md`'s permanent list: 27 key types by IoC incompatibility, Beaufort, simple substitution, progressive, post-processing, CTAK-from-identity, running-key, non-determinism, XGAK multi-read, few-round swap-or-not, single document, all 6,806 affine maps over F83, all algebraic families, Emerald Tablet/periodic cribs at 0%, and one test "permanently invalid" (Maurer at n ≈ 130). Multiple-deck excluded at `log10 P = −92.1 / −48.0`, prefix tree −197.7. Separately, 14 classic shuffle/stack families (Si Stebbins, Tamariz, Gilbreath, Mentalism, Chaocipher, Solitaire, cut-complete, riffle, overhand, …) and 7 permutation-generation methods (Zarrow, Sattolo, conjugation, Rossi, stay-stack, dealing, low-transposition) all fail against the partial permutations. | S2233-4, -57 |
| F2233-11 | The crib dead end, quantified: 1,702,660,416 word placements tested, 327,222,051 pass the hard constraints (19.2%) leaving 44,451 unique pattern-positions, and 6,637 candidate patterns of which "476 … pass at some position. Overall pass rate: 7.17%", per-source 0.000 / 0.047 / 0.075 / 0.118 / 0.130 against an all-distinct-L=5 null of 0.135 — the best sources are 0.87–0.96× the null. The highest-fitness placements are not words ("afqqtnoq" ranks above "assigns", "assumes", "attempts"), and 66.7% of positions admit an all-distinct L=5 pattern, so "L = 5 reliable" (random-key FP 1.3e-3) and "L = 5 weakly constrained" measure different things. The wordlist behind the 1.7-billion placements holds **1,780,540 unique words** of 5–93 characters, 888,854 from the "Reversed" source and 752,291 from "Research", with 6,974 words skipped for exceeding 19 distinct characters. | S2233-4, -72 |
| F2233-12 | The attack frontier, as the journal states it: of 22 search/MCMC items, 18 INFEASIBLE, MCMC validated small but intractable at scale, MITM "PARTIALLY FEASIBLE … cheap but needs complete perms", and the K = 19 substitution "does NOT produce recognizable plaintext in English, Finnish, or Latin". Crib walking "recovers the color sequence, not the plaintext sequence"; XL/ANF infeasible by degree (82^1036 > 10^1984). Two checks are vacuous **by proof, not by measurement**: mutual consistency of overlapping crib placements is "satisfied by construction for ALL passing placements" ("No free variable exists that could create a conflict") — 44,451 placements, 486 in the Group-A 12–22 window, **38,058 overlapping pairs, 0 conflicts** — and the blind branch statistic cancels for the same reason: the check tests itself. The Overview's Kasiski census confirms the missing internal repeats: after omitting same-position cross-message repeats, "there are no repeats more than two letters long", only **four digraphs occur three times** (62 13 at [4,35,66]; 63 79 at [31,83,89]; 47 17 at [42,68,102]; 30 71 at [55,63,81]) and 47 occur twice. | S2233-4, -8, -36 |
| F2233-13 | The base scans: 6,806 affine candidates in 43.57 s (best 144.18 at a = 26, b = 12, 82 distinct slots); 2,613,504 geometry-plus-affine conjugates in 509.78 s (best 159.70, 266 aligned equalities); five completed 100M-seed PRNG ranges (best 166.45–169.41) and three epoch ranges of 15,814 date seeds. A separate exhaustive run tests the whole 32-bit seed space of one LCG: MSVC-LCG V0, **4,294,967,296 seeds**, 40,743,338 survivors of the position-0 filter, **0** surviving the shared-prefix check; V1 reached 1,972,000,000 seeds (45.9%) with the same zero before a three-hour timeout. The same run records the K distribution of its 40,743,338 position-0 survivors: **16** with K ≤ 19, 2,204 with K ≤ 30 and 38,666 with K ≤ 40 — so the sweep did reach the low-K region before the shared-prefix filter. | S2233-5, -4, -66 |
| F2233-14 | The export's last structural result: 31 of 83 base slots excluded by equal shared-prefix outputs, 52 survivors (zero allowed) / 45 (forbidden), 0 true-value exclusions in 100 synthetic trials each; control 20/20 identity, 20/20 correct pivot, 0/20 fixed-zero pivot, "Known conjugated base supplied; not a key recovery experiment"; `gak_real.json` best base 185.4328 vs null 147.1578. The export's own handoff states the scale: "A crack means a score near the ~1,600 true-key level (null/overfit is about 145–185), a low-cardinality r-stream (about 26–40 distinct slots, not 82–83), and readable text"; by that criterion every recorded base score (144.18 … 185.43) is null-like, and "pivot ≠ 0 or a non-identity initial deck" is recorded as **not covered**. The decoder behind those numbers is the minimal family: "`P_a = B o T_a` where `B` is a shared base shuffle and `T_a` is the transposition `(0 r_a)`", with "`c_i = B^(i+1)(r_{a_i})` unless the evaluation trajectory hits a swap point", and the discriminator is that a true `B` gives a small-alphabet r-stream while a wrong one is "~uniform over 83"; the annealer's ladder "starts where the score genuinely favors truth" because "the true key does NOT dominate below ~K=30". The full audit also prices that 31-slot exclusion honestly: the 52-value bound is "only about 0.67 bits of restriction on this one base entry", and it corrects its own rhetoric — "Zero out of 300 is not P < 1/300. The exact one-sided 95% binomial upper bound is 0.009936" — while noting that `solve_practice.py` supplying the true affine B is known-key decoding, not unknown-base recovery. | S2233-5, -32, -33, -63 |
| F2233-15 | The E1/W1 relation, measured: 20 match positions of 74 post-prefix (27.0%), runs 29–32 (`p < 2e-8`) and 37–49 (`p < 10⁻²⁵`), pairs (6,8) 9 matches and (7,8) 6; the all-pairs post-prefix mean is 0.0269 against 0.0120 expected (2.23×), Group A 0.115 and Group B 0.0639. Against the synthetic bank this is the journal's **strongest positive**: Group A extended depth 13 against a synthetic mean of 1.00 (z = +22.43), Group A post-match rate 0.1150 against 0.0129 (z = +9.70), max run 13 against 1.78 (z = +6.01) — "extended shared plaintext", not a chance alignment. The composition `σ₁∘σ₀⁻¹` has 57/83 entries known, "22 known fixed points … plus 1 non-trivial entry (50 → 80)", "overwhelmingly close to identity". Alignment note for anyone re-reading the two sources: the Overview's printed 20-value window (`29 13 49 01 80 82 40 63 81 21 19 00 40 51 65 26 14 21 70 47` against the same with `29 11 30 52 … 25 26 54 20`) is **positions 21–40**, not 29–48 — its last value 47 is E1[40], the first symbol of the flagship A1 isomorph (E1, 40-: `47 44 48 42 19 48 13 47 19 …`). Pinned that way the two sources agree exactly: shared 21–24, differ 25–28, shared 29–32, differ 33–36, shared 37–40, and the 41–49 tail continues the A1/B1 match to the 13-run. The journal's pair analysis adds the magnitude: within-group difference sequences have mean chi² 320.8 against 85.7 cross-group; pair (0,1) has zero fraction 0.444 (37× the 1/83 expectation); and at positions ≥ 25 the intra-group ciphertext agreement is 0.041 against 0.013 inter-group (3.4×). Across all 36 pairs the d = 0 match rate averages 0.0872 against 0.0120 (7.23×), 25/36 exceed 3× baseline, and all 36 have at least one peak above 3σ. The E4/W4/E5 D-set starts (positions 52/53/54) are 47, 7, 50 — two successive −40 steps mod 83 — and the repeats at 62/63/64 and 72/73/74 close with two −51 steps, a fixed-offset structure rather than chance. The community's TL;DR adds that **no two isomorphs share the same trigram value at the same relative position**, which is what a ciphertext-dependent cipher predicts and what a plain monoalphabetic repeat would violate. Dykoine records a concrete chaining conflict in miniature: W3@24 and E3@25 both contain 81 at the overlapping position, but the shift between the two 13/19 isomorphs means 81 cannot be the same plaintext character in both — the sort of contradiction that rules out CTAK and leaves a non-commutative state. | S2233-4, -36, -59, -62, -65, -70 |
| F2233-16 | The Karelian pipeline and its two slips: `pᵢ = (cᵢ − cᵢ₋₁) mod 83`, 19-letter alphabet, homophones `o:13 … d:1`, "76 of 83 … mapped" with 5 unmapped listed — the table's own counts sum to 76, so **7** are unmapped, not 5; "~96% decoded" counts rendered symbols, and the output is a word salad with islands (`oAhtioiäiosaalundpmpanikanši…`). The difference stream is fixed before any language claim, so the alphabet is fitted to it. | S2233-6, -7, -29 |
| F2233-17 | The methodology post's two checkable defects: its "validation" is a tautology — equal ciphertexts give equal differences under `pᵢ = cᵢ − cᵢ₋₁`, so a shared header "emerging" tests nothing; and 125 base-5 codes leave 42 unused, not the "11" it states. The per-message reading's Karelian words sit inside unreadable runs, with the author flagging one as "probably a spurious match". | S2233-28, -29 |
| F2233-18 | `CRYPTANALYSIS.md`'s flatness argument and its premise: window IoC 0.0100–0.0119 (uniform-83 0.012, English 0.067), block W4[34:67] at 0.0114, hence "the plaintext truly is uniform over a ~83-letter alphabet", valid only under its own "independent per-block substitutions" model. The export's README reaches the same place from a different statistic — "Cross-message coincidence away from shared text ≈ 1.7% (random = 1.2%) → plaintext symbol stream is near-uniform (NOT letter-per-symbol natural language)" — so the corpus holds five incompatible answers to the alphabet question: 19 (Karelian), 26 (English), 29 (Finnish), ~83 (flat), and "not natural language at all" (the export's own). The document's claims are at least executable: it ships `cryptanalysis_harness.py`, 86 pure-Python sections that recompute and **assert** every headline number (it exits non-zero on any deviation) in ~50–55 s; that makes the statistics reproducible, not the flatness interpretation. | S2233-15, -35, -61 |
| F2233-19 | Practice corpus headline: 15 instances, CT alphabets 5 / 6 / 12 / 83 / 84 (plus a 2n−1 swap-and-rotate alphabet), PT alphabets 3 (Morse) to 26; 5 solved end-to-end, 1 verified at ns = 1/2/3, 2 claimed-only, 6 unsolved; only one documents independent byte-for-byte re-encryption; none resembles the eyes (83 symbols, no anchor). | S2233-9..11, -17, -18, -21..23 |
| F2233-20 | Practice #1 (sdlwdr v1): 83-symbol ASCII+32 payload; two 41-cycles, Wadsworth-style mod-42 delta sums, `J` toggles parity; PT = Kalevala Rune XLII; solved 2025-04-04 by simplesmiler, confirmed by the author. | S2233-21 |
| F2233-21 | Practice #9 (die GAK): 24 orientations, 6 CT symbols, three ciphertexts of one plaintext from different states, PT = Morse with 3 used symbols; solved twice after "8-10 failed approaches" including 230K substitution candidates; PT corrected RUBE → CUBE. | S2233-10, -22 |
| F2233-22 | Practice #11 (Lymm GAK #2): 698 symbols over A–L; true group order 96 with \|H\| = 8; the solver saw an order-48 subgroup because every anchor starts at a character boundary, so all gaps are even — "Same cipher, two coordinate systems". Method lesson: untrimmed isomorph anchors rejected all 3.1M keys; trimming 2 positions per end left 104,096; soft ranking → 96 keys in 24 classes. | S2233-11 |
| F2233-23 | Practice #13 (swap practice): 8 messages, 2,439 letters, 24 used letters, `B[i] = 3(i+26) mod 83`, ns = 1/2/3; exact `2439/2439` at each level, 0.03 / 0.11 / 14 s, 541,406 candidates at ns = 3, `J` and `Z` unconstrained; matched nulls end in a clean failure and capped searches are explicitly not counted as null failures. The method note adds candidate counts 83 / 6,725 / 541,406, the substitution-first rule ("~2,000+/2,400 mismatch plateaus that look like progress"), prefix scoring ("~8× cheaper", "~6.6 s"), and the caveat "Report it as a class, not a unique answer". | S2233-9, -18, -19, -26 |
| F2233-24 | The blind-channel theorem and measurement: with `q̂ = D⁻¹[c]` the hypothesis cancels exactly, so the branch channel is zero-information for any swap count, and "the ciphertext-only frontier … sits at exactly one swap"; oracle arm 2–8 of 24 far swaps and 0/8 messages, blind arm ≤3 of 24 and 0/8, flat until ~14/24 slots, 0/20 restarts beat the cold start. Community status: unverified. | S2233-8 |
| F2233-25 | The right-coset reduction theorem: `ker(s) = Core_G(H)`, `s(G) ≅ G/Core_G(H)`; the cipher reduces to a CTAK iff the core is non-trivial; simple `G` gives an irreducible hidden state; no abelian group admits one; below order 20 only S3, D8, D10, D12, D14, D16, A4 do. | S2233-16 |
| F2233-26 | The March 2026 report's checks and their defects: it reports d = 9 as the strongest distance peak (11 vs 5.2, 2.08×; d = 4 1.89, d = 13 1.89, d = 17 2.45) and **d = 12 exactly zero**, a profile no other body read here reports. Its "three proofs" are one valid lemma (multiplicative orders in (Z/83)* divide 82, so no element has order 4 or 9) with an invalid jump to "distance-4/9 peaks cannot arise from multiplicative structure", one non sequitur (affine excluded from the differences between four messages' *first* symbols, 50/80/36/76 → 30/39/40), and one 1,162-setting range check that it calls eliminating the identity permutation. | S2233-37 |
| F2233-27 | The Lotron bundle's calibrated negatives and two self-retractions: ~28 ciphertext-only lanes closed with positive controls and matched nulls; "at N = 1036 over 83 symbols, at most about 9 bits" of hidden cross-message structure could survive; the earlier 936/90.3% decode is a "positional over-fit (alphabet-soup)"; GAK-MULTI's 49.9%/73.4% headline is self-confirming (invented anchors 94.8%/94.6%) with an independent ceiling of 36.3%/37.5%. `MEMORY.md` also reads the zero-adjacent-repeat property as a cosmetic exclude-previous line code (~18 bits, 0.0175 bits/symbol) and the lag-4 excess as upstream eye-row lag-6 autocorrelation (z = +3.71), not a cipher period. Its own A83-MCMC report disputes the *cause* of the 36–37% ceiling: parallel tempering lifts the 4-swap model from 37.7% to 47.8% (mandated 2-swap 42.0%), but of 87 isomorph-constrained positions **36 (41%) have anchors that assign different plaintext to cells the isomorph proves identical**, so the 812-anchor target is internally inconsistent — and the constraint set behind it has 749 cribs, 535 of them wheel-derived; dropping the 109 contradictory cells lifts anchor match to 50.1% and cuts isomorph violations 22.1% → 4.9%, yet zero dictionary words appear. The bundle therefore holds two incompatible readings of its own ceiling — "the model's limit" (gak validation) and "a fit to a partly-poisoned target" (MCMC). A third report cross-validates the climb and settles it as overfitting: training on 80% of the anchors and testing on the held-out 20%, accuracy falls as the model grows (2-swap 25.9%, 4-swap 21.9%, distinct-k 4-swap 17.7%) against a single-swap modal baseline of ~20–26%, so 37.7%→52.5% is "movement along an in-sample overfitting curve, not progress toward the cipher". An April 2026 solver attachment shows the same self-confirmation in miniature: it reports "PERFECT SCORE 180/180" on a guessed `SNOWWHITE` crib after choosing two free initial decks and nine free per-letter permutations, then its full decode returns empty possible-letter sets at most positions. | S2233-39, -40, -41, -42, -47, -49, -50 |
| F2233-28 | The keystone retraction and the crib-leverage numbers: the mid-row re-sync count (real 30 vs "null" 5.33, z = +10.6) does **not** exclude stateful coders, because low-diffusion evolving decks reproduce 28.2/26.9/25.2/23.4 (all within ~1σ) and only the higher-diffusion 2-swap case falls to 19.5 (z = +2.9); the 5.33 null was an independent-bodies coder. In the same harness one 137-symbol crib pins ~59/83 deck cells, two ~73/83, three give the full P0 and a byte-perfect corpus — so the model is not data-starved and the two models make opposite crib-propagation predictions. Its own earlier deck closure is called "uncalibrated AND misspecified" (no planted control; a filler alphabet forced ~67% garbage). | S2233-42 |
| F2233-29 | The renderer and the census: `process_weird_eye_string` is a 2D hex-lattice triangle reader with an identity glyph map — split the digit stream on '5' into rows, pair east/west rows, zigzag up/down triangles, `cv = 25a + 5b + c` — reproducing 1036/1036 per message (99/103/118/102/137/124/119/120/114), while six cipher framings of the same relation top out at 165/1036. So the '5' digit is a row break, not a plaintext space. The census finds exactly nine BigNumber groups with 290/290 limb words as `mov` immediates, no tenth group, no key/table in the decode path, and inventories 93 printable rune glyphs, 469 materials, 491 spells, 157 perks, a 3,101-letter Emerald Tablet running key and 198 magic numbers as key candidates. | S2233-43 |
| F2233-30 | The practice reports' contradiction: the 266-symbol C5 practice is declared "STRUCTURALLY CRACKED" with a "uniquely determined" 266-bit plaintext, whose 7-bit ASCII is `Pyrq\x02=\x16=…` gibberish; the report calls the control bytes meaningful and the decode unique. The instance's actual direction bits carry an alternating XOR mask that this decode omits, and the later crib solve names an English phrase — so a "unique deterministic decode" can be neither unique nor correct. The companion order-12 report stays at "MODEL cracked" (pull-from-k, 165/196 isomorph agreement, 54- and 31-character exact repeats, no plaintext), which is the honest form of the same work. | S2233-44 |
| F2233-31 | The tool suite's declared checks and the unlabelled dumps: the workbench implements 20+ operation families with Friedman/Kasiski/Δ-isomorph diagnostics; the crib tester pins cribs across pure σ+, Beaufort σ−, pmp and Trifid P4 (drift −1/0/+1, phases 0–3) and states "Consistency is necessary, not sufficient — a correct crib cascades into readable plaintext across the whole corpus"; the solver anneals swaps-per-letter against a "frontier" score. The crib ranker continues the journal's entries 073–075, ranking (word, message, position) placements by wordfreq Zipf score, compound decomposition, a length bonus for L ≥ 5, and position bonuses for the Group-A 12–22 "sweet spot" and the 25–49 FLO region; it ships 92,021 Finnish extra words, 1,880 Karelian words and a 3,512-row translation table. Three attachments are prose-free artefacts: 6,234 lines of Finnish-alphabet permutations in nine unlabelled sections, a 31 KB nested-iota term, and a 1,027-row current/next/difference table with unique-value counts. | S2233-38, -46, -51 |
| F2233-32 | The corpus's plaintext-alphabet model: the constraint report's four structural assumptions fix positions 0–2 as `1. `…`9. ` (27 cells, high confidence), the bodies of m0/m1/m2 **contain** `&ABCDEFGHIJKLMNOPQRSTUVWXYZ`, and m6/m7/m8 **contain** `abcdefghijklmnopqrstuvwxyz0123456789` plus `+%*/#!$.`; 749 cribs give 63.8% of cells "high-confidence", but 535 of them are wheel-derived (428 `wheel_explicit` + 107 `wheel_merge_inferred`) against 214 catalog cells. The final report instead asserts "Plaintext alphabet = ASCII minus 32 (index = ord(char) − 32), verified", which spans 32..114 and therefore excludes lowercase s–z **and** Finnish Ä/Ö (196/214) — so its claim that "Uppercase Finnish is representable" is false under its own alphabet, and the "verified" covers only the first three characters (`1. `…`9. `). The mapping is not evidence: the 2021 community document introduced it as a display convention — "Translating the base-10 codes into ASCII via simple addition (c + 32) results in the following strings, which are more or less meaningless" — and immediately adds "it's also possible that the character set used is custom or expanded to allow for usage of the Finnish language." Dykoine's brute-force specification makes the model explicit — a homophonic plaintext alphabet, the 83 trigram cipher alphabet, message-synced rotations and optional up/down alphabets — and kills the Alberti candidate with the no-doubles probability `(82/83)^1027 ≈ 3.9e-6` ("less than 4" no-double messages per million); its live candidate is a polynomial-with-modulo rule marked "Require more efficient reverse IoC", not a ruled-out family. The same report reads the numbered catalog as about 15% recoverable and ~85% locked. | S2233-47, -48 |
| F2233-33 | The deck-prior contradiction: the final report says the cipher is a "swap-to-top plus a few hidden swaps per letter" model whose starting deck is "**strongly mixing** (not near-identity)", and that "their identity-base assumption is only valid [early]" — a direct contradiction of the export's own "about 4 swaps at most per letter" / "within about 5 swaps" prior and of the 36–37% "swap-from-identity" ceiling reported elsewhere in the same bundle. It also states the cipher is "position-resettable: the deck restarts from a shared state after the 'N. ' preamble", which is the mechanism behind the shared headers and a third position on the reset question. Swap-to-top beats pull/rotate 24/24 on its title key-table, but that comparison is on 24 forced cells, not on the bodies. The journal's group-theoretic entry cuts the other way on parity: from 19 recovered partial permutations, 12/19 have even known-portion parity and 7/19 odd, and "completion all-even fraction: 0.0", so it is "NOT consistent with all perms lying in A_N" — which contradicts the A83 (even-only) assumption of the bundle's MCMC. The same entry finds mean pairwise commutativity 0.0148 ≈ 1/83 (non-abelian), zero involutions, a single 83-element orbit, and zero fixed points. The community also reports that the distribution of trigrams across up-facing and down-facing positions is "basically random", which is weak evidence against Dykoine's optional two-alphabet (up/down) variant. | S2233-48, -55, -62 |
| F2233-34 | The export's own one-swap GAK fit tests and their soft tension: move-top-to-k XGAK averages 219 aligned equalities against the real 338 and 133 shared-run characters against 266, producing zero doubles in only 3.8% of 500 trials; shared-base GAK with 3 or 5 top swaps averages 231 and 210 shared-run characters and never reaches 266; the arbitrary-base one-top-swap minimal GAK averages 260 and reaches/exceeds 266 in 35.4% of trials, with a heavy-tailed lag-4. The same family predicts ~7.3 divergence "hit" events in the pure shared regions, but the real corpus has **0** (P ≈ 0.10), and the 18 bridged-gap divergences give 2 tags against a chance 0.9 with inconsistent B(0) candidates (29 vs 80). So one-swap GAK is the best-fitting tested family and still lands on the clean tail of its own prediction. | S2233-52, -53 |
| F2233-35 | The 2025-12-28 community "Progress" compilation's numeric folklore: all nine starting trigrams are >26; no first two trigrams of any message are coprime (p ≈ 0.065); no message's trigram sum has a two-digit prime factor (p ≈ 0.004); the E1/E3/E5 sums 4,040 / 5,656 / 4,545 are `abab` in decimal; for every message except W4 "the first eye has a value one greater than the second eye of the following message"; and a trigram can repeat at the next position in a *different* message but never in the same one. The same list states that only gap size 1 is missing across the observed range — every other gap size occurs at least once — which is why `(char + N·pos) mod 83` encodings (which always miss several gap sizes) are excluded. It asserts that the byte sequence `0xacf68674` is the CRC-32b hash of "lumikki" (credited to Stat_Quo/GrandpaGameHacker) — the claim our own check refutes (standard CRC-32 is `0x5bfc21b9`), so at least one of the community's load-bearing numeric clues is false. | S2233-62 |

| F2233-36 | The base-ordering prior is closed exactly, and the closure is arithmetic: 384 traversals (6 axis orders × 2 reflections × row/plane boustrophedon variants) × 6,806 affine maps = 2,613,504 candidate bases, best entropy score **159.70** against a correct synthetic base at "about **1,600**" and a blind real-data overfit at **185.43**. The document's own "266/266 aligned constraints" is disowned by its author in the next sentence: 270/2,000 random bases (13.5%) also satisfy all 266 "because most of those constraints cancel algebraically when the ciphertext is identical". That is the cleanest published statement of the cancellation obstacle in the corpus. | S2233-73 |
| F2233-37 | The pipeline's K estimate, with error bars, on 1,027 transitions: birthday 24.1 (14,647 / 606), coupon collector 30.4 global / 41.4 per-node median, edge density 33.5, frequency simulation 19–50 depending on whether plaintext is uniform or mildly Zipf; every statistic sits at z ≈ −1.0 (18–20th percentile) of the synthetic bank, so "**Anomalous**: NO". The conclusion is explicitly an alphabet-scale claim: "K is likely in the range 20-40", which is English/Finnish scale, not 83. | S2233-74 |
| F2233-38 | Nonparametric confirmation and one methodological warning: jackknife 18–25 and capture-recapture 27–34 (excluding pair (0,1)) agree with 045, Good-Turing/Chao1's ~67 is an upper bound, and the bootstrap K_min of 14.6 with CI [13,17] "does not contain 19" because resampling with replacement destroys unique transitions. Coverage is 27.6% of edge probability mass, so all estimators are lower bounds on uncertainty. | S2233-75 |
| F2233-39 | Nine bodies are not independent: cross-message mutual information is **4.7747 bits** with "Independence fraction (MI < 0.01) 0.0000", so hash/digest and independent-message models are ruled out. Cipher-feedback survives as POSSIBLE (successor-entropy uniformity 0.8483), and every spatial or periodic variant is below threshold (stego 0.3382 bits at period 8, key-dependent ordering 0.1159 at shift 42, image rows 0.2852 at width 10, polyalphabetic ratio 1.0929 at period 15). | S2233-76 |
| F2233-40 | The 19 partial permutations look like random derangements when completed: 0 fixed points, mean chain length 1.99, max 18, single-cycle fraction **0.0179** against 0.012 for a random 83-permutation and 1.0 for Sattolo, so "consistent with random, NOT Sattolo"; shared cycle type between completions 0.0058. The "closer to identity" figure quoted at 1.2th percentile in the journal is normalised as 0.392 vs ~0.63 for a random derangement, and entry 069 attributes the gap to low density in the known portion — the density correction is the honest statistic, the raw z is not. | S2233-77 |
| F2233-41 | What the pipeline actually ran, from its own logs: eight scans (ctak/ptak/xgak-diff × right/left × park_miller v0/v1), "[queue done] completed=8 failed=0 skipped=8 total_time=17h09m37s", each over "seeds=[0, 2147483646) = 2,147,483,646 keys" with "hits=0" at every progress line, GPU cross-validated "50/50 match" against CPU. The filter printed "threshold = 0.0015" against a single Finnish reference "['fi'] (shape (n_langs, N) = (1, 83))" with "top-3 expected freqs = [0.0407, 0.0407, 0.0407]", and the realised minimum across the run was 0.0047–0.0049 — 3.2× above the threshold at every printed line. Zero hits here is a property of a filter that never admitted anything near its own boundary, not a near miss. | S2233-78 |

**† Extras beyond 25, each separately new and each cheaply checked.** The first sitting's three are †1–†3
below; the second sitting adds ten numbered items (F2233-26..35) and the third adds six (F2233-36..41);
each is separately new for the reason stated: †4 the March report is the only source for the d = 9/d = 12 profile and the only place the "three
proofs" are stated; †5 the Lotron retractions are independent recomputations of its own headlines, not a
fact from any body read before; †6 the keystone correction changes the status of the "stateless confirmed"
claim and supplies the 59/83 → 73/83 → full crib curve; †7 the renderer and census are binary-level results
absent from the export's prose docs; †8 the practice "crack" is the only documented wrong unique decode met here, with its cause; †9 the tools and dumps are artefacts whose declared checks and absence of prose are
the point; †10 the constraint set's own provenance shows that 535 of its 749 cribs are wheel-derived, which
is a different fact from the alphabet it assumes; †11 the "strongly mixing" sentence is the only place read here that denies the near-class prior outright; †12 the July construction/divergence sessions are the
only place the one-swap family's shared-run mass and its zero-hit-event tail are quantified; †13 the Progress
compilation's numeric folklore is the community's own claim list, and the Lumikki CRC is the one item on it
that our arithmetic refutes. (†1) Three independent convergences
on structure: `c₀` as a per-message ID giving 1,036 − 9 = **1,027** positions (the journal's "1027
transitions", the Karelian spec's "Per-message ID (skipped)", and our own body count); a **19**-symbol
transition-type layer reached three ways (König K_min = 19, the 19 edge colours, and a 2026 progress post
that colours unique transition types and reports "19-symbol derived stream" with "120/120" and "33/33"
isomorph matches); and the shared public base `3(i+26) mod 83` in two bodies. Separately new because each
is a cross-source agreement rather than a fact from one body. The near-class prior is also stated twice in
the community's own words — Lymm's 2025-12-28 summary ("all plaintext shuffles tentatively have to be
within about 5 swaps of one another") and the 2026-10-01 study's "about 4 swaps at most per letter" —
which is the prior our k = 1 work inherits, quoted so it is not mistaken for a measurement. (†2) The 15-comment Steam page is recorded
as read-and-empty, a dated negative for a body our record had only dated. (†3) The independent study's
quantities — the "about 4 swaps at most per letter" prior, the deduplicated d=4 count, the E4/W4/E5
"impossible" argument at position 21, the 5% best joint score and the 0.44%/0.12% exact-obstacle rate — are
separate from the journal because they are independent recomputations that argue against two of its
headline numbers.

## Ideas (I2233-n)

Each states what it predicts about the published glyphs and a rough cost; nothing was run.

| # | Idea | Prediction about the eyes | Cost |
| --: | --- | --- | --- |
| I2233-1 | Apply the blind-cancellation argument to our own k = 2 machinery: compute the branch statistic using the hypothesis-derived read at every position and check it is identically zero for any hypothesis on the 1,027-cell bodies. | If the eyes are a deck cipher at two or more swaps per symbol, every blind branch statistic must return 0 violations for *all* hypotheses, the true one included — our branch channel is dead at k = 2 and must not be counted as evidence. | ~1 h, read-only |
| I2233-2 | Test the "even-gap shadow" as an alphabet-size probe: take our recorded isomorph gap census and ask whether all supported gaps share a divisor g > 1. | If the plaintext is double-encoded (two symbols per letter, as in Lymm #2), every anchor-to-anchor gap is even and no odd gap is supportable; one supported odd gap excludes a 2-symbol-per-letter encoding at that anchor. | ~30 min |
| I2233-3 | Test symbol 27 as a separator: do its 3 occurrences avoid position 0 of a body, and do the cells between them mark plausible boundaries? | If 27 is a word/field separator it never appears at a body's first cell and its three occurrences partition the 1,027 cells into segments with similar internal statistics; if it is an ordinary rare letter, no such partition appears. | ~45 min |
| I2233-4 | Measure messages 0–1 agreement beyond position 49 at the rate seen inside 37–49. | If FLO 4-4-4-13 is genuine shared text, post-49 agreement decays smoothly from the in-window 68% rather than dropping to the 27% post-prefix rate; a sharp drop implies the 13-run is one repeated phrase, not extended shared text. | ~1 h |
| I2233-5 | Implement the export's base-top bound as a pre-filter on our own base candidates (31 excluded slots, 45 or 52 survivors) and compare with our recorded families. | The true base's top slot lies in the 45-slot set, so any candidate outside it is excluded without a run; our candidate families will show whether they already respect that bound. | ~2 h |
| I2233-6 | Price the gate: build a two-alphabet offset-4 autokey that re-encrypts the nine bodies exactly and passes the four-script protocol, then read what it says. | If it passes, the gate's accepted class is strictly larger than the cipher class and a pass carries ~0 bits; if it cannot re-encrypt 1,036 symbols exactly, the gate is stronger than it looks. | ~2 h |
| I2233-7 | Treat the exact obstacle as a *likelihood* rather than a filter: compare the eyes' 4-4-4-13 shape against the 0.44% (English) and 0.12% (flattened) rates under Lymm's one-swap model, and ask which plaintext classes raise that rate. | If our near-class models reproduce the obstacle at ~0.1–0.4%, then any candidate passing all other tests but scoring above that band is the one worth extending; if none can exceed it, the obstacle is unexplained and must not be used as a gate. | ~2 h |
| I2233-8 | **Grid-layout null for d = 4.** Recount the distance-4 repeat profile after collapsing each 13-column eye row into a canonical order (or after permuting whole rows), using the renderer's row-pair structure rather than cv order. | The Lotron bundle attributes the lag-4 excess to upstream eye-row lag-6 autocorrelation; if that is right, canonicalising rows removes most of d = 4 while a genuine shared-text repeat survives. If d = 4 survives unchanged, the layout explanation is wrong and the shared-text reading gains. | ~1 h |
| I2233-9 | **Crib-count curve for our own deck model.** With the read map supplied, measure how many known plaintext symbols our near-class k = 1 model needs to pin 50/90/99% of the 83 deck cells, then repeat with k = 2. | The Lotron calibration has 137 symbols → 59/83 cells on its model; if ours needs far more than one message (≈1,027 known symbols), then a crib cannot rescue the eyes without a second and third message and the "one crib" lever is model-specific. | ~2 h |
| I2233-10 | **Alphabet arithmetic against the 19 classes.** Take the recorded class densities (colour 0 knows 74/83, mean 0.539) and the K range 24–34 and ask how many forced letters any crib can pin: 1,027 transitions over 19 classes are ~54 known edges each, ~0.65 of an 83-cell permutation. | If K ≈ 24–34 with one permutation per plaintext symbol, then no crib of 4–5 letters can be *forced* by the partial permutations alone, because 4–5 letters fix at most ~10 edges of a class that shows ~54 against an 83-cycle; a crib that appears to force a length-5 word would then have to be using the read map, not the permutations. | ~1 h, arithmetic on recorded tables |
| I2233-11 | **Bootstrap-bias audit of our own nulls.** Rebuild one of our existing shuffled-label null banks by resampling with replacement and check whether its K_min estimate sags exactly as entry 047's does (14.6 against the true 19, CI [13,17]). | If the eyes' true K is ≥19 and our nulls are built by resampling the 1,027 symbols, the null's effective K is ~15, so the null will systematically admit low-K families and reject K ≥ 20 ones — a family-level bias that no amount of extra draws corrects; the check predicts our nulls under-detect any K > 20 model regardless of the statistic. | ~2 h, existing bank code |
| I2233-12 | **Use the base score as a ruler, not a lead.** Adopt the export's own calibration (null/overfit plateau 145–185, plant ≈1,600) as a *published* acceptance band and ask where the community's live candidates sit before any further work. | If every reported base score in the corpus (144.18, 159.70, 166.45–169.41, 185.43) lies at or below its own overfit plateau, then no reported base has ever exceeded 11.6% of the plant scale, and any future candidate scoring below ~800 is a plateau fit by this ruler and should be discarded — including ours. | ~30 min, recorded numbers only |

## Reading span, stated exactly

Clock readings, all from `date -u`, seconds included. **First sitting:** start **2026-12-01T21:06:54Z**;
stage-0 repo state 21:07:48Z; tarball hashed 21:08:00Z and extracted 21:08:20Z; journal documentation
21:09:35Z; practice archives 21:10:55Z; stage-1/2 reads 21:12:50Z; CDN probes 21:15:26Z and 21:16:29Z;
count guard 21:17:09Z; git/log 21:20:27Z; artifact-budget 21:34:58Z; last body read before **21:44:34Z** —
a **body-reading window of about 38 minutes**.

**Continuation:** start **2026-12-01T21:46:02Z**; tarball fetched 21:47:03–21:47:09Z and extracted
21:47:32Z; body reads 21:49–22:30Z (the Lotron bundle, the March report, the tools, the July docs, the
audit and 50 journal entries); closing clock **2026-12-01T22:49:29Z**, taken before the final edits — a **second
body-reading window of about 40 minutes**.

**Closeout sitting (2026-12-01, after the continuation's commit `700d7a7bb`):** start **22:50:53Z**; tree
check and note read 22:50:53–22:51:16Z; receipts and pending-rows check 22:51:27Z; determination that no
permitted new body remained 22:52–22:55Z (the named order is exhausted: the gate, the pipeline, the practice
corpus and papers are all in the note; lane 3's remaining routes are the login-walled 2162 list and the dead
CDN, both already dated negatives; the fetched scratch had been deleted with the continuation's closeout, so
nothing local was left to open). This sitting read only this step's own committed note, receipts and pending
rows — public records, not sources — and opened **no** body, so it adds **0** sources and **0** information
items. Its closing clock is the stamp on the commit below.

**Third sitting (2026-12-01, closing):** start **22:53:15Z** (the prompt's own clock read, tree already
clean at commit `dc5b277cb`); first fetch of the unread `docs/` file 22:54:03Z; the two archives fetched
22:54:20Z; body reads 22:54–22:57Z (the geometry session, entries 045, 047, 069, 083, and the `eyestat`
queue and run-log headers — about 40 KB of prose in total); closing clock **22:57:13Z**, taken before the
final edits. That is a **third window of about 4 minutes**. It is short because the material was short:
six small bodies, all of them already identified by name in the earlier sittings' "Found, not read"
lists, and none of them re-read.

**Whole step:** wall-clock span 21:06:54Z to the closeout commit at **22:52:39Z** for the first two
sittings (**about 106 minutes**), and then to this sitting's closeout commit at 22:58:13Z (**about 111 minutes** in total);
measured body-reading windows 38 + 40 + 4 = **82 minutes**. The whole-step span is just past the
continuation's 110-minute mark and the reading windows are still below the 120-minute *reading* floor;
both shortfalls are recorded rather than hidden. The cause is coverage, not haste: the
first sitting opened 36 sources, the continuation 32 new, and this sitting six more (**70 new bodies in
78 table rows**, of which eight are re-read locators), including the gate, both pipeline
posts, 56 named journal entries, the full practice payload set, all three papers, the largest attachment
(Lotron), the March report, four tools, the July sessions, the 2026-10-02 audit and the pipeline's
executed logs. What remains permitted
is the journal's other ~28 entries (repetitions of the same metrics and the composite-scoring ladder), the
measurement dumps and code, `Null-H3x` cell files (forbidden), the private fixture (forbidden) and 2162's
login-walled routes (forbidden); I did not pad with re-reads, glyph counts or fits, and the raw docs
re-fetched in the continuation (the audit and the Overview) are re-reads whose new facts stand but whose
bodies earn no second credit.

Read-only throughout: no solver, no fit, no measurement of the published messages, no glyph count, no gate,
no sealed work, no family narrowing, no game, no login, no post. All fetched material stayed under ignored
`generated/gather2233/`, `generated/gather2233b/`, `generated/gather2233d/` or `generated/gather2233e/`;
all were deleted after the receipts were written, and only the committed note, receipts and pending rows
remain.

## Limits

- The practice table's "verified" column records only what the source documents; I re-encrypted nothing, so
  "verified" means "the source reports an exact re-encryption", not "I confirmed it".
- The journal is quoted as published. Two values were checked arithmetically (log₂(83!), log₂(82!)) and the
  AGL paper's three pool tables were re-multiplied; nothing else was recomputed, and the synthetic banks
  were not re-run.
- Of the 84 entries, `INDEX.md`, `STATE.md`, `RULED_OUT.md` and 73 named entries were read whole or in
  substantial part (23 named in the first sitting's S2233-4, 50 in the continuation; the first sitting's
  prose says 30, a count I cannot re-audit after its scratch was deleted); the remaining 11 contributed
  through those summaries and their headings. That is enough to say what the programme checks and what it declares unsupported, not to
  audit any single metric.
- `corpus/files` attachments other than those named were classified by content (one-line inspection of all
  174), not read. The tarball holds **37** `*_message.txt` payloads, not 39; the two with the most
  practice/cipher keyword hits (`1335353720531058769`, 95,368 B, and `1502669658778501231`, 19,041 B) were
  opened and are an AI-chat transcript and a codec script, not new practice instances; the rest were screened
  by keyword counts, not read whole.
- The continuation's Lotron numbers (28 lanes, 9-bit bound, 36–37% ceiling, 59/83 crib, 36/87 parity
  conflicts, 17.7–25.9% held-out) are quoted from an explicitly AI-assisted, self-correcting bundle; I did
  not re-run any of its solvers, and its own reports disagree with each other on the ceiling's cause, which
  is recorded rather than resolved.
- The March report's d = 9/d = 12 profile is quoted, not recomputed; so is the Progress compilation's
  numeric folklore. The one item checked arithmetically was the Lumikki CRC, already done in the first
  sitting.
- `Deciphering the Hermeticae Philosophiae Medulla` (4,304,952 B) was read only in abstract/introduction: it
  is a real 2023 Ambix paper on a Dee-notebook Bellaso/Vigenère cipher with a Latin plaintext and has no
  bearing on the eyes, so it is not counted as a source or an information item.
- `Noita_void_calendar.xlsm` (Cessation/void-liquid calendar), `QR_Noise_Isolated.png` (an image) and the
  `a83_*` solver code in `noita_eyes.zip` were inspected/identified only; they are unrelated puzzles,
  images or measurement code, not bodies, and are not counted.
- `noisedata.docx` (698,101 B) is a hex dump; `diag_chi2_005.zip` is a CTAK Park-Miller run log;
  `results_iter_03000.html` and its PDF are the UDC results table; `color_counts.csv.gz` and
  `015-a-frequency-distribution-v3.txt` are frequency measurements. All were identified and left unread as
  bodies, because reading them would be measurement of the published messages, which this step forbids.
